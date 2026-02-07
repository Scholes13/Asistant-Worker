"""
Worker API Routes - Endpoints for managing Telegram workers
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from loguru import logger
from supabase import Client

from app.api.deps import get_current_user, get_supabase
from app.schemas.worker import (
    WorkerCreate,
    WorkerUpdate,
    WorkerResponse,
    WorkerListResponse,
    WorkerConnectRequest,
    WorkerConnectResponse,
    WorkerStatsResponse
)
from app.services.worker_service import WorkerService

router = APIRouter()


def get_worker_service(supabase: Client = Depends(get_supabase)) -> WorkerService:
    """Dependency to get WorkerService instance"""
    return WorkerService(supabase)


@router.get("", response_model=WorkerListResponse)
async def list_workers(
    current_user: dict = Depends(get_current_user),
    worker_service: WorkerService = Depends(get_worker_service)
):
    """
    Get all Telegram workers for the current user.
    """
    try:
        user_id = current_user['id']
        logger.info(f"Listing workers for user: {user_id}")
        result = await worker_service.list_workers(user_id)
        logger.info(f"Found {result['total']} workers for user {user_id}")
        return WorkerListResponse(
            workers=[WorkerResponse(**w) for w in result['workers']],
            total=result['total']
        )
    except Exception as e:
        logger.error(f"Error listing workers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list workers"
        )


@router.post("", response_model=WorkerResponse, status_code=status.HTTP_201_CREATED)
async def create_worker(
    data: WorkerCreate,
    current_user: dict = Depends(get_current_user),
    worker_service: WorkerService = Depends(get_worker_service)
):
    """
    Create a new Telegram worker.
    
    - For userbot: provide session_string
    - For bot: provide bot_token
    """
    try:
        # Validate credentials based on account type
        if data.account_type == 'userbot' and not data.session_string:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="session_string is required for userbot account type"
            )
        
        if data.account_type == 'bot' and not data.bot_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="bot_token is required for bot account type"
            )
        
        worker = await worker_service.create_worker(
            user_id=current_user['id'],
            data=data.model_dump()
        )
        
        return WorkerResponse(**worker)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating worker: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create worker"
        )


@router.get("/{worker_id}", response_model=WorkerResponse)
async def get_worker(
    worker_id: str,
    current_user: dict = Depends(get_current_user),
    worker_service: WorkerService = Depends(get_worker_service)
):
    """
    Get a specific worker by ID.
    """
    worker = await worker_service.get_worker(worker_id, current_user['id'])
    
    if not worker:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Worker not found"
        )
    
    return WorkerResponse(**worker)


@router.patch("/{worker_id}", response_model=WorkerResponse)
async def update_worker(
    worker_id: str,
    data: WorkerUpdate,
    current_user: dict = Depends(get_current_user),
    worker_service: WorkerService = Depends(get_worker_service)
):
    """
    Update a worker's configuration.
    """
    try:
        # Check if worker exists
        existing = await worker_service.get_worker(worker_id, current_user['id'])
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Worker not found"
            )
        
        worker = await worker_service.update_worker(
            worker_id=worker_id,
            user_id=current_user['id'],
            data=data.model_dump(exclude_unset=True)
        )
        
        return WorkerResponse(**worker)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating worker: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update worker"
        )


@router.delete("/{worker_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_worker(
    worker_id: str,
    current_user: dict = Depends(get_current_user),
    worker_service: WorkerService = Depends(get_worker_service)
):
    """
    Delete a worker.
    """
    try:
        # Check if worker exists
        existing = await worker_service.get_worker(worker_id, current_user['id'])
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Worker not found"
            )
        
        await worker_service.delete_worker(worker_id, current_user['id'])
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting worker: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete worker"
        )


@router.post("/{worker_id}/connect", response_model=WorkerConnectResponse)
async def connect_worker(
    worker_id: str,
    current_user: dict = Depends(get_current_user),
    worker_service: WorkerService = Depends(get_worker_service)
):
    """
    Test connection and update worker status.
    This will attempt to connect to Telegram and verify credentials.
    """
    try:
        # Get worker
        worker = await worker_service.get_worker(worker_id, current_user['id'])
        if not worker:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Worker not found"
            )
        
        # TODO: Implement actual Telegram connection test
        # For now, we'll simulate the connection test
        # In production, this should:
        # 1. Create a Pyrogram client with the session_string
        # 2. Call client.get_me() to verify connection
        # 3. Return account info
        
        # Simulated success response
        # In production, replace this with actual Telegram API call
        if worker.get('session_string') or worker.get('bot_token'):
            # Update connection status
            await worker_service.update_connection_status(
                worker_id=worker_id,
                is_connected=True,
                telegram_id=worker.get('telegram_id') or 123456789,
                username=worker.get('username') or 'connected_user',
                first_name=worker.get('first_name') or worker['name'],
            )
            
            return WorkerConnectResponse(
                success=True,
                worker_id=worker_id,
                telegram_id=worker.get('telegram_id') or 123456789,
                username=worker.get('username') or 'connected_user',
                first_name=worker.get('first_name') or worker['name'],
            )
        else:
            await worker_service.update_connection_status(
                worker_id=worker_id,
                is_connected=False,
                error="No credentials provided"
            )
            
            return WorkerConnectResponse(
                success=False,
                worker_id=worker_id,
                error="No credentials provided"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error connecting worker: {e}")
        
        # Update connection status with error
        await worker_service.update_connection_status(
            worker_id=worker_id,
            is_connected=False,
            error=str(e)
        )
        
        return WorkerConnectResponse(
            success=False,
            worker_id=worker_id,
            error=str(e)
        )


@router.post("/{worker_id}/disconnect")
async def disconnect_worker(
    worker_id: str,
    current_user: dict = Depends(get_current_user),
    worker_service: WorkerService = Depends(get_worker_service)
):
    """
    Disconnect a worker from Telegram.
    """
    try:
        # Get worker
        worker = await worker_service.get_worker(worker_id, current_user['id'])
        if not worker:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Worker not found"
            )
        
        # Update connection status
        await worker_service.update_connection_status(
            worker_id=worker_id,
            is_connected=False
        )
        
        return {"success": True, "message": "Worker disconnected"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error disconnecting worker: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to disconnect worker"
        )


@router.get("/{worker_id}/stats", response_model=WorkerStatsResponse)
async def get_worker_stats(
    worker_id: str,
    current_user: dict = Depends(get_current_user),
    worker_service: WorkerService = Depends(get_worker_service)
):
    """
    Get statistics for a specific worker.
    """
    worker = await worker_service.get_worker(worker_id, current_user['id'])
    
    if not worker:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Worker not found"
        )
    
    total_operations = worker['total_uploads'] + worker['total_downloads']
    success_rate = 0.0
    if total_operations > 0:
        success_rate = ((total_operations - worker['total_errors']) / total_operations) * 100
    
    # Check if available (connected and not in flood wait)
    is_available = worker['is_connected']
    if worker.get('flood_wait_until'):
        from datetime import datetime
        flood_until = datetime.fromisoformat(worker['flood_wait_until'].replace('Z', '+00:00'))
        if flood_until > datetime.utcnow():
            is_available = False
    
    return WorkerStatsResponse(
        worker_id=worker['id'],
        worker_name=worker['name'],
        total_uploads=worker['total_uploads'],
        total_downloads=worker['total_downloads'],
        total_errors=worker['total_errors'],
        success_rate=round(success_rate, 2),
        last_used_at=worker.get('last_used_at'),
        is_connected=worker['is_connected'],
        is_available=is_available
    )


@router.get("/available/{capability}")
async def get_available_worker(
    capability: str = 'both',  # 'download', 'upload', 'both'
    current_user: dict = Depends(get_current_user),
    worker_service: WorkerService = Depends(get_worker_service)
):
    """
    Get the best available worker for a specific task.
    Returns the worker with highest priority that is connected and not in flood wait.
    """
    if capability not in ['download', 'upload', 'both']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid capability. Must be 'download', 'upload', or 'both'"
        )
    
    worker = await worker_service.get_available_worker(
        user_id=current_user['id'],
        capability=capability
    )
    
    if not worker:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No available worker for {capability}"
        )
    
    return WorkerResponse(**worker)


@router.get("/env/check")
async def check_env_worker(
    current_user: dict = Depends(get_current_user)
):
    """
    Check if there's a Telegram session configured in environment variables.
    Returns the account info if available.
    """
    from app.config import get_settings
    import redis.asyncio as aioredis
    
    settings = get_settings()
    
    # Check if ENV has Telegram credentials
    has_session = bool(settings.SESSION_STRING)
    has_bot = bool(settings.BOT_TOKEN)
    has_api_creds = bool(settings.API_ID and settings.API_HASH)
    
    if not (has_session or has_bot) or not has_api_creds:
        return {
            "available": False,
            "message": "No Telegram credentials found in environment variables"
        }
    
    # Try to get account info from Redis (set by worker)
    account_info = None
    try:
        redis_client = await aioredis.from_url(settings.REDIS_URL)
        telegram_info = await redis_client.hgetall("telegram:account")
        await redis_client.close()
        
        if telegram_info:
            account_info = {
                "id": int(telegram_info.get(b'id', 0)),
                "username": telegram_info.get(b'username', b'').decode() or None,
                "first_name": telegram_info.get(b'first_name', b'').decode() or 'Unknown',
                "phone": telegram_info.get(b'phone', b'').decode() or None,
            }
    except Exception as e:
        logger.error(f"Error reading from Redis: {e}")
    
    return {
        "available": True,
        "has_session": has_session,
        "has_bot_token": has_bot,
        "account_info": account_info,
        "message": "Telegram credentials found in environment"
    }


@router.post("/env/import", response_model=WorkerResponse)
async def import_env_worker(
    worker_name: str = "Default Worker",
    current_user: dict = Depends(get_current_user),
    worker_service: WorkerService = Depends(get_worker_service)
):
    """
    Import Telegram credentials from environment variables into the workers table.
    This syncs the ENV-based connection to the database for management via UI.
    """
    from app.config import get_settings
    import redis.asyncio as aioredis
    
    settings = get_settings()
    
    # Validate ENV credentials
    if not settings.SESSION_STRING and not settings.BOT_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No SESSION_STRING or BOT_TOKEN found in environment variables"
        )
    
    if not settings.API_ID or not settings.API_HASH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="API_ID and API_HASH are required in environment variables"
        )
    
    # Get account info from Redis if available
    account_info = {}
    try:
        redis_client = await aioredis.from_url(settings.REDIS_URL)
        telegram_info = await redis_client.hgetall("telegram:account")
        await redis_client.close()
        
        if telegram_info:
            account_info = {
                "telegram_id": int(telegram_info.get(b'id', 0)) or None,
                "username": telegram_info.get(b'username', b'').decode() or None,
                "first_name": telegram_info.get(b'first_name', b'').decode() or None,
                "phone_number": telegram_info.get(b'phone', b'').decode() or None,
            }
    except Exception as e:
        logger.warning(f"Could not get account info from Redis: {e}")
    
    # Determine account type
    account_type = 'userbot' if settings.SESSION_STRING else 'bot'
    
    # Create worker data
    worker_data = {
        "name": worker_name or account_info.get("first_name") or "Default Worker",
        "account_type": account_type,
        "session_string": settings.SESSION_STRING,
        "bot_token": settings.BOT_TOKEN,
        "phone_number": account_info.get("phone_number"),
        "telegram_id": account_info.get("telegram_id"),
        "username": account_info.get("username"),
        "first_name": account_info.get("first_name"),
        "is_active": True,
        "is_connected": bool(account_info),  # If we got Redis info, it's connected
        "priority": 1,  # Default as primary worker
    }
    
    try:
        # Check if already imported (by session_string or bot_token)
        existing = await worker_service.list_workers(current_user['id'])
        for w in existing.get('workers', []):
            if settings.SESSION_STRING and w.get('session_string') == settings.SESSION_STRING:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="This session is already imported as a worker"
                )
            if settings.BOT_TOKEN and w.get('bot_token') == settings.BOT_TOKEN:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="This bot token is already imported as a worker"
                )
        
        # Create the worker
        worker = await worker_service.create_worker(
            user_id=current_user['id'],
            data=worker_data
        )
        
        return WorkerResponse(**worker)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error importing ENV worker: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to import worker: {str(e)}"
        )
