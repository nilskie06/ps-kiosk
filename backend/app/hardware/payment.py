class PaymentService:
    def __init__(self):
        self.current_balance = 0.0
        self.coin_box_count = 142
        self.coin_acceptor_ready = True

    def get_status(self) -> dict:
        return {
            "status": "ready" if self.coin_acceptor_ready else "error",
            "current_balance": self.current_balance,
            "coin_count": self.coin_box_count
        }

    def insert_coin(self, value: float) -> dict:
        if not self.coin_acceptor_ready:
            return {"success": False, "message": "Coin acceptor error"}
        
        self.current_balance += value
        self.coin_box_count += 1
        return {
            "success": True,
            "inserted": value,
            "current_balance": self.current_balance,
            "message": f"Received ₱{value:.2f}"
        }

    def deduct_payment(self, amount: float) -> dict:
        if self.current_balance < amount:
            return {
                "success": False,
                "message": f"Insufficient funds. Required: ₱{amount:.2f}, Balance: ₱{self.current_balance:.2f}"
            }
        
        self.current_balance -= amount
        return {
            "success": True,
            "deducted": amount,
            "remaining_balance": self.current_balance
        }

    def refund_balance(self) -> dict:
        refunded = self.current_balance
        self.current_balance = 0.0
        return {
            "success": True,
            "refunded_amount": refunded,
            "current_balance": 0.0,
            "message": f"Refunded ₱{refunded:.2f}"
        }

payment_service = PaymentService()
