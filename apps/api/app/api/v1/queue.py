"""
Queue API endpoints - Queue status and management
"""
from fastapi import APIRouter, Depends
from loguru import logger

from app.schemas.queue import QueueStatusResponse
from app.api.deps import get_current_user, get_supabase
from app.services.queue_service import QueueService

router = APIRouter()


@router.get("/status", response_model=QueueStatusResponse)
async def get_queue_status(
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Get current queue status for the user.
    """
    service = QueueService(supabase)
    result = await service.get_status(current_user['id'])
    
    return result


@router.get("/global")
async def get_global_queue_status(
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Get global queue status (admin only in future).
    """
    service = QueueService(supabase)
    result = await service.get_global_status()
    
    return result
