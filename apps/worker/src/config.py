"""
Worker Configuration
"""
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


# Get the directory where this config file is located
CONFIG_DIR = Path(__file__).parent.parent


class WorkerSettings(BaseSettings):
    """Worker configuration from environment"""
    
    # Supabase
    SUPABASE_URL: str
    SUPABASE_SERVICE_KEY: str
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Telegram API credentials
    API_ID: int
    API_HASH: str
    
    # Session - either session string OR phone number
    SESSION_STRING: Optional[str] = None
    PHONE_NUMBER: Optional[str] = None
    
    # Optional Bot Token (for bot commands)
    BOT_TOKEN: Optional[str] = None
    
    # Worker settings
    TEMP_DIR: str = "/tmp/moviestream"
    MAX_CONCURRENT_DOWNLOADS: int = 2
    MAX_FILE_SIZE_MB: int = 2000  # 2GB limit for Telegram
    
    # Anti-ban settings (OPTIMIZED FOR SPEED)
    MIN_DELAY_SECONDS: float = 3.0   # Reduced from 25s
    MAX_DELAY_SECONDS: float = 7.0   # Reduced from 45s
    LARGE_FILE_DELAY_SECONDS: float = 12.0  # Reduced from 60s
    LARGE_FILE_THRESHOLD_MB: int = 500
    REST_PERIOD_VIDEOS: int = 100    # Increased from 50 (rest less often)
    REST_DURATION_MINUTES: int = 5   # Reduced from 10 minutes
    
    # Night mode (pause during these hours)
    NIGHT_MODE_START: int = 2  # 02:00
    NIGHT_MODE_END: int = 5    # 05:00
    NIGHT_MODE_ENABLED: bool = True
    
    class Config:
        env_file = str(CONFIG_DIR / ".env")
        extra = "allow"


settings = WorkerSettings()
