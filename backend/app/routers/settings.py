from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.models import Setting
from app.schemas.schemas import SettingResponse, SettingBase

router = APIRouter(prefix="/api/settings", tags=["Settings"])

@router.get("", response_model=List[SettingResponse])
def get_settings(db: Session = Depends(get_db)):
    settings_list = db.query(Setting).all()
    if not settings_list:
        defaults = [
            Setting(key="business_name", value="Self-Service Print Station", description="Kiosk Display Name"),
            Setting(key="kiosk_mode", value="true", description="Fullscreen auto kiosk mode"),
            Setting(key="currency_symbol", value="₱", description="Display currency symbol"),
            Setting(key="idle_timeout_seconds", value="60", description="Auto logout / reset timer")
        ]
        db.add_all(defaults)
        db.commit()
        settings_list = db.query(Setting).all()
    return settings_list

@router.put("/{key}", response_model=SettingResponse)
def update_setting(key: str, data: SettingBase, db: Session = Depends(get_db)):
    setting = db.query(Setting).filter(Setting.key == key).first()
    if not setting:
        setting = Setting(key=key, value=data.value, description=data.description)
        db.add(setting)
    else:
        setting.value = data.value
        if data.description:
            setting.description = data.description

    db.commit()
    db.refresh(setting)
    return setting
