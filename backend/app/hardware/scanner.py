import uuid
import os
from PIL import Image, ImageDraw, ImageFont

class ScannerService:
    def __init__(self):
        self.is_ready = True
        self.scanner_model = "Mock SANE Flatbed Scanner"
        self.scans_dir = "scans"
        os.makedirs(self.scans_dir, exist_ok=True)

    def get_status(self) -> dict:
        return {
            "status": "ready" if self.is_ready else "busy",
            "scanner_model": self.scanner_model
        }

    def _create_mock_document_image(self, title: str, subtitle: str) -> Image.Image:
        """Helper to create a realistic scanned document canvas image."""
        width, height = 800, 1100
        img = Image.new("RGB", (width, height), color=(250, 250, 250))
        draw = ImageDraw.Draw(img)

        # Header border line
        draw.rectangle([40, 40, width - 40, height - 40], outline=(200, 200, 200), width=3)
        draw.rectangle([60, 60, width - 60, 140], fill=(37, 99, 235))

        draw.text((80, 85), title.upper(), fill=(255, 255, 255))
        draw.text((80, 115), subtitle, fill=(220, 220, 220))

        # Simulated scanned text lines
        y = 180
        for i in range(16):
            w_line = 300 if i % 4 == 3 else 650
            draw.rectangle([80, y, 80 + w_line, y + 14], fill=(220, 225, 230))
            y += 35

        return img

    def _create_mock_id_side_image(self, side_name: str) -> Image.Image:
        """Creates a mock ID card side graphic (Front or Back)."""
        width, height = 500, 320
        img = Image.new("RGB", (width, height), color=(240, 244, 248))
        draw = ImageDraw.Draw(img)

        # ID Card border & header bar
        draw.rectangle([10, 10, width - 10, height - 10], outline=(30, 41, 59), width=3)
        draw.rectangle([12, 12, width - 12, 60], fill=(6, 182, 212))
        draw.text((25, 25), f"IDENTIFICATION CARD ({side_name.upper()})", fill=(255, 255, 255))

        if side_name.lower() == "front":
            # Photo placeholder box
            draw.rectangle([30, 80, 150, 240], fill=(148, 163, 184), outline=(100, 116, 139), width=2)
            draw.ellipse([70, 110, 110, 150], fill=(203, 213, 225))
            draw.rectangle([50, 160, 130, 220], fill=(203, 213, 225))

            # Name & ID Fields
            draw.text((170, 85), "NAME: JOHN CITIZEN DOE", fill=(15, 23, 42))
            draw.text((170, 120), "ID NO: 1234-5678-9012", fill=(15, 23, 42))
            draw.text((170, 155), "DOB: 15 JAN 1992", fill=(71, 85, 105))
            draw.text((170, 190), "NATIONALITY: FILIPINO", fill=(71, 85, 105))
            draw.text((170, 225), "EXPIRES: 2030-12-31", fill=(71, 85, 105))
        else:
            # Back side details (Barcode, Address, Signature)
            draw.text((30, 80), "ADDRESS: 123 KIOSK STATION WAY, MANILA", fill=(15, 23, 42))
            draw.text((30, 115), "EMERGENCY CONTACT: +63 917 123 4567", fill=(71, 85, 105))
            draw.text((30, 150), "SIGNATURE: J. Doe", fill=(100, 116, 139))
            
            # Simulated barcode
            draw.rectangle([30, 190, 470, 270], fill=(255, 255, 255), outline=(0, 0, 0))
            for b in range(40, 460, 12):
                draw.rectangle([b, 200, b + 6, 260], fill=(0, 0, 0))

        return img

    def scan_page(self, dpi: int = 300, color: bool = True) -> dict:
        if not self.is_ready:
            return {"success": False, "message": "Scanner busy"}

        scan_id = f"scan-{uuid.uuid4().hex[:8]}"
        img = self._create_mock_document_image("STANDARD SCANNED DOCUMENT", f"DPI: {dpi} | High Resolution Scan")

        preview_filename = f"{scan_id}_preview.png"
        preview_path = os.path.join(self.scans_dir, preview_filename)
        img.save(preview_path, format="PNG")

        pdf_path = os.path.join(self.scans_dir, f"{scan_id}.pdf")
        img.save(pdf_path, "PDF", resolution=float(dpi))

        return {
            "success": True,
            "scan_id": scan_id,
            "preview_url": f"/api/scanner/preview-image/{preview_filename}",
            "file_path": pdf_path,
            "pages": 1,
            "message": "Document scanned successfully with visual preview"
        }

    def scan_id_side(self, side: str, session_id: str = None) -> dict:
        if not session_id:
            session_id = f"idscan-{uuid.uuid4().hex[:8]}"

        side_img = self._create_mock_id_side_image(side)
        filename = f"{session_id}_{side.lower()}.png"
        filepath = os.path.join(self.scans_dir, filename)
        side_img.save(filepath, "PNG")

        return {
            "success": True,
            "session_id": session_id,
            "side": side.lower(),
            "preview_url": f"/api/scanner/preview-image/{filename}",
            "message": f"ID Card {side.upper()} side scanned successfully"
        }

    def merge_id_card_sides(self, session_id: str) -> dict:
        """Merges Front and Back ID Card scans onto a single A4 page canvas (2-in-1 Copy)."""
        front_path = os.path.join(self.scans_dir, f"{session_id}_front.png")
        back_path = os.path.join(self.scans_dir, f"{session_id}_back.png")

        # Fallback if one side is missing
        if not os.path.exists(front_path):
            self._create_mock_id_side_image("front").save(front_path, "PNG")
        if not os.path.exists(back_path):
            self._create_mock_id_side_image("back").save(back_path, "PNG")

        front_img = Image.open(front_path)
        back_img = Image.open(back_path)

        # Single A4 Page Canvas (800x1100)
        canvas_width, canvas_height = 800, 1100
        canvas = Image.new("RGB", (canvas_width, canvas_height), color=(255, 255, 255))
        draw = ImageDraw.Draw(canvas)

        # Header Title
        draw.rectangle([0, 0, canvas_width, 80], fill=(15, 23, 42))
        draw.text((40, 28), "OFFICIAL ID CARD COPY (2-IN-1 SINGLE PAGE)", fill=(255, 255, 255))

        # Position Front Side
        draw.rectangle([135, 130, 665, 470], outline=(200, 200, 200), width=2)
        draw.text((140, 105), "FRONT SIDE", fill=(100, 116, 139))
        canvas.paste(front_img, (150, 140))

        # Position Back Side
        draw.rectangle([135, 550, 665, 890], outline=(200, 200, 200), width=2)
        draw.text((140, 525), "BACK SIDE", fill=(100, 116, 139))
        canvas.paste(back_img, (150, 560))

        # Footer Notice
        draw.text((40, 1040), "Generated by Kiosk Station • Front & Back Merged Single Page", fill=(148, 163, 184))

        merged_preview_filename = f"{session_id}_merged.png"
        merged_preview_path = os.path.join(self.scans_dir, merged_preview_filename)
        canvas.save(merged_preview_path, "PNG")

        merged_pdf_path = os.path.join(self.scans_dir, f"{session_id}.pdf")
        canvas.save(merged_pdf_path, "PDF", resolution=300.0)

        return {
            "success": True,
            "scan_id": session_id,
            "preview_url": f"/api/scanner/preview-image/{merged_preview_filename}",
            "file_path": merged_pdf_path,
            "pages": 1,
            "message": "ID Card Front & Back merged onto 1 single page canvas successfully"
        }

scanner_service = ScannerService()
