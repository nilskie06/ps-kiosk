from fastapi import APIRouter, Form
from app.hardware.payment import payment_service

router = APIRouter(prefix="/api/payment", tags=["Payment"])

@router.get("/status")
def get_payment_status():
    return payment_service.get_status()

@router.post("/insert-coin")
def insert_coin(coin_value: float = Form(...)):
    return payment_service.insert_coin(coin_value)

@router.post("/refund")
def refund_balance():
    return payment_service.refund_balance()
