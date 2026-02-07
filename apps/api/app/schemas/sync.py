"""
Sync schemas - Pydantic models for auto-sync operations
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime


class SyncFilters(BaseModel):
    """Filters for sync rule"""
    media_type: str = "video"
    min_duration: int = 0
    max_duration: int = 0
    skip_forwarded: bool = False
    keywords: List[str] = []


class SyncCaptionSettings(BaseModel):
    """Caption settings for sync rule"""
    preserve: bool = True
    prefix: str = ""
    suffix: str = ""
    remove_links: bool = False


class SyncRuleCreateRequest(BaseModel):
    """Request to create a sync rule"""
    source_channel: str = Field(..., description="Source channel")
    target_channel: str = Field(..., description="Target channel")
    filters: Optional[SyncFilters] = None
    caption_settings: Optional[SyncCaptionSettings] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "source_channel": "@source_channel",
                "target_channel": "@target_channel",
                "filters": {
                    "media_type": "video",
                    "min_duration": 0,
                    "keywords": []
                },
                "caption_settings": {
                    "preserve": True,
                    "suffix": "\n\n@MyChannel"
                }
            }
        }


class SyncRuleResponse(BaseModel):
    """Response for a sync rule"""
    id: UUID
    source_channel: str
    source_channel_name: Optional[str]
    target_channel: str
    target_channel_name: Optional[str]
    is_active: bool
    is_paused: bool
    filters: SyncFilters
    caption_settings: SyncCaptionSettings
    total_synced: int
    last_synced_at: Optional[datetime]
    created_at: datetime


class SyncRuleListResponse(BaseModel):
    """Response for listing sync rules"""
    rules: List[SyncRuleResponse]
    total: int
