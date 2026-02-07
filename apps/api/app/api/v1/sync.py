"""
Sync API endpoints - Auto-sync rules management
"""
from fastapi import APIRouter, Depends, HTTPException, status
from uuid import UUID
from loguru import logger

from app.schemas.sync import (
    SyncRuleCreateRequest,
    SyncRuleResponse,
    SyncRuleListResponse
)
from app.api.deps import get_current_user, get_supabase
from app.services.sync_service import SyncService

router = APIRouter()


@router.post("/add", response_model=SyncRuleResponse)
async def add_sync_rule(
    request: SyncRuleCreateRequest,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Create a new auto-sync rule.
    """
    logger.info(f"User {current_user['id']} creating sync rule: {request.source_channel} -> {request.target_channel}")
    
    service = SyncService(supabase)
    result = await service.create_rule(
        user_id=current_user['id'],
        source_channel=request.source_channel,
        target_channel=request.target_channel,
        filters=request.filters,
        caption_settings=request.caption_settings
    )
    
    return result


@router.get("/list", response_model=SyncRuleListResponse)
async def list_sync_rules(
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    List all sync rules for current user.
    """
    service = SyncService(supabase)
    result = await service.list_rules(current_user['id'])
    
    return result


@router.delete("/{rule_id}")
async def delete_sync_rule(
    rule_id: UUID,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Delete a sync rule.
    """
    service = SyncService(supabase)
    await service.delete_rule(rule_id, current_user['id'])
    
    return {"success": True, "message": "Sync rule deleted"}


@router.post("/{rule_id}/pause")
async def pause_sync_rule(
    rule_id: UUID,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Pause a sync rule.
    """
    service = SyncService(supabase)
    await service.pause_rule(rule_id, current_user['id'])
    
    return {"success": True, "message": "Sync rule paused"}


@router.post("/{rule_id}/resume")
async def resume_sync_rule(
    rule_id: UUID,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Resume a paused sync rule.
    """
    service = SyncService(supabase)
    await service.resume_rule(rule_id, current_user['id'])
    
    return {"success": True, "message": "Sync rule resumed"}
