from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Auth Schemas
class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    role: str

class UserBase(BaseModel):
    name: Optional[str] = "Administrator"
    username: str
    role: str
    is_active: bool

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Pricing Schemas
class PricingBase(BaseModel):
    service_type: str
    paper_size: str
    price_per_page: float
    currency: str = "PHP"

class PricingCreate(PricingBase):
    pass

class PricingResponse(PricingBase):
    id: int

    class Config:
        from_attributes = True

# Transaction Schemas
class TransactionCreate(BaseModel):
    service_type: str
    pages: int
    amount: float
    payment: float = 0.0
    change: float = 0.0
    file_path: Optional[str] = None

class TransactionResponse(BaseModel):
    id: int
    transaction_code: str
    reference: Optional[str] = None
    service_type: str
    pages: int
    amount: float
    payment: Optional[float] = 0.0
    change: Optional[float] = 0.0
    payment_status: str
    job_status: str
    file_path: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# Machine Status Schemas
class MachineStatusResponse(BaseModel):
    id: int
    status: str
    paper_level: int
    ink_level: int
    coin_count: int
    coin_capacity: int
    cpu_temp: float
    ram_usage: float
    storage_usage: float
    printer_status: str
    scanner_status: str
    coin_status: str
    last_maintenance: datetime

    class Config:
        from_attributes = True

# Setting Schemas
class SettingBase(BaseModel):
    key: str
    value: str
    description: Optional[str] = None

class SettingResponse(SettingBase):
    id: int

    class Config:
        from_attributes = True

# Log Schemas
class LogResponse(BaseModel):
    id: int
    level: str
    module: Optional[str]
    message: str
    timestamp: datetime

    class Config:
        from_attributes = True

# Dashboard Stats Schema
class DashboardStats(BaseModel):
    total_transactions: int
    total_revenue: float
    print_jobs_count: int
    scan_jobs_count: int
    paper_level: int
    ink_level: int
    coin_count: int
    cpu_temp: float
    ram_usage: float
    storage_usage: float
