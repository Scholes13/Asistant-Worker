"""
Configuration settings for Moviestream API
"""
from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


# Get the directory where this config file is located
CONFIG_DIR = Path(__file__).parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # App Info
    APP_NAME: str = "Moviestream API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Supabase
    SUPABASE_URL: str
    SUPABASE_SERVICE_ROLE_KEY: str
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Celery
    CELERY_BROKER_URL: Optional[str] = None
    CELERY_RESULT_BACKEND: Optional[str] = None
    
    # Telegram (for importing existing connection to workers table)
    API_ID: Optional[int] = None
    API_HASH: Optional[str] = None
    SESSION_STRING: Optional[str] = None
    BOT_TOKEN: Optional[str] = None
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Rate Limiting
    MAX_VIDEOS_PER_MINUTE: int = 3
    MAX_VIDEOS_PER_HOUR: int = 80
    MAX_VIDEOS_PER_DAY: int = 600
    
    class Config:
        env_file = str(CONFIG_DIR / ".env")
        case_sensitive = True
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Set Celery URLs to Redis URL if not specified
        if not self.CELERY_BROKER_URL:
            self.CELERY_BROKER_URL = self.REDIS_URL
        if not self.CELERY_RESULT_BACKEND:
            self.CELERY_RESULT_BACKEND = self.REDIS_URL


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
