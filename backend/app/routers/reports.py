import csv
import io
import datetime
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.session import get_db
from app.models.models import Transaction

router = APIRouter(prefix="/api/reports", tags=["Reports"])

@router.get("/summary")
def get_reports_summary(
    range_type: str = Query("daily", pattern="^(daily|weekly|monthly|yearly)$"),
    db: Session = Depends(get_db)
):
    now = datetime.datetime.utcnow()
    if range_type == "daily":
        start_date = now - datetime.timedelta(days=1)
    elif range_type == "weekly":
        start_date = now - datetime.timedelta(days=7)
    elif range_type == "monthly":
        start_date = now - datetime.timedelta(days=30)
    else: # yearly
        start_date = now - datetime.timedelta(days=365)

    # Filtered transactions
    query = db.query(Transaction).filter(
        Transaction.created_at >= start_date,
        Transaction.payment_status == "completed"
    )

    transactions = query.all()
    total_tx = len(transactions)
    total_revenue = sum(t.amount for t in transactions)
    print_pages = sum(t.pages for t in transactions if t.service_type == "print")
    scan_pages = sum(t.pages for t in transactions if t.service_type == "scan")
    avg_value = (total_revenue / total_tx) if total_tx > 0 else 0.0

    return {
        "range_type": range_type,
        "start_date": start_date.isoformat(),
        "total_revenue": round(total_revenue, 2),
        "total_transactions": total_tx,
        "print_pages": print_pages,
        "scan_pages": scan_pages,
        "avg_transaction_value": round(avg_value, 2)
    }

@router.get("/export/csv")
def export_csv_report(
    range_type: str = Query("daily", pattern="^(daily|weekly|monthly|yearly)$"),
    db: Session = Depends(get_db)
):
    now = datetime.datetime.utcnow()
    if range_type == "daily":
        start_date = now - datetime.timedelta(days=1)
    elif range_type == "weekly":
        start_date = now - datetime.timedelta(days=7)
    elif range_type == "monthly":
        start_date = now - datetime.timedelta(days=30)
    else:
        start_date = now - datetime.timedelta(days=365)

    transactions = db.query(Transaction).filter(
        Transaction.created_at >= start_date
    ).order_by(Transaction.created_at.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Transaction ID", "Reference", "Service Type", "Pages", 
        "Amount (PHP)", "Payment", "Change", "Payment Status", 
        "Job Status", "Timestamp"
    ])

    for t in transactions:
        writer.writerow([
            t.transaction_code,
            t.reference or "",
            t.service_type,
            t.pages,
            f"{t.amount:.2f}",
            f"{t.payment:.2f}",
            f"{t.change:.2f}",
            t.payment_status,
            t.job_status,
            t.created_at.strftime("%Y-%m-%d %H:%M:%S")
        ])

    csv_data = output.getvalue()
    filename = f"kiosk_report_{range_type}_{now.strftime('%Y%m%d_%H%M%S')}.csv"

    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
