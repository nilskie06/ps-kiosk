from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.config.config import settings
from app.database.session import engine, Base, SessionLocal
from app.models import models
from app.services.auth_service import hash_password
from app.hardware.printer import printer_service

# Import routers
from app.routers import auth, dashboard, pricing, transactions, printer, scanner, payment, settings as settings_router, coin, logs, reports

# Create database tables
Base.metadata.create_all(bind=engine)

def auto_migrate_sqlite():
    """Ensure missing columns from Specification v1.0 exist in SQLite database."""
    with engine.connect() as conn:
        # Check users table columns
        cols = [row[1] for row in conn.execute(text("PRAGMA table_info(users)"))]
        if "name" not in cols:
            conn.execute(text("ALTER TABLE users ADD COLUMN name VARCHAR(100) DEFAULT 'Administrator'"))

        # Check transactions table columns
        tx_cols = [row[1] for row in conn.execute(text("PRAGMA table_info(transactions)"))]
        if "reference" not in tx_cols:
            conn.execute(text("ALTER TABLE transactions ADD COLUMN reference VARCHAR(50)"))
        if "payment" not in tx_cols:
            conn.execute(text("ALTER TABLE transactions ADD COLUMN payment FLOAT DEFAULT 0.0"))
        if "change" not in tx_cols:
            conn.execute(text("ALTER TABLE transactions ADD COLUMN change FLOAT DEFAULT 0.0"))

        # Check machine_status table columns
        m_cols = [row[1] for row in conn.execute(text("PRAGMA table_info(machine_status)"))]
        if "cpu_temp" not in m_cols:
            conn.execute(text("ALTER TABLE machine_status ADD COLUMN cpu_temp FLOAT DEFAULT 42.5"))
        if "ram_usage" not in m_cols:
            conn.execute(text("ALTER TABLE machine_status ADD COLUMN ram_usage FLOAT DEFAULT 35.0"))
        if "storage_usage" not in m_cols:
            conn.execute(text("ALTER TABLE machine_status ADD COLUMN storage_usage FLOAT DEFAULT 28.0"))
        if "printer_status" not in m_cols:
            conn.execute(text("ALTER TABLE machine_status ADD COLUMN printer_status VARCHAR(50) DEFAULT 'ready'"))
        if "scanner_status" not in m_cols:
            conn.execute(text("ALTER TABLE machine_status ADD COLUMN scanner_status VARCHAR(50) DEFAULT 'ready'"))
        if "coin_status" not in m_cols:
            conn.execute(text("ALTER TABLE machine_status ADD COLUMN coin_status VARCHAR(50) DEFAULT 'ready'"))

        conn.commit()

auto_migrate_sqlite()

# Seed initial admin user if non-existent
def init_db():
    db = SessionLocal()
    admin = db.query(models.User).filter(models.User.username == "admin").first()
    if not admin:
        admin = models.User(
            name="System Administrator",
            username="admin",
            password_hash=hash_password("admin123"),
            role="admin",
            is_active=True
        )
        db.add(admin)
        db.commit()
    db.close()

init_db()

def restore_selected_printer():
    """Use the printer chosen in the admin panel, not just the first one listed."""
    db = SessionLocal()
    setting = db.query(models.Setting).filter(models.Setting.key == "selected_printer_id").first()
    if setting and setting.value:
        printer_service.select_printer(setting.value)
    db.close()

restore_selected_printer()

app = FastAPI(
    title=settings.APP_NAME,
    description="Self-Service Printing & Scanning Kiosk REST API",
    version="1.0.0"
)

# CORS setup for Vue 3 frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(pricing.router)
app.include_router(transactions.router)
app.include_router(printer.router)
app.include_router(scanner.router)
app.include_router(payment.router)
app.include_router(settings_router.router)
app.include_router(coin.router)
app.include_router(logs.router)
app.include_router(reports.router)

@app.get("/")
def root():
    return {
        "status": "online",
        "app_name": settings.APP_NAME,
        "docs_url": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
