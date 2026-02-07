"""
DLQ API Router - Endpoints for Dead Letter Queue management
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from uuid import UUID

from app.api.deps import get_current_user, get_supabase
from app.schemas.dlq import (
    DLQEntryResponse,
    DLQListResponse,
    DLQRetryRequest,
    DLQStatus
)
from app.services.dlq_service import DLQService
from supabase import Client

router = APIRouter()


@router.get("/entries", response_model=DLQListResponse)
async def get_dlq_entries(
    status: Optional[DLQStatus] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Get Dead Letter Queue entries for current user
    
    - **status**: Filter by status (failed, retrying, abandoned, resolved)
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 50, max: 100)
    """
    service = DLQService(supabase)
    user_id = UUID(current_user['id'])
    
    return await service.get_dlq_entries(
        user_id=user_id,
        status=status,
        page=page,
        page_size=page_size
    )


@router.get("/entries/{entry_id}", response_model=DLQEntryResponse)
async def get_dlq_entry(
    entry_id: UUID,
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """Get specific DLQ entry by ID"""
    service = DLQService(supabase)
    
    entry = await service.get_dlq_entry(entry_id)
    
    if not entry:
        raise HTTPException(status_code=404, detail="DLQ entry not found")
    
    # Ensure user owns this entry
    if str(entry.user_id) != current_user['id']:
        raise HTTPException(status_code=403, detail="Not authorized to access this entry")
    
    return entry


@router.post("/retry")
async def retry_dlq_entry(
    request: DLQRetryRequest,
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Retry a failed task from DLQ
    
    - **entry_id**: UUID of the DLQ entry
    - **force**: Force retry even if max_retries exceeded (default: false)
    """
    service = DLQService(supabase)
    
    # Check ownership
    entry = await service.get_dlq_entry(request.entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="DLQ entry not found")
    
    if str(entry.user_id) != current_user['id']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    result = await service.retry_dlq_entry(
        entry_id=request.entry_id,
        force=request.force
    )
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    
    return result


@router.post("/entries/{entry_id}/resolve")
async def resolve_dlq_entry(
    entry_id: UUID,
    resolution_note: str,
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Mark DLQ entry as resolved
    
    - **entry_id**: UUID of the DLQ entry
    - **resolution_note**: Note about how the issue was resolved
    """
    service = DLQService(supabase)
    
    # Check ownership
    entry = await service.get_dlq_entry(entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="DLQ entry not found")
    
    if str(entry.user_id) != current_user['id']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    updated = await service.resolve_dlq_entry(entry_id, resolution_note)
    
    if not updated:
        raise HTTPException(status_code=404, detail="Failed to resolve entry")
    
    return updated


@router.post("/entries/{entry_id}/abandon")
async def abandon_dlq_entry(
    entry_id: UUID,
    reason: str,
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Mark DLQ entry as abandoned (give up on retrying)
    
    - **entry_id**: UUID of the DLQ entry
    - **reason**: Reason for abandoning
    """
    service = DLQService(supabase)
    
    # Check ownership
    entry = await service.get_dlq_entry(entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="DLQ entry not found")
    
    if str(entry.user_id) != current_user['id']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    updated = await service.abandon_dlq_entry(entry_id, reason)
    
    if not updated:
        raise HTTPException(status_code=404, detail="Failed to abandon entry")
    
    return updated


@router.get("/stats")
async def get_dlq_stats(
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """Get DLQ statistics for current user"""
    service = DLQService(supabase)
    user_id = UUID(current_user['id'])
    
    return await service.get_dlq_stats(user_id=user_id)


# Admin endpoints (global DLQ management)
@router.get("/admin/entries", response_model=DLQListResponse)
async def get_all_dlq_entries(
    status: Optional[DLQStatus] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Get all DLQ entries (admin only)
    
    TODO: Add admin role check
    """
    service = DLQService(supabase)
    
    return await service.get_dlq_entries(
        status=status,
        page=page,
        page_size=page_size
    )


@router.get("/admin/stats")
async def get_global_dlq_stats(
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Get global DLQ statistics (admin only)
    
    TODO: Add admin role check
    """
    service = DLQService(supabase)
    
    return await service.get_dlq_stats()
