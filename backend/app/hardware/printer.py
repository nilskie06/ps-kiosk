import os
import sys
import json
import uuid
import subprocess
from typing import List, Dict

IMAGE_TYPES = (".png", ".jpg", ".jpeg")

# Draws a picture, or each page of a PDF, on paper, scaled to fit inside
# quarter-inch margins. PDF pages are rendered by Windows itself (Windows.Data.Pdf).
# Values arrive as env vars so quotes in them cannot alter the script.
WINDOWS_PRINT = r"""
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$doc = New-Object System.Drawing.Printing.PrintDocument
$doc.PrinterSettings.PrinterName = $env:KIOSK_PRINTER
if (-not $doc.PrinterSettings.IsValid) { throw "Printer not found: $env:KIOSK_PRINTER" }

$isPdf = $env:KIOSK_FILE -like '*.pdf'
if ($isPdf) {
    Add-Type -AssemblyName System.Runtime.WindowsRuntime
    $null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
    $null = [Windows.Data.Pdf.PdfDocument, Windows.Data.Pdf, ContentType = WindowsRuntime]
    $asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() |
        Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 }
    $asTaskResult = $asTask | Where-Object { $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' }
    $asTaskDone = $asTask | Where-Object { $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction' }
    function Wait-Result($operation, [Type]$type) {
        $task = $asTaskResult.MakeGenericMethod($type).Invoke($null, @($operation))
        $task.Wait()
        $task.Result
    }
    $file = Wait-Result ([Windows.Storage.StorageFile]::GetFileFromPathAsync($env:KIOSK_FILE)) ([Windows.Storage.StorageFile])
    $pdf = Wait-Result ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($file)) ([Windows.Data.Pdf.PdfDocument])
    $pageCount = [int]$pdf.PageCount
} else {
    $picture = [System.Drawing.Image]::FromFile($env:KIOSK_FILE)
    $pageCount = 1
}

function Get-PageImage([int]$index) {
    if (-not $isPdf) { return $picture }
    $pdfPage = $pdf.GetPage($index)
    # 200 dpi (page sizes are in 1/96 inch), capped for oversized pages
    $scale = [Math]::Min(200 / 96, 2339 / [Math]::Max($pdfPage.Size.Width, $pdfPage.Size.Height))
    $options = New-Object Windows.Data.Pdf.PdfPageRenderOptions
    $options.DestinationWidth = [uint32]($pdfPage.Size.Width * $scale)
    $options.DestinationHeight = [uint32]($pdfPage.Size.Height * $scale)
    $stream = New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
    $asTaskDone.Invoke($null, @($pdfPage.RenderToStreamAsync($stream, $options))).Wait()
    $pdfPage.Dispose()
    return [System.Drawing.Image]::FromStream([System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($stream))
}

# Black & white is applied here so it does not depend on the driver
$matrix = New-Object System.Drawing.Imaging.ColorMatrix
foreach ($column in 0..2) {
    $matrix.Item(0, $column) = 0.299
    $matrix.Item(1, $column) = 0.587
    $matrix.Item(2, $column) = 0.114
}
$attributes = New-Object System.Drawing.Imaging.ImageAttributes
$attributes.SetColorMatrix($matrix)

$doc.PrintController = New-Object System.Drawing.Printing.StandardPrintController
$doc.DefaultPageSettings.Color = $env:KIOSK_COLOR -eq '1'
$doc.DefaultPageSettings.Margins = New-Object System.Drawing.Printing.Margins(25, 25, 25, 25)
$doc.OriginAtMargins = $true
$doc.add_QueryPageSettings({
    param($source, $query)
    if ($isPdf) {
        $pdfPage = $pdf.GetPage($script:index)
        $size = $pdfPage.Size
        $pdfPage.Dispose()
    } else {
        $size = $picture.Size
    }
    $query.PageSettings.Landscape = $size.Width -gt $size.Height
})
$doc.add_PrintPage({
    param($source, $page)
    try {
        $image = Get-PageImage $script:index
        $area = $page.MarginBounds
        $scale = [Math]::Min($area.Width / $image.Width, $area.Height / $image.Height)
        $w = [int]($image.Width * $scale)
        $h = [int]($image.Height * $scale)
        $target = New-Object System.Drawing.Rectangle([int](($area.Width - $w) / 2), [int](($area.Height - $h) / 2), $w, $h)
        if ($env:KIOSK_COLOR -eq '1') {
            $page.Graphics.DrawImage($image, $target)
        } else {
            # Converting in memory first is many times faster than recolouring on the printer surface
            $gray = New-Object System.Drawing.Bitmap($image.Width, $image.Height, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
            $canvas = [System.Drawing.Graphics]::FromImage($gray)
            $canvas.Clear([System.Drawing.Color]::White)
            $whole = New-Object System.Drawing.Rectangle(0, 0, $image.Width, $image.Height)
            $canvas.DrawImage($image, $whole, 0, 0, $image.Width, $image.Height, [System.Drawing.GraphicsUnit]::Pixel, $attributes)
            $canvas.Dispose()
            $page.Graphics.DrawImage($gray, $target)
            $gray.Dispose()
        }
        if ($isPdf) { $image.Dispose() }
        $script:index++
        $page.HasMorePages = $script:index -lt $pageCount
    } catch {
        # Remember the error and abandon the job, so it is not reported as printed
        $script:failure = $_
        $page.Cancel = $true
    }
})

for ($copy = 0; $copy -lt [int]$env:KIOSK_COPIES; $copy++) {
    $script:index = 0
    $doc.Print()
    if ($script:failure) { throw $script:failure }
}
"""

class PrinterService:
    def __init__(self):
        self.is_connected = True
        self.paper_level = 100
        self.ink_level = 100
        self.custom_printers: List[Dict] = []
        self.active_printer_id = ""

    def _get_windows_printers(self) -> List[Dict]:
        """Queries physical/system printers on Windows using CIM/PowerShell."""
        windows_printers = []
        try:
            cmd = ["powershell", "-Command", "Get-CimInstance Win32_Printer | Select-Object Name, Default, PortName | ConvertTo-Json"]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if res.returncode == 0 and res.stdout.strip():
                data = json.loads(res.stdout.strip())
                if isinstance(data, dict):
                    data = [data]
                
                for idx, item in enumerate(data):
                    name = item.get("Name", "Unknown Printer")
                    port = item.get("PortName", "")
                    is_default = item.get("Default", False)
                    
                    printer_type = "Physical Printer (USB/Wired)" if "USB" in port.upper() else "System Printer"
                    if "WSD" in port.upper() or "IP_" in port.upper():
                        printer_type = "Network Printer"
                        
                    windows_printers.append({
                        "id": f"win_{name.replace(' ', '_')}",
                        "name": name,
                        "type": printer_type,
                        "ip_address": port,
                        "protocol": "Windows Print Spooler",
                        "status": "ready",
                        "is_default": is_default
                    })
        except Exception as e:
            print(f"Error querying Windows printers: {e}")
        return windows_printers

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
        import sys
        if sys.platform == "win32":
            real_printers = self._get_windows_printers()
        else:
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

        # Send to the OS print system (CUPS on Linux/macOS, spooler on Windows) and
        # wait for the result, so a failed dispatch is never reported as success.
        try:
            abs_path = os.path.abspath(file_path)
            copies = max(1, copies)
            extension = os.path.splitext(abs_path)[1].lower()
            is_image = extension in IMAGE_TYPES

            if sys.platform == "win32" and (is_image or extension == ".pdf"):
                res = subprocess.run(
                    ["powershell", "-NoProfile", "-Command", WINDOWS_PRINT],
                    env={**os.environ, "KIOSK_FILE": abs_path, "KIOSK_PRINTER": active["name"],
                         "KIOSK_COPIES": str(copies), "KIOSK_COLOR": "1" if color else "0"},
                    capture_output=True, text=True, timeout=120 + 10 * pages * copies
                )
            elif sys.platform == "win32":
                # Values are passed as env vars so quotes in them cannot alter the script
                script = (
                    "$ErrorActionPreference = 'Stop'; "
                    "Get-Content -LiteralPath $env:KIOSK_FILE | Out-Printer -Name $env:KIOSK_PRINTER"
                )
                res = subprocess.run(
                    ["powershell", "-NoProfile", "-Command", script],
                    env={**os.environ, "KIOSK_FILE": abs_path, "KIOSK_PRINTER": active["name"]},
                    capture_output=True, text=True, timeout=60
                )
            else:
                printer_target = active["id"].replace("cups_", "")
                options = ["-n", str(copies)]
                if is_image:
                    options += ["-o", "fit-to-page"]
                if not color:
                    options += ["-o", "print-color-mode=monochrome"]
                res = subprocess.run(
                    ["lp", "-d", printer_target, *options, abs_path],
                    capture_output=True, text=True, timeout=10
                )
            error = None if res.returncode == 0 else (res.stderr.strip() or f"exit code {res.returncode}")
        except Exception as e:
            error = str(e)

        if error:
            print(f"Physical print dispatch failed: {error}")
            return {
                "success": False,
                "printer_name": active["name"],
                "error": error,
                "message": f"Could not send the job to printer '{active['name']}'."
            }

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
