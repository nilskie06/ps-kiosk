import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from app.database.session import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=True, default="Administrator")
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="admin") # "admin", "operator", "technician"
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_code = Column(String(50), unique=True, index=True, nullable=False)
    reference = Column(String(50), nullable=True)
    service_type = Column(String(20), nullable=False) # "print" or "scan"
    pages = Column(Integer, default=1)
    amount = Column(Float, nullable=False)
    payment = Column(Float, default=0.0)
    change = Column(Float, default=0.0)
    payment_status = Column(String(20), default="pending") # "pending", "completed", "cancelled", "refunded"
    job_status = Column(String(20), default="queued") # "queued", "processing", "completed", "failed"
    file_path = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Setting(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, index=True, nullable=False)
    value = Column(Text, nullable=False)
    description = Column(String(255), nullable=True)

class Pricing(Base):
    __tablename__ = "pricing"

    id = Column(Integer, primary_key=True, index=True)
    service_type = Column(String(50), nullable=False) # "print_bw", "print_color", "scan"
    paper_size = Column(String(20), default="A4") # "A4", "Letter", "Legal"
    price_per_page = Column(Float, nullable=False)
    currency = Column(String(10), default="PHP")

class MachineStatus(Base):
    __tablename__ = "machine_status"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String(20), default="online") # "online", "maintenance", "error", "offline"
    paper_level = Column(Integer, default=100)
    ink_level = Column(Integer, default=100)
    coin_count = Column(Integer, default=0)
    coin_capacity = Column(Integer, default=1000)
    cpu_temp = Column(Float, default=42.5) # Telemetry
    ram_usage = Column(Float, default=35.0) # Telemetry
    storage_usage = Column(Float, default=28.0) # Telemetry
    printer_status = Column(String(50), default="ready")
    scanner_status = Column(String(50), default="ready")
    coin_status = Column(String(50), default="ready")
    last_maintenance = Column(DateTime, default=datetime.datetime.utcnow)

class Log(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    level = Column(String(20), default="INFO") # "INFO", "WARNING", "ERROR"
    module = Column(String(50), nullable=True)
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
