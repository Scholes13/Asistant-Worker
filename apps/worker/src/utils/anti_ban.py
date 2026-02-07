"""
Anti-Ban Manager - Implements rate limiting and human-like delays
"""
import asyncio
from datetime import datetime
from loguru import logger

from src.config import settings


class AntiBanManager:
    """
    Manages anti-ban measures for Telegram operations.
    
    Implements:
    - Random delays between operations (25-45 seconds)
    - Larger delays for big files (>500MB)
    - Night mode (pause during 02:00-05:00)
    - Rest periods after every 50 videos
    """
    
    def __init__(self):
        self._videos_processed = 0
        self._last_operation_time: datetime | None = None
    
    async def wait_if_needed(self):
        """
        Wait if needed based on anti-ban rules.
        Call this before each upload operation.
        """
        # Check night mode
        if settings.NIGHT_MODE_ENABLED:
            await self._wait_for_night_mode()
        
        # Check rest period
        await self._check_rest_period()
        
        # Standard delay
        await self._apply_standard_delay()
    
    async def wait_for_large_file(self, file_size_bytes: int):
        """Apply extra delay for large files"""
        file_size_mb = file_size_bytes / (1024 * 1024)
        
        if file_size_mb > settings.LARGE_FILE_THRESHOLD_MB:
            delay = settings.LARGE_FILE_DELAY_SECONDS
            logger.info(f"Large file ({file_size_mb:.1f}MB), waiting {delay}s")
            await asyncio.sleep(delay)
    
    def record_operation(self):
        """Record that an operation was performed"""
        self._videos_processed += 1
        self._last_operation_time = datetime.now()
    
    async def _wait_for_night_mode(self):
        """Wait if currently in night mode hours"""
        while True:
            current_hour = datetime.now().hour
            
            if settings.NIGHT_MODE_START <= current_hour < settings.NIGHT_MODE_END:
                # We're in night mode, wait
                minutes_remaining = (settings.NIGHT_MODE_END - current_hour) * 60
                logger.info(f"Night mode active, waiting ~{minutes_remaining} minutes")
                
                # Sleep for 30 minutes at a time, then recheck
                await asyncio.sleep(30 * 60)
            else:
                break
    
    async def _check_rest_period(self):
        """Take a rest after processing many videos"""
        if self._videos_processed > 0 and self._videos_processed % settings.REST_PERIOD_VIDEOS == 0:
            rest_seconds = settings.REST_DURATION_MINUTES * 60
            logger.info(f"Taking rest period after {self._videos_processed} videos ({settings.REST_DURATION_MINUTES} min)")
            await asyncio.sleep(rest_seconds)
    
    async def _apply_standard_delay(self):
        """Apply standard random delay"""
        import random
        delay = random.uniform(settings.MIN_DELAY_SECONDS, settings.MAX_DELAY_SECONDS)
        logger.debug(f"Waiting {delay:.1f}s before next operation")
        await asyncio.sleep(delay)
    
    def reset(self):
        """Reset counters"""
        self._videos_processed = 0
        self._last_operation_time = None
