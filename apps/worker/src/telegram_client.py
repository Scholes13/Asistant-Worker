"""
Pyrogram Client Manager
Supports both ENV-based config and database-based config
"""
import asyncio
from typing import Optional
from loguru import logger
from pyrogram import Client
from pyrogram.errors import FloodWait, SessionPasswordNeeded
from supabase import create_client

from src.config import settings


class TelegramClient:
    """Manages Pyrogram client connection"""
    
    _instance: Optional[Client] = None
    _worker_id: Optional[str] = None  # Database worker ID
    _supabase = None
    
    @classmethod
    def get_worker_id(cls) -> Optional[str]:
        """Get the current worker ID"""
        return cls._worker_id
    
    @classmethod
    async def get_client(cls, worker_id: Optional[str] = None) -> Client:
        """
        Get or create Pyrogram client.
        
        Args:
            worker_id: Optional database worker ID. If provided, credentials
                      are loaded from database. Otherwise falls back to ENV.
        """
        if cls._instance is None:
            cls._instance = await cls._create_client(worker_id)
        
        if not cls._instance.is_connected:
            await cls._instance.start()
            # Update connection status in database
            await cls._update_connection_status(True)
        
        return cls._instance
    
    @classmethod
    async def _get_worker_credentials(cls, worker_id: str) -> dict:
        """Get worker credentials from database"""
        if cls._supabase is None:
            cls._supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
        
        result = cls._supabase.table('telegram_workers').select('*').eq('id', worker_id).single().execute()
        
        if not result.data:
            raise ValueError(f"Worker {worker_id} not found in database")
        
        return result.data
    
    @classmethod
    async def _get_first_active_worker(cls) -> dict:
        """Get first active worker from database (fallback when no worker_id specified)"""
        if cls._supabase is None:
            cls._supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
        
        result = cls._supabase.table('telegram_workers').select('*').eq('is_active', True).order('priority').limit(1).execute()
        
        if result.data:
            return result.data[0]
        return None
    
    @classmethod
    async def _update_connection_status(cls, connected: bool, error: str = None):
        """Update worker connection status in database"""
        if cls._worker_id and cls._supabase:
            try:
                update_data = {
                    'is_connected': connected,
                    'connection_error': error,
                }
                if connected:
                    update_data['last_connected_at'] = 'now()'
                
                cls._supabase.table('telegram_workers').update(update_data).eq('id', cls._worker_id).execute()
                logger.info(f"Updated worker {cls._worker_id} connection status: {connected}")
            except Exception as e:
                logger.error(f"Failed to update connection status: {e}")
    
    @classmethod
    async def _create_client(cls, worker_id: Optional[str] = None) -> Client:
        """Create new Pyrogram client"""
        api_id = settings.API_ID
        api_hash = settings.API_HASH
        session_string = settings.SESSION_STRING
        phone_number = settings.PHONE_NUMBER
        
        # Try to get credentials from database
        worker_data = None
        
        if worker_id:
            # Specific worker requested
            worker_data = await cls._get_worker_credentials(worker_id)
            cls._worker_id = worker_id
        else:
            # Try to find first active worker from database
            worker_data = await cls._get_first_active_worker()
            if worker_data:
                cls._worker_id = worker_data.get('id')
        
        # Use database credentials if available
        if worker_data:
            logger.info(f"Using credentials from database worker: {worker_data.get('name')} (ID: {cls._worker_id})")
            session_string = worker_data.get('session_string')
            phone_number = worker_data.get('phone_number')
            # Note: API_ID and API_HASH are still from ENV for security
        else:
            logger.info("Using credentials from environment variables")
        
        if session_string:
            # Use session string (recommended for production)
            client = Client(
                name="moviestream_worker",
                api_id=api_id,
                api_hash=api_hash,
                session_string=session_string
            )
        else:
            # Use phone number (will prompt for code)
            client = Client(
                name="moviestream_worker",
                api_id=api_id,
                api_hash=api_hash,
                phone_number=phone_number
            )
        
        return client
    
    @classmethod
    async def close(cls):
        """Close client connection"""
        if cls._instance and cls._instance.is_connected:
            await cls._update_connection_status(False)
            await cls._instance.stop()
            cls._instance = None
            cls._worker_id = None


async def generate_session_string():
    """
    Utility to generate session string.
    Run this once to get a session string for production use.
    """
    client = Client(
        name="session_generator",
        api_id=settings.API_ID,
        api_hash=settings.API_HASH
    )
    
    async with client:
        session_string = await client.export_session_string()
        print(f"\nYour session string:\n{session_string}\n")
        print("Save this in your .env file as SESSION_STRING")
        return session_string


if __name__ == "__main__":
    # Run to generate session string
    asyncio.run(generate_session_string())
