class CoinService:
    def __init__(self):
        self.coin_box_count = 142
        self.coin_acceptor_ready = True
        self.total_inserted = 0.0

    def get_status(self) -> dict:
        return {
            "status": "ready" if self.coin_acceptor_ready else "error",
            "coin_count": self.coin_box_count,
            "total_collected": round(self.coin_box_count * 5.0, 2),
            "acceptor_model": "Multi-Coin Acceptor (Serial Pulse / GPIO)"
        }

    def reset_coin_count(self) -> dict:
        prev = self.coin_box_count
        self.coin_box_count = 0
        return {
            "success": True,
            "reset_count": prev,
            "coin_count": 0,
            "message": f"Coin box emptied. Reset {prev} coins to zero."
        }

coin_service = CoinService()
