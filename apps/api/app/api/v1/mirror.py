"""
Mirror API endpoints - Channel mirroring operations
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from uuid import UUID
from loguru import logger

from app.schemas.mirror import (
    MirrorStartRequest,
    MirrorStartResponse,
    MirrorStatusResponse,
    MirrorJobListResponse,
    MirrorCancelResponse
)
from app.api.deps import get_current_user, get_supabase
from app.services.mirror_service import MirrorService

router = APIRouter()


@router.post("/start", response_model=MirrorStartResponse)
async def start_mirror(
    request: MirrorStartRequest,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Start a new mirror job to copy videos from source to target channel.
    """
    logger.info(f"User {current_user['id']} starting mirror: {request.source_channel} -> {request.target_channel or request.destination_type}")
    
    # Validation
    if request.destination_type in ['telegram', 'both'] and not request.target_channel:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Target channel is required for Telegram destination"
        )
    
    if request.destination_type in ['local', 'both'] and not request.local_storage_path:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Local storage path is required for Local destination"
        )
    
    try:
        service = MirrorService(supabase)
        result = await service.start_mirror_job(
            user_id=current_user['id'],
            source_channel=request.source_channel,
            target_channel=request.target_channel,
            options=request.options,
            destination_type=request.destination_type.value if request.destination_type else 'telegram',
            local_storage_path=request.local_storage_path,
            download_worker_id=str(request.download_worker_id) if request.download_worker_id else None,
            upload_worker_id=str(request.upload_worker_id) if request.upload_worker_id else None,
        )
        
        return result
    except Exception as e:
        logger.error(f"Error starting mirror job: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/status/{job_id}", response_model=MirrorStatusResponse)
async def get_mirror_status(
    job_id: UUID,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Get status of a mirror job.
    """
    service = MirrorService(supabase)
    result = await service.get_job_status(job_id, current_user['id'])
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mirror job not found"
        )
    
    return result


@router.post("/cancel/{job_id}", response_model=MirrorCancelResponse)
async def cancel_mirror(
    job_id: UUID,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Cancel a running mirror job.
    """
    logger.info(f"User {current_user['id']} cancelling mirror job: {job_id}")
    
    service = MirrorService(supabase)
    result = await service.cancel_job(job_id, current_user['id'])
    
    return result


@router.post("/pause/{job_id}", response_model=MirrorCancelResponse)
async def pause_mirror(
    job_id: UUID,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Pause a running mirror job.
    """
    service = MirrorService(supabase)
    result = await service.pause_job(job_id, current_user['id'])
    
    return result


@router.post("/resume/{job_id}", response_model=MirrorCancelResponse)
async def resume_mirror(
    job_id: UUID,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Resume a paused mirror job.
    """
    service = MirrorService(supabase)
    result = await service.resume_job(job_id, current_user['id'])
    
    return result


@router.get("/list", response_model=MirrorJobListResponse)
@router.get("/jobs", response_model=MirrorJobListResponse)
async def list_mirror_jobs(
    status: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    List all mirror jobs for the current user.
    """
    service = MirrorService(supabase)
    result = await service.list_jobs(
        user_id=current_user['id'],
        status_filter=status,
        page=page,
        limit=limit
    )
    
    return result
