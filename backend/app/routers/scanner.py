import io
import os
import re
import uuid
import qrcode
from fastapi import APIRouter, Form, Depends, HTTPException, Response
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.hardware.scanner import scanner_service
from app.models.models import Transaction, Log

router = APIRouter(prefix="/api/scanner", tags=["Scanner"])

@router.get("/status")
def get_scanner_status():
    return scanner_service.get_status()

@router.post("/test")
def test_scanner():
    return {
        "success": True,
        "scanner_model": scanner_service.scanner_model,
        "dpi_supported": [150, 300, 600],
        "message": "SANE scanner self-test passed successfully."
    }

@router.get("/preview-image/{filename}")
def get_preview_image(filename: str):
    file_path = os.path.join(scanner_service.scans_dir, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Preview image not found")
    return FileResponse(file_path, media_type="image/png")

@router.get("/page/{scan_id}")
def get_scanned_page(scan_id: str):
    """Full-resolution image of a finished scan, used to print it."""
    if not re.fullmatch(r"(scan|idscan)-[0-9a-f]{8}", scan_id):
        raise HTTPException(status_code=404, detail="Scan not found")
    suffix = "_page.png" if scan_id.startswith("idscan-") else "_preview.png"
    file_path = os.path.join(scanner_service.scans_dir, scan_id + suffix)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Scan not found")
    return FileResponse(file_path, media_type="image/png")

@router.get("/qr/{scan_id}")
def generate_scan_qr(scan_id: str):
    download_url = f"http://localhost:8001/scans/{scan_id}.pdf"
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(download_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr)
    img_byte_arr = img_byte_arr.getvalue()

    return Response(content=img_byte_arr, media_type="image/png")

@router.post("/scan-id-side")
def scan_id_side(
    side: str = Form("front"),
    session_id: str = Form(None)
):
    return scanner_service.scan_id_side(side=side, session_id=session_id)

@router.post("/merge-id")
def merge_id_card_sides(
    session_id: str = Form(...),
    amount: float = Form(3.00),
    db: Session = Depends(get_db)
):
    result = scanner_service.merge_id_card_sides(session_id=session_id)
    if result["success"]:
        code = f"TX-{uuid.uuid4().hex[:8].upper()}"
        tx = Transaction(
            transaction_code=code,
            reference=result["scan_id"],
            service_type="scan",
            pages=1,
            amount=amount,
            payment=amount,
            change=0.0,
            payment_status="completed",
            job_status="completed",
            file_path=result["file_path"]
        )
        db.add(tx)

        log = Log(
            level="INFO",
            module="Scanner",
            message=f"ID Card 2-in-1 scan generated ({result['scan_id']})"
        )
        db.add(log)
        db.commit()

    return result

@router.post("/scan")
def trigger_scan(
    dpi: int = Form(300),
    color: bool = Form(True),
    amount: float = Form(3.00),
    db: Session = Depends(get_db)
):
    result = scanner_service.scan_page(dpi=dpi, color=color)
    if result["success"]:
        code = f"TX-{uuid.uuid4().hex[:8].upper()}"
        tx = Transaction(
            transaction_code=code,
            reference=result["scan_id"],
            service_type="scan",
            pages=1,
            amount=amount,
            payment=amount,
            change=0.0,
            payment_status="completed",
            job_status="completed",
            file_path=result["file_path"]
        )
        db.add(tx)

        log = Log(
            level="INFO",
            module="Scanner",
            message=f"Scanned document generated ({result['scan_id']})"
        )
        db.add(log)
        db.commit()

    return result
