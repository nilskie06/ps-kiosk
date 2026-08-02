import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.models import Transaction
from app.schemas.schemas import TransactionResponse, TransactionCreate

router = APIRouter(prefix="/api/transactions", tags=["Transactions"])

@router.get("", response_model=List[TransactionResponse])
def list_transactions(db: Session = Depends(get_db)):
    return db.query(Transaction).order_by(Transaction.created_at.desc()).limit(100).all()

@router.post("", response_model=TransactionResponse)
def create_transaction(tx: TransactionCreate, db: Session = Depends(get_db)):
    code = f"TX-{uuid.uuid4().hex[:8].upper()}"
    new_tx = Transaction(
        transaction_code=code,
        service_type=tx.service_type,
        pages=tx.pages,
        amount=tx.amount,
        payment_status="completed",
        job_status="queued",
        file_path=tx.file_path
    )
    db.add(new_tx)
    db.commit()
    db.refresh(new_tx)
    return new_tx
