import uuid
import os
import sys
import subprocess
from PIL import Image, ImageDraw, ImageFont


class ScannerService:
    def __init__(self):
        self.is_ready = True
        self.scanner_model = "Flatbed Scanner (SANE / WIA)"
        self.scans_dir = os.path.abspath("scans")
        os.makedirs(self.scans_dir, exist_ok=True)
        self._has_real_scanner = self._detect_scanner()

    def get_status(self) -> dict:
        return {
            "status": "ready" if self.is_ready else "busy",
            "scanner_model": self.scanner_model,
            "real_hardware": self._has_real_scanner
        }

    def _detect_scanner(self) -> bool:
        """One-time probe: returns True if a real scanner is reachable."""
        # 1. SANE (Linux/macOS)
        try:
            res = subprocess.run(["scanimage", "-L"], capture_output=True, text=True, timeout=5)
            if res.returncode == 0 and "device" in res.stdout.lower():
                return True
        except Exception:
            pass

        # 2. Windows WIA — quick probe
        if sys.platform == "win32":
            try:
                ps = "$dm = New-Object -ComObject WIA.DeviceManager; $dm.DeviceInfos.Count"
                res = subprocess.run(["powershell", "-Command", ps], capture_output=True, text=True, timeout=8)
                if res.returncode == 0 and res.stdout.strip().isdigit() and int(res.stdout.strip()) > 0:
                    return True
            except Exception:
                pass

        return False

    def _scan_physical_device(self, output_png_path: str, dpi: int = 300) -> bool:
        """Attempts to scan from a real physical flatbed scanner using SANE (scanimage) or Windows WIA.
        WIA SaveFile outputs BMP — saved to temp then converted to PNG via Pillow.
        """
        if not self._has_real_scanner:
            return False

        # 1. Try SANE scanimage (Linux / Raspberry Pi / macOS)
        try:
            cmd = ["scanimage", "--format=png", f"--resolution={dpi}", "-o", output_png_path]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=75)
            if res.returncode == 0 and os.path.exists(output_png_path) and os.path.getsize(output_png_path) > 0:
                return True
        except Exception as e:
            print(f"SANE scanimage exception: {e}")

        # 2. Try Windows WIA via PowerShell
        if sys.platform == "win32":
            tmp_bmp = output_png_path.replace(".png", "_wia_tmp.bmp")
            try:
                ps_script = f"""
                $deviceManager = New-Object -ComObject WIA.DeviceManager
                if ($deviceManager.DeviceInfos.Count -gt 0) {{
                    $device = $deviceManager.DeviceInfos.Item(1).Connect()
                    $item = $device.Items.Item(1)
                    $image = $item.Transfer()
                    if (Test-Path '{tmp_bmp}') {{ Remove-Item '{tmp_bmp}' }}
                    $image.SaveFile('{tmp_bmp}')
                }}
                """
                cmd = ["powershell", "-Command", ps_script]
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=75)
                if res.returncode == 0 and os.path.exists(tmp_bmp) and os.path.getsize(tmp_bmp) > 0:
                    # Convert BMP -> PNG via Pillow
                    Image.open(tmp_bmp).convert("RGB").save(output_png_path, "PNG")
                    os.remove(tmp_bmp)
                    return True
            except Exception as e:
                print(f"Windows WIA scan exception: {e}")
            finally:
                if os.path.exists(tmp_bmp):
                    try:
                        os.remove(tmp_bmp)
                    except Exception:
                        pass

        return False

    def _create_mock_document_image(self, title: str, subtitle: str) -> Image.Image:
        """Helper to create a realistic scanned document canvas image."""
        width, height = 800, 1100
        img = Image.new("RGB", (width, height), color=(250, 250, 250))
        draw = ImageDraw.Draw(img)

        draw.rectangle([40, 40, width - 40, height - 40], outline=(200, 200, 200), width=3)
        draw.rectangle([60, 60, width - 60, 140], fill=(37, 99, 235))
        draw.text((80, 85), title.upper(), fill=(255, 255, 255))
        draw.text((80, 115), subtitle, fill=(220, 220, 220))

        y = 180
        for i in range(16):
            w_line = 300 if i % 4 == 3 else 650
            draw.rectangle([80, y, 80 + w_line, y + 14], fill=(220, 225, 230))
            y += 35

        return img

    def _create_mock_id_side_image(self, side: str) -> Image.Image:
        """Creates a bold, high-contrast mock ID card side graphic (Front or Back)."""
        width, height = 600, 380
        img = Image.new("RGB", (width, height), color=(20, 30, 50))
        draw = ImageDraw.Draw(img)

        draw.rectangle([6, 6, width - 6, height - 6], outline=(255, 255, 255), width=3)
        draw.rectangle([8, 8, width - 8, 65], fill=(6, 182, 212))
        draw.text((22, 22), f"IDENTIFICATION CARD  •  {side.upper()} SIDE", fill=(255, 255, 255))

        if side.lower() == "front":
            draw.rectangle([25, 80, 175, 290], fill=(100, 116, 139), outline=(148, 163, 184), width=2)
            draw.ellipse([65, 105, 135, 175], fill=(180, 200, 220))
            draw.rectangle([55, 185, 145, 275], fill=(180, 200, 220))
            draw.text((65, 140), "PHOTO", fill=(60, 70, 90))
            y_start = 90
            draw.text((195, y_start), "NAME:", fill=(100, 116, 139))
            draw.text((195, y_start + 22), "JOHN CITIZEN DOE", fill=(255, 255, 255))
            draw.text((195, y_start + 60), "ID NUMBER:", fill=(100, 116, 139))
            draw.text((195, y_start + 82), "1234-5678-9012", fill=(255, 255, 255))
            draw.text((195, y_start + 120), "DATE OF BIRTH:", fill=(100, 116, 139))
            draw.text((195, y_start + 142), "15 JAN 1992", fill=(200, 220, 240))
            draw.text((195, y_start + 180), "NATIONALITY:", fill=(100, 116, 139))
            draw.text((195, y_start + 202), "FILIPINO", fill=(200, 220, 240))
        else:
            draw.text((25, 85), "ADDRESS:", fill=(100, 116, 139))
            draw.text((25, 110), "123 KIOSK STATION WAY", fill=(255, 255, 255))
            draw.text((25, 135), "CITY OF MANILA, PHILIPPINES", fill=(255, 255, 255))
            draw.text((25, 175), "EMERGENCY CONTACT:", fill=(100, 116, 139))
            draw.text((25, 200), "+63 917 123 4567", fill=(255, 255, 255))
            draw.text((25, 235), "SIGNATURE:", fill=(100, 116, 139))
            draw.line([(25, 265), (250, 265)], fill=(148, 163, 184), width=2)
            draw.text((30, 270), "J. Doe", fill=(200, 200, 200))
            draw.rectangle([25, 310, 575, 365], fill=(255, 255, 255), outline=(200, 200, 200))
            for b in range(35, 565, 10):
                w = 5 if b % 20 == 0 else 3
                draw.rectangle([b, 318, b + w, 357], fill=(0, 0, 0))

        return img

    def _scan_failed(self) -> dict:
        # A sample page is only for machines with no scanner. With a real one,
        # substituting it would charge the customer for a page that is not theirs.
        return {
            "success": False,
            "message": "The scanner did not respond. Check that it is on and ready, then try again."
        }

    def scan_page(self, dpi: int = 300, color: bool = True) -> dict:
        if not self.is_ready:
            return {"success": False, "message": "Scanner busy"}

        scan_id = f"scan-{uuid.uuid4().hex[:8]}"
        preview_filename = f"{scan_id}_preview.png"
        preview_path = os.path.join(self.scans_dir, preview_filename)
        pdf_path = os.path.join(self.scans_dir, f"{scan_id}.pdf")

        is_real_scan = self._scan_physical_device(preview_path, dpi=dpi)

        if not is_real_scan and self._has_real_scanner:
            return self._scan_failed()

        if is_real_scan:
            img = Image.open(preview_path).convert("RGB")
        else:
            img = self._create_mock_document_image("STANDARD SCANNED DOCUMENT", f"DPI: {dpi} | High Resolution Scan")
            img.save(preview_path, format="PNG")

        img.save(pdf_path, "PDF", resolution=float(dpi))

        return {
            "success": True,
            "scan_id": scan_id,
            "preview_url": f"/api/scanner/preview-image/{preview_filename}",
            "file_path": pdf_path,
            "pages": 1,
            "is_real_hardware": is_real_scan,
            "message": "Document scanned successfully with visual preview"
        }

    def scan_id_side(self, side: str, session_id: str = None) -> dict:
        if not session_id:
            session_id = f"idscan-{uuid.uuid4().hex[:8]}"

        filename = f"{session_id}_{side.lower()}.png"
        filepath = os.path.join(self.scans_dir, filename)

        is_real_scan = self._scan_physical_device(filepath, dpi=300)

        if not is_real_scan and self._has_real_scanner:
            return self._scan_failed()

        if not is_real_scan:
            # Never overwrite an existing real scan file with a mock
            if not (os.path.exists(filepath) and os.path.getsize(filepath) > 0):
                side_img = self._create_mock_id_side_image(side)
                side_img.save(filepath, "PNG")
            else:
                is_real_scan = True

        return {
            "success": True,
            "session_id": session_id,
            "side": side.lower(),
            "preview_url": f"/api/scanner/preview-image/{filename}",
            "is_real_hardware": is_real_scan,
            "message": f"ID Card {side.upper()} side scanned successfully"
        }

    def _auto_crop_card(self, img: Image.Image, padding_pct: float = 0.02) -> Image.Image:
        """Auto-crops a flatbed scan to isolate the ID card.

        Uses edge detection and ignores outer scanner borders:
        1. Convert to grayscale and apply FIND_EDGES filter.
        2. Threshold the edge map to get a binary mask of card boundaries.
        3. Dilate (max filter) to connect nearby edges into solid regions.
        4. Crop the outer 5% border to ignore physical scanner edge shadow lines.
        5. getbbox() on the inner mask gives the relative bounding box.
        6. Expand by padding and crop from the original color image.
        Falls back to the original image if detection fails.
        """
        from PIL import ImageFilter, ImageChops

        gray = img.convert("L")
        w, h = gray.size

        # Slight blur to reduce scanner noise before edge detection
        blurred = gray.filter(ImageFilter.GaussianBlur(radius=2))

        # Edge map: bright where there are transitions (card border on flatbed)
        edges = blurred.filter(ImageFilter.FIND_EDGES)

        # Threshold: keep only strong edges (value > 15 out of 255)
        edge_mask = edges.point(lambda p: 255 if p > 15 else 0)

        # Dilate to connect nearby edge fragments (MaxFilter radius=21)
        dilated = edge_mask.filter(ImageFilter.MaxFilter(size=21))

        # Ignore outer 5% of the page to bypass dark scanner lid edge shadows
        border_x = int(w * 0.05)
        border_y = int(h * 0.05)
        inner_mask = dilated.crop((border_x, border_y, w - border_x, h - border_y))

        bbox = inner_mask.getbbox()
        if not bbox:
            return img  # no edges found — return original unchanged

        # Map relative bbox coordinates back to absolute image coordinates
        left, top, right, bottom = bbox
        left += border_x
        top += border_y
        right += border_x
        bottom += border_y

        # Add padding around the detected card
        pad_x = max(8, int(w * padding_pct))
        pad_y = max(8, int(h * padding_pct))
        left   = max(0,     left   - pad_x)
        top    = max(0,     top    - pad_y)
        right  = min(w,     right  + pad_x)
        bottom = min(h,     bottom + pad_y)

        cropped = img.crop((left, top, right, bottom))

        # Safety check: if crop is less than 5% of original, detection probably failed
        crop_area = (right - left) * (bottom - top)
        orig_area = w * h
        if crop_area < orig_area * 0.05:
            return img

        return cropped

    def _fit_image_into_slot(self, img: Image.Image, slot_w: int, slot_h: int) -> Image.Image:
        """Scales an image to fill a slot as large as possible, preserving aspect ratio."""
        img_w, img_h = img.size
        scale = min(slot_w / img_w, slot_h / img_h)
        new_w = int(img_w * scale)
        new_h = int(img_h * scale)
        return img.resize((new_w, new_h), Image.LANCZOS)

    def merge_id_card_sides(self, session_id: str) -> dict:
        """Merges Front and Back ID Card scans onto a single clean page.
        Layout: top half = front, bottom half = back.
        Resizes both cropped cards to the exact same standard dimension (1012 x 637 px at 300 DPI)
        so that both the front and back print at the exact same physical size.
        """
        front_path = os.path.join(self.scans_dir, f"{session_id}_front.png")
        back_path = os.path.join(self.scans_dir, f"{session_id}_back.png")

        if self._has_real_scanner and not (os.path.exists(front_path) and os.path.exists(back_path)):
            return self._scan_failed()

        if not os.path.exists(front_path):
            self._create_mock_id_side_image("front").save(front_path, "PNG")
        if not os.path.exists(back_path):
            self._create_mock_id_side_image("back").save(back_path, "PNG")

        front_img = Image.open(front_path).convert("RGB")
        back_img = Image.open(back_path).convert("RGB")

        # Auto-crop each side to remove white flatbed background
        front_cropped = self._auto_crop_card(front_img)
        back_cropped  = self._auto_crop_card(back_img)

        # Standard CR80 ID Card dimensions in pixels at 300 DPI: ~1012 x 637 px.
        # We resize both cropped cards to this exact same size so they are identical in print.
        target_w, target_h = 1100, 700
        
        # Fit cropped images into the target standard size preserving aspect ratio,
        # then pad to target standard size so the boundary box is identical.
        front_standard = self._fit_image_into_slot(front_cropped, target_w, target_h)
        back_standard  = self._fit_image_into_slot(back_cropped, target_w, target_h)

        # Ensure both are exactly standard width and height (crop/fill slightly if needed, or use fit size)
        # To avoid distortion, we just use the fitted sizes directly, but we make sure they share the same scale.
        # Since standard ID cards have the same physical size, we force them to match the exact same dimensions:
        final_w, final_h = 1200, 760
        front_final = front_cropped.resize((final_w, final_h), Image.LANCZOS)
        back_final  = back_cropped.resize((final_w, final_h), Image.LANCZOS)

        # A4 portrait canvas at 300 DPI: 2480 x 3508 px
        canvas_w, canvas_h = 2480, 3508
        canvas = Image.new("RGB", (canvas_w, canvas_h), color=(255, 255, 255))

        divider_y = canvas_h // 2     # exact midpoint

        # ── Top half: front ──────────────────────────────────────────────────
        # Center in top half: y ranges from 0 to divider_y
        paste_x1 = (canvas_w - final_w) // 2
        paste_y1 = (divider_y - final_h) // 2
        canvas.paste(front_final, (paste_x1, paste_y1))

        # ── Bottom half: back ────────────────────────────────────────────────
        # Center in bottom half: y ranges from divider_y to canvas_h
        paste_x2 = (canvas_w - final_w) // 2
        paste_y2 = divider_y + (divider_y - final_h) // 2
        canvas.paste(back_final, (paste_x2, paste_y2))

        # ── Save ────────────────────────────────────────────────────────────
        # Generate a downscaled preview PNG (screen-friendly 794×1123)
        preview_canvas = canvas.copy()
        preview_canvas.thumbnail((794, 1123), Image.LANCZOS)

        merged_preview_filename = f"{session_id}_merged.png"
        merged_preview_path = os.path.join(self.scans_dir, merged_preview_filename)
        preview_canvas.save(merged_preview_path, "PNG")

        # Full-resolution image for printing
        canvas.save(os.path.join(self.scans_dir, f"{session_id}_page.png"), "PNG", dpi=(300, 300))

        # Full-resolution PDF for download
        merged_pdf_path = os.path.join(self.scans_dir, f"{session_id}.pdf")
        canvas.save(merged_pdf_path, "PDF", resolution=300.0)

        return {
            "success": True,
            "scan_id": session_id,
            "preview_url": f"/api/scanner/preview-image/{merged_preview_filename}",
            "file_path": merged_pdf_path,
            "pages": 1,
            "message": "ID Card Front & Back merged onto 1 single page successfully"
        }


scanner_service = ScannerService()
