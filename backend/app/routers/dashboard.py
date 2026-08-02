import psutil
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.session import get_db
from app.models.models import Transaction, MachineStatus
from app.schemas.schemas import DashboardStats, MachineStatusResponse
from app.hardware.printer import printer_service
from app.hardware.payment import payment_service
from app.hardware.coin import coin_service

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

def get_system_telemetry():
    try:
        ram = psutil.virtual_memory().percent
        storage = psutil.disk_usage('/').percent
        # Raspberry Pi CPU temp or fallback
        cpu_temp = 43.2
        if hasattr(psutil, "sensors_temperatures"):
            temps = psutil.sensors_temperatures()
            if "cpu_thermal" in temps and temps["cpu_thermal"]:
                cpu_temp = temps["cpu_thermal"][0].current
    except Exception:
        ram, storage, cpu_temp = 35.0, 28.0, 42.5
    return cpu_temp, ram, storage

@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    total_transactions = db.query(Transaction).count()
    revenue_query = db.query(func.sum(Transaction.amount)).filter(Transaction.payment_status == "completed").scalar()
    total_revenue = revenue_query if revenue_query is not None else 0.0

    print_count = db.query(Transaction).filter(Transaction.service_type == "print").count()
    scan_count = db.query(Transaction).filter(Transaction.service_type == "scan").count()

    cpu_temp, ram, storage = get_system_telemetry()

    return {
        "total_transactions": total_transactions,
        "total_revenue": round(total_revenue, 2),
        "print_jobs_count": print_count,
        "scan_jobs_count": scan_count,
        "paper_level": printer_service.paper_level,
        "ink_level": printer_service.ink_level,
        "coin_count": coin_service.coin_box_count,
        "cpu_temp": round(cpu_temp, 1),
        "ram_usage": round(ram, 1),
        "storage_usage": round(storage, 1)
    }

@router.get("/status", response_model=MachineStatusResponse)
def get_machine_status(db: Session = Depends(get_db)):
    cpu_temp, ram, storage = get_system_telemetry()
    machine = db.query(MachineStatus).first()
    if not machine:
        machine = MachineStatus(
            status="online",
            paper_level=printer_service.paper_level,
            ink_level=printer_service.ink_level,
            coin_count=coin_service.coin_box_count,
            coin_capacity=1000,
            cpu_temp=cpu_temp,
            ram_usage=ram,
            storage_usage=storage,
            printer_status="ready",
            scanner_status="ready",
            coin_status="ready"
        )
        db.add(machine)
        db.commit()
        db.refresh(machine)
    else:
        machine.cpu_temp = cpu_temp
        machine.ram_usage = ram
        machine.storage_usage = storage
        machine.coin_count = coin_service.coin_box_count
        db.commit()

    return machine
