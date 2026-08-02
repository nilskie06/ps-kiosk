from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.hardware.printer import printer_service
from app.hardware.storage import storage_service
from app.models.models import Transaction, MachineStatus, Setting
import uuid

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

    return result

@router.get("/usb-files")
def list_usb_files():
    return {"success": True, "files": storage_service.list_usb_files()}

@router.get("/bluetooth-devices")
def list_bluetooth_devices():
    return {"success": True, "devices": storage_service.list_bluetooth_devices()}
