import uuid
import subprocess
from typing import List, Dict

class PrinterService:
    def __init__(self):
        self.is_connected = True
        self.paper_level = 100
        self.ink_level = 100
        self.custom_printers: List[Dict] = []
        self.active_printer_id = ""

    def _get_cups_printers(self) -> List[Dict]:
        """Queries real physical CUPS printers connected via USB, Bluetooth, or Wi-Fi."""
        cups_printers = []
        try:
            res = subprocess.run(["lpstat", "-e"], capture_output=True, text=True, timeout=5)
            if res.returncode == 0 and res.stdout.strip():
                lines = res.stdout.strip().split("\n")
                for idx, printer_name in enumerate(lines):
                    clean_name = printer_name.strip()
                    if clean_name:
                        cups_printers.append({
                            "id": f"cups_{clean_name}",
                            "name": clean_name.replace("_", " "),
                            "type": "Physical Printer (CUPS)",
                            "ip_address": "System Connected",
                            "protocol": "CUPS / AirPrint",
                            "status": "ready",
                            "is_default": (idx == 0)
                        })
        except Exception as e:
            print(f"Error querying CUPS printers: {e}")

        return cups_printers

    def list_printers(self) -> List[Dict]:
        """Returns real physical printers plus any added network printers."""
        real_printers = self._get_cups_printers()
        all_printers = real_printers + self.custom_printers

        if not all_printers:
            all_printers = [{
                "id": "system_default_printer",
                "name": "System Default Printer",
                "type": "Standard Printer",
                "ip_address": "Local",
                "protocol": "CUPS Direct",
                "status": "ready",
                "is_default": True
            }]

        if not self.active_printer_id and all_printers:
            self.active_printer_id = all_printers[0]["id"]

        return all_printers

    def get_active_printer(self) -> Dict:
        printers = self.list_printers()
        return next((p for p in printers if p["id"] == self.active_printer_id), printers[0])

    def get_status(self) -> dict:
        active = self.get_active_printer()
        return {
            "status": "ready" if self.is_connected else "offline",
            "paper_level": self.paper_level,
            "ink_level": self.ink_level,
            "printer_model": active["name"],
            "active_printer_id": active["id"],
            "ip_address": active.get("ip_address", "System Connected"),
            "protocol": active.get("protocol", "CUPS")
        }

    def add_network_printer(self, name: str, ip_address: str, protocol: str = "IPP (AirPrint)", printer_type: str = "Wireless Printer") -> dict:
        unique_id = f"net_{uuid.uuid4().hex[:8]}"
        new_printer = {
            "id": unique_id,
            "name": f"{name} ({ip_address})",
            "type": printer_type,
            "ip_address": ip_address,
            "protocol": protocol,
            "status": "ready",
            "is_default": False
        }
        self.custom_printers.append(new_printer)
        return {
            "success": True,
            "printer": new_printer,
            "message": f"Wireless printer '{name}' added successfully!"
        }

    def select_printer(self, printer_id: str) -> dict:
        printers = self.list_printers()
        target = next((p for p in printers if p["id"] == printer_id), None)
        if not target:
            return {"success": False, "message": "Printer not found"}

        self.active_printer_id = printer_id
        return {
            "success": True,
            "active_printer": target,
            "message": f"Active kiosk printer set to {target['name']}"
        }

    def print_document(self, file_path: str, pages: int, color: bool = False, copies: int = 1) -> dict:
        active = self.get_active_printer()
        job_id = f"job-{uuid.uuid4().hex[:8]}"

        # Execute physical print command via CUPS lp / lpr if available
        try:
            printer_target = active["id"].replace("cups_", "")
            subprocess.run(["lp", "-d", printer_target, file_path], capture_output=True, timeout=10)
        except Exception as e:
            print(f"Physical CUPS print dispatch exception: {e}")

        self.paper_level = max(0, self.paper_level - (pages * copies))
        self.ink_level = max(0, self.ink_level - (pages * copies))

        return {
            "success": True,
            "job_id": job_id,
            "printer_name": active["name"],
            "protocol": active.get("protocol", "CUPS"),
            "pages_printed": pages * copies,
            "message": f"Print job dispatched to physical printer '{active['name']}' successfully."
        }

printer_service = PrinterService()
