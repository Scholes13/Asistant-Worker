"""
Download API endpoints - External URL downloads
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from uuid import UUID
from loguru import logger

from app.schemas.download import (
    DownloadURLRequest,
    DownloadURLResponse,
    DownloadStatusResponse,
    DownloadHistoryResponse
)
from app.api.deps import get_current_user, get_supabase
from app.services.download_service import DownloadService

router = APIRouter()


@router.post("/url", response_model=DownloadURLResponse)
async def download_from_url(
    request: DownloadURLRequest,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Download video from external URL (YouTube, TikTok, Instagram, etc.)
    """
    logger.info(f"User {current_user['id']} downloading from URL: {request.url}")
    
    service = DownloadService(supabase)
    result = await service.queue_download(
        user_id=current_user['id'],
        url=str(request.url),
        quality=request.quality,
        target_channel=request.target_channel,
        upload_immediately=request.upload_immediately
    )
    
    return result


@router.get("/status/{download_id}", response_model=DownloadStatusResponse)
async def get_download_status(
    download_id: UUID,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Get status of a download.
    """
    service = DownloadService(supabase)
    result = await service.get_status(download_id, current_user['id'])
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Download not found"
        )
    
    return result


@router.get("/history", response_model=DownloadHistoryResponse)
async def get_download_history(
    page: int = 1,
    limit: int = 20,
    platform: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Get download history for current user.
    """
    service = DownloadService(supabase)
    result = await service.get_history(
        user_id=current_user['id'],
        page=page,
        limit=limit,
        platform=platform
    )
    
    return result
