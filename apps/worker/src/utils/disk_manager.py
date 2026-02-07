"""
Disk Manager - Handles temporary file storage and cleanup
"""
import os
import asyncio
import aiofiles.os
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4
from loguru import logger

from src.config import settings


class DiskManager:
    """
    Manages temporary disk storage for video downloads.
    
    Features:
    - Creates temp files with unique names
    - Auto-cleanup of old files
    - Disk space monitoring
    """
    
    def __init__(self, temp_dir: str | None = None):
        self.temp_dir = Path(temp_dir or settings.TEMP_DIR)
        self._ensure_temp_dir()
    
    def _ensure_temp_dir(self):
        """Ensure temp directory exists"""
        self.temp_dir.mkdir(parents=True, exist_ok=True)
    
    async def get_temp_path(self, extension: str = 'mp4') -> str:
        """
        Get a unique temporary file path.
        
        Args:
            extension: File extension (without dot)
        
        Returns:
            Full path to temp file
        """
        filename = f"{uuid4().hex}.{extension}"
        return str(self.temp_dir / filename)
    
    async def cleanup_file(self, file_path: str):
        """Remove a temporary file"""
        try:
            if os.path.exists(file_path):
                await aiofiles.os.remove(file_path)
                logger.debug(f"Cleaned up temp file: {file_path}")
        except Exception as e:
            logger.warning(f"Failed to cleanup {file_path}: {e}")
    
    async def cleanup_old_files(self, max_age_hours: int = 24):
        """
        Clean up files older than max_age_hours.
        Should be run periodically.
        """
        cutoff = datetime.now() - timedelta(hours=max_age_hours)
        cleaned = 0
        
        for file_path in self.temp_dir.iterdir():
            if file_path.is_file():
                try:
                    mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                    if mtime < cutoff:
                        await aiofiles.os.remove(str(file_path))
                        cleaned += 1
                except Exception as e:
                    logger.warning(f"Error cleaning up {file_path}: {e}")
        
        if cleaned > 0:
            logger.info(f"Cleaned up {cleaned} old temp files")
        
        return cleaned
    
    def get_disk_usage(self) -> dict:
        """Get disk usage statistics"""
        import shutil
        
        total, used, free = shutil.disk_usage(self.temp_dir)
        
        return {
            'total_gb': total / (1024**3),
            'used_gb': used / (1024**3),
            'free_gb': free / (1024**3),
            'percent_used': (used / total) * 100
        }
    
    def has_sufficient_space(self, required_mb: int = 500) -> bool:
        """Check if there's enough disk space"""
        usage = self.get_disk_usage()
        free_mb = usage['free_gb'] * 1024
        return free_mb >= required_mb
    
    async def wait_for_space(self, required_mb: int = 500, timeout_minutes: int = 30):
        """
        Wait for sufficient disk space.
        Runs cleanup and waits.
        """
        start_time = datetime.now()
        timeout = timedelta(minutes=timeout_minutes)
        
        while not self.has_sufficient_space(required_mb):
            if datetime.now() - start_time > timeout:
                raise Exception(f"Insufficient disk space after waiting {timeout_minutes} minutes")
            
            # Try cleanup
            await self.cleanup_old_files(max_age_hours=1)
            
            # Wait before checking again
            await asyncio.sleep(60)
        
        return True
