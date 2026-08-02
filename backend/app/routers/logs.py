from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.models import Log
from app.schemas.schemas import LogResponse

router = APIRouter(prefix="/api/logs", tags=["Logs"])

@router.get("", response_model=List[LogResponse])
def get_system_logs(db: Session = Depends(get_db)):
    logs = db.query(Log).order_by(Log.timestamp.desc()).limit(100).all()
    if not logs:
        # Seed initial system log if empty
        log = Log(level="INFO", module="System", message="Printing Kiosk System Initialized")
        db.add(log)
        db.commit()
        logs = db.query(Log).order_by(Log.timestamp.desc()).all()
    return logs
