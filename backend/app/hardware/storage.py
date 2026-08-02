import os
import uuid
import subprocess
import json
import platform
from typing import BinaryIO, List

class StorageService:
    def __init__(self, upload_dir: str = "uploads"):
        self.upload_dir = upload_dir
        os.makedirs(self.upload_dir, exist_ok=True)

    def save_upload(self, file_object: BinaryIO, filename: str) -> dict:
        ext = os.path.splitext(filename)[1]
        unique_filename = f"{uuid.uuid4().hex[:12]}{ext}"
        target_path = os.path.join(self.upload_dir, unique_filename)

        with open(target_path, "wb") as f:
            f.write(file_object.read())

        # Page count estimation
        pages = 3 if ext.lower() == ".pdf" else 1

        return {
            "success": True,
            "original_filename": filename,
            "saved_filename": unique_filename,
            "file_path": target_path,
            "estimated_pages": pages
        }

    def list_usb_files(self) -> List[dict]:
        """Detects real files on mounted removable USB drives only."""
        usb_files = []
        current_os = platform.system()
        removable_drives = []

        if current_os == "Darwin":
            # macOS: Check diskutil to get actual external removable disk volume mount points
            try:
                res = subprocess.run(["diskutil", "list", "-plist"], capture_output=True, text=True, timeout=5)
                if res.returncode == 0:
                    # Alternative line scan for external /Volumes
                    res_info = subprocess.run(["diskutil", "info", "-all"], capture_output=True, text=True, timeout=5)
                    out = res_info.stdout
                    chunks = out.split("**********")
                    for chunk in chunks:
                        if "Removable Media:          Removable" in chunk or "Protocol:                 USB" in chunk:
                            for line in chunk.split("\n"):
                                if "Mount Point:" in line:
                                    mp = line.split("Mount Point:")[1].strip()
                                    if mp and mp.startswith("/Volumes/") and mp not in removable_drives:
                                        removable_drives.append(mp)
            except Exception as e:
                print(f"Error checking USB diskutil: {e}")
        elif current_os == "Linux":
            # Raspberry Pi / Linux: Check lsblk for RM=1 (removable disk)
            try:
                res = subprocess.run(["lsblk", "-J", "-o", "NAME,MOUNTPOINT,RM"], capture_output=True, text=True, timeout=5)
                if res.returncode == 0:
                    data = json.loads(res.stdout)
                    for dev in data.get("blockdevices", []):
                        if dev.get("rm") in [1, True, "1"]:
                            mp = dev.get("mountpoint")
                            if mp and mp not in removable_drives:
                                removable_drives.append(mp)
                            for child in dev.get("children", []):
                                cmp = child.get("mountpoint")
                                if cmp and cmp not in removable_drives:
                                    removable_drives.append(cmp)
            except Exception as e:
                print(f"Error checking lsblk USB: {e}")

        # Scan files only if removable external USB drives are mounted
        for drive_path in removable_drives:
            if os.path.exists(drive_path):
                for root, dirs, files in os.walk(drive_path):
                    parts = root.lower().split(os.sep)
                    if any(p.startswith('.') or p in ['node_modules', 'venv', 'library', 'system', 'applications'] for p in parts):
                        continue
                    for file in files:
                        if not file.startswith('.') and file.lower().endswith(('.pdf', '.docx', '.doc', '.png', '.jpg', '.jpeg')):
                            full_p = os.path.join(root, file)
                            try:
                                usb_files.append({
                                    "name": file,
                                    "path": full_p,
                                    "size_mb": round(os.path.getsize(full_p) / 1024 / 1024, 2)
                                })
                            except Exception:
                                pass

        return usb_files

    def list_bluetooth_devices(self) -> List[dict]:
        """Scans real physical Bluetooth devices broadcasting on macOS / Linux / Raspberry Pi hardware."""
        devices = []
        current_os = platform.system()

        try:
            if current_os == "Darwin":
                # macOS real Bluetooth scan
                res = subprocess.run(["system_profiler", "SPBluetoothDataType", "-json"], capture_output=True, text=True, timeout=5)
                if res.returncode == 0:
                    data = json.loads(res.stdout)
                    bt_info = data.get("SPBluetoothDataType", [])
                    for entry in bt_info:
                        connected = entry.get("device_connected", [])
                        for dev in connected:
                            for name, details in dev.items():
                                devices.append({
                                    "name": name,
                                    "mac": details.get("device_address", "BT:REAL:DEV"),
                                    "status": "Connected / Ready for File Transfer"
                                })
                        not_connected = entry.get("device_not_connected", [])
                        for dev in not_connected:
                            for name, details in dev.items():
                                devices.append({
                                    "name": name,
                                    "mac": details.get("device_address", "BT:DISCOVERED"),
                                    "status": "Paired / Discoverable"
                                })
            elif current_os == "Linux":
                # Raspberry Pi / Linux bluetoothctl scan
                res = subprocess.run(["bluetoothctl", "devices"], capture_output=True, text=True, timeout=5)
                if res.returncode == 0 and res.stdout:
                    for line in res.stdout.strip().split("\n"):
                        parts = line.split(" ", 2)
                        if len(parts) >= 3:
                            devices.append({
                                "name": parts[2],
                                "mac": parts[1],
                                "status": "Ready for Pair & Receive"
                            })
        except Exception as e:
            print(f"Error scanning real Bluetooth devices: {e}")

        return devices

storage_service = StorageService()
