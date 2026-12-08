from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from pypdf import PdfReader
from app.database.session import get_db
from app.hardware.printer import printer_service
from app.hardware.storage import storage_service
from app.models.models import Transaction, MachineStatus, Setting, Log
import uuid
import os

router = APIRouter(prefix="/api/printer", tags=["Printer"])

class PrinterSelectionRequest(BaseModel):
    printer_id: str

class NetworkPrinterCreateRequest(BaseModel):
    name: str
    ip_address: str
    protocol: str = "IPP (AirPrint)"
    printer_type: str = "Wireless Printer"

@router.get("/status")
def get_printer_status():
    return printer_service.get_status()

@router.post("/test")
def test_printer():
    active = printer_service.get_active_printer()
    
    # Create a temporary test print file
    test_file_path = os.path.join(storage_service.upload_dir, "test_print_page.txt")
    try:
        with open(test_file_path, "w", encoding="utf-8") as f:
            f.write("========================================\n")
            f.write("         KIOSK PRINTER TEST PAGE        \n")
            f.write("========================================\n")
            f.write(f"Printer Name: {active['name']}\n")
            f.write(f"Printer ID:   {active['id']}\n")
            f.write(f"Protocol:     {active.get('protocol', 'N/A')}\n")
            f.write(f"Paper Level:  {printer_service.paper_level}%\n")
            f.write(f"Ink Level:    {printer_service.ink_level}%\n")
            f.write("========================================\n")
            f.write("If you can see this page, the printer connection is working successfully!\n")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create test page file: {e}")
        
    result = printer_service.print_document(
        file_path=test_file_path,
        pages=1,
        copies=1
    )
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail="Test print failed to dispatch")
        
    return {
        "success": True,
        "active_printer": active["name"],
        "paper_level": printer_service.paper_level,
        "ink_level": printer_service.ink_level,
        "message": f"Test print page dispatched to {active['name']} successfully."
    }

@router.get("/available")
def get_available_printers(db: Session = Depends(get_db)):
    printers = printer_service.list_printers()
    
    # Check if active printer setting exists in DB
    setting = db.query(Setting).filter(Setting.key == "selected_printer_id").first()
    if setting and setting.value:
        printer_service.select_printer(setting.value)

    return {
        "active_printer_id": printer_service.active_printer_id,
        "printers": printers
    }

@router.post("/select")
def select_active_printer(req: PrinterSelectionRequest, db: Session = Depends(get_db)):
    res = printer_service.select_printer(req.printer_id)
    if not res["success"]:
        raise HTTPException(status_code=400, detail=res["message"])

    setting = db.query(Setting).filter(Setting.key == "selected_printer_id").first()
    if setting:
        setting.value = req.printer_id
    else:
        db.add(Setting(key="selected_printer_id", value=req.printer_id, description="Active Kiosk Printer Hardware ID"))
    
    db.commit()
    return res

@router.post("/add-network")
def add_network_printer(req: NetworkPrinterCreateRequest, db: Session = Depends(get_db)):
    if not req.name or not req.ip_address:
        raise HTTPException(status_code=400, detail="Printer Name and IP Address are required")
    
    res = printer_service.add_network_printer(
        name=req.name,
        ip_address=req.ip_address,
        protocol=req.protocol,
        printer_type=req.printer_type
    )
    return res

@router.post("/page-count")
def count_pdf_pages(file: UploadFile = File(...)):
    try:
        reader = PdfReader(file.file)
        if reader.is_encrypted:
            reader.decrypt("")  # opens PDFs that only restrict editing/copying
        pages = len(reader.pages)
    except Exception:
        raise HTTPException(status_code=400, detail="This PDF is damaged or password-protected.")
    if pages < 1:
        raise HTTPException(status_code=400, detail="This PDF has no pages.")
    return {"success": True, "pages": pages}

@router.post("/print")
def print_document(
    file: UploadFile = File(...),
    pages: int = Form(1),
    color: bool = Form(False),
    copies: int = Form(1),
    amount: float = Form(0.0),
    db: Session = Depends(get_db)
):
    saved_info = storage_service.save_upload(file.file, file.filename)
    
    result = printer_service.print_document(
        file_path=saved_info["file_path"],
        pages=pages,
        color=color,
        copies=copies
    )
    
    if result["success"]:
        code = f"TX-{uuid.uuid4().hex[:8].upper()}"
        tx = Transaction(
            transaction_code=code,
            service_type="print",
            pages=pages * copies,
            amount=amount,
            payment_status="completed",
            job_status="completed",
            file_path=saved_info["file_path"]
        )
        db.add(tx)

        machine = db.query(MachineStatus).first()
        if machine:
            machine.paper_level = printer_service.paper_level
            machine.ink_level = printer_service.ink_level

        db.commit()
    else:
        db.add(Log(level="ERROR", module="Printer", message=f"Print failed: {result['error']}"[:500]))
        db.commit()

    return result

@router.get("/usb-files")
def list_usb_files():
    return {"success": True, "files": storage_service.list_usb_files()}

@router.get("/bluetooth-devices")
def list_bluetooth_devices():
    return {"success": True, "devices": storage_service.list_bluetooth_devices()}
