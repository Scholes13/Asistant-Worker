"""
Connection API endpoints - Telegram connection status
Reads from database (telegram_workers) for account info, Redis for runtime status
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional, List
from loguru import logger

from app.api.deps import get_current_user, get_supabase

router = APIRouter()


class TelegramAccountInfo(BaseModel):
    """Telegram account information"""
    id: int
    username: Optional[str] = None
    first_name: str
    last_name: Optional[str] = None
    phone: Optional[str] = None
    photo_url: Optional[str] = None
    worker_id: Optional[str] = None  # Reference to telegram_workers.id
    worker_name: Optional[str] = None


class WorkerStatus(BaseModel):
    """Worker service status"""
    is_running: bool
    uptime_seconds: Optional[int] = None
    current_job: Optional[str] = None
    jobs_in_queue: int = 0


class ConnectionStatusResponse(BaseModel):
    """Connection status response"""
    telegram_connected: bool
    telegram_account: Optional[TelegramAccountInfo] = None
    worker_status: WorkerStatus
    redis_connected: bool
    supabase_connected: bool
    # Additional info - total workers configured
    total_workers: int = 0
    connected_workers: int = 0


@router.get("/status", response_model=ConnectionStatusResponse)
async def get_connection_status(
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Get current connection status for all services.
    Reads telegram account from database, runtime status from Redis.
    """
    import redis.asyncio as aioredis
    from app.config import get_settings
    
    settings = get_settings()
    user_id = current_user.get("id")  # Use 'id' not 'sub'
    
    # Check Redis connection and get runtime status
    redis_connected = False
    jobs_in_queue = 0
    worker_running = False
    
    try:
        redis_client = await aioredis.from_url(settings.REDIS_URL)
        await redis_client.ping()
        redis_connected = True
        
        # Check worker status from Redis (set by running worker)
        worker_status_val = await redis_client.get("worker:status")
        worker_running = worker_status_val == b"running"
        
        # Get queue length
        jobs_in_queue = await redis_client.llen("moviestream:jobs")
        
        await redis_client.close()
    except Exception as e:
        logger.error(f"Redis connection error: {e}")
    
    # Check Supabase connection and get telegram workers from database
    supabase_connected = False
    telegram_account = None
    telegram_connected = False
    total_workers = 0
    connected_workers = 0
    
    try:
        logger.info(f"Fetching workers for user_id: {user_id}")
        
        # Simple connection test first
        test_result = supabase.table('profiles').select('id').limit(1).execute()
        supabase_connected = True
        
        # Get user's telegram workers from database
        workers_result = supabase.table('telegram_workers').select('*').eq('user_id', user_id).eq('is_active', True).order('priority').execute()
        
        workers = workers_result.data or []
        total_workers = len(workers)
        logger.info(f"Found {total_workers} workers for user {user_id}")
        
        # Count connected workers
        connected_workers = sum(1 for w in workers if w.get('is_connected'))
        
        # Get primary worker (first connected one with highest priority)
        primary_worker = None
        for worker in workers:
            if worker.get('is_connected') and worker.get('telegram_id'):
                primary_worker = worker
                break
        
        # If no connected worker, get first active one with telegram_id
        if not primary_worker and workers:
            for worker in workers:
                if worker.get('telegram_id'):
                    primary_worker = worker
                    break
        
        if primary_worker and primary_worker.get('telegram_id'):
            telegram_connected = primary_worker.get('is_connected', False)
            telegram_account = TelegramAccountInfo(
                id=primary_worker.get('telegram_id'),
                username=primary_worker.get('username'),
                first_name=primary_worker.get('first_name') or primary_worker.get('name') or 'Unknown',
                last_name=primary_worker.get('last_name'),
                phone=primary_worker.get('phone_number'),
                photo_url=None,
                worker_id=primary_worker.get('id'),
                worker_name=primary_worker.get('name')
            )
            logger.info(f"Primary worker: {primary_worker.get('name')} (connected: {telegram_connected})")
        
    except Exception as e:
        logger.error(f"Supabase connection error: {e}")
    
    return ConnectionStatusResponse(
        telegram_connected=telegram_connected,
        telegram_account=telegram_account,
        worker_status=WorkerStatus(
            is_running=worker_running,
            jobs_in_queue=jobs_in_queue
        ),
        redis_connected=redis_connected,
        supabase_connected=supabase_connected,
        total_workers=total_workers,
        connected_workers=connected_workers
    )
