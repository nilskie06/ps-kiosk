from fastapi import APIRouter
from app.hardware.coin import coin_service

router = APIRouter(prefix="/api/coin", tags=["Coin Acceptor"])

@router.get("/status")
def get_coin_status():
    return coin_service.get_status()

@router.post("/reset")
def reset_coin_box():
    return coin_service.reset_coin_count()
