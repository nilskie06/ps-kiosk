from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from app.database.session import get_db
from app.models.models import Pricing, Setting
from app.schemas.schemas import PricingResponse, PricingCreate

router = APIRouter(prefix="/api/pricing", tags=["Pricing"])

class CurrencyUpdateRequest(BaseModel):
    currency: str
    symbol: str

DEFAULT_PRICING_DEFAULTS = [
    {"service_type": "print_bw", "paper_size": "A4", "price_per_page": 2.00, "currency": "PHP"},
    {"service_type": "print_bw_duplex", "paper_size": "A4", "price_per_page": 3.50, "currency": "PHP"},
    {"service_type": "print_color", "paper_size": "A4", "price_per_page": 5.00, "currency": "PHP"},
    {"service_type": "print_color_duplex", "paper_size": "A4", "price_per_page": 9.00, "currency": "PHP"},
    {"service_type": "scan", "paper_size": "A4", "price_per_page": 3.00, "currency": "PHP"},
    {"service_type": "scan_id_duplex", "paper_size": "A4", "price_per_page": 5.00, "currency": "PHP"},
    {"service_type": "photocopy_bw", "paper_size": "A4", "price_per_page": 3.00, "currency": "PHP"},
    {"service_type": "photocopy_bw_duplex", "paper_size": "A4", "price_per_page": 4.00, "currency": "PHP"},
    {"service_type": "photocopy_color", "paper_size": "A4", "price_per_page": 6.00, "currency": "PHP"},
    {"service_type": "photocopy_color_duplex", "paper_size": "A4", "price_per_page": 10.00, "currency": "PHP"}
]

@router.get("", response_model=List[PricingResponse])
def get_pricing(db: Session = Depends(get_db)):
    pricings = db.query(Pricing).all()
    existing_types = {p.service_type for p in pricings}

    # Auto-seed any missing duplex or single-sided pricing entries
    added = False
    for item in DEFAULT_PRICING_DEFAULTS:
        if item["service_type"] not in existing_types:
            db.add(Pricing(**item))
            added = True

    # Migrate any legacy 3.0 photocopy_bw entries to 2.50
    for p in pricings:
        if p.service_type == 'photocopy_bw' and p.price_per_page == 3.0:
            p.price_per_page = 3.0
            added = True

    if added:
        db.commit()
        pricings = db.query(Pricing).all()

    return pricings

@router.put("/{pricing_id}", response_model=PricingResponse)
def update_pricing_by_id(pricing_id: int, item: PricingCreate, db: Session = Depends(get_db)):
    pricing = db.query(Pricing).filter(Pricing.id == pricing_id).first()
    if not pricing:
        raise HTTPException(status_code=404, detail="Pricing entry not found")
    
    pricing.price_per_page = item.price_per_page
    pricing.currency = item.currency
    pricing.paper_size = item.paper_size
    pricing.service_type = item.service_type
    
    db.commit()
    db.refresh(pricing)
    return pricing

@router.post("", response_model=PricingResponse)
def create_or_update_pricing(item: PricingCreate, db: Session = Depends(get_db)):
    existing = db.query(Pricing).filter(
        Pricing.service_type == item.service_type,
        Pricing.paper_size == item.paper_size
    ).first()

    if existing:
        existing.price_per_page = item.price_per_page
        existing.currency = item.currency
        db.commit()
        db.refresh(existing)
        return existing
    else:
        new_price = Pricing(**item.model_dump())
        db.add(new_price)
        db.commit()
        db.refresh(new_price)
        return new_price

@router.post("/global-currency")
def set_global_currency(req: CurrencyUpdateRequest, db: Session = Depends(get_db)):
    # Update currency for all pricing items
    db.query(Pricing).update({Pricing.currency: req.currency})
    
    # Update currency symbol in settings
    setting = db.query(Setting).filter(Setting.key == "currency_symbol").first()
    if setting:
        setting.value = req.symbol
    else:
        db.add(Setting(key="currency_symbol", value=req.symbol, description="Display currency symbol"))
        
    db.commit()
    return {"success": True, "currency": req.currency, "symbol": req.symbol}
