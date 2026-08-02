import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Printing Kiosk"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8001
    DATABASE_URL: str = "sqlite:///../database/kiosk.db"
    SECRET_KEY: str = "dev_secret_key_change_in_production_123456"
    ALGORITHM: str = "HS256"
    TOKEN_EXPIRE_MINUTES: int = 60

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
