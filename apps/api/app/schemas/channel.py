"""
Channel schemas - Pydantic models for channel operations
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ChannelStats(BaseModel):
    """Statistics for a channel"""
    total_videos: int = 0
    total_documents: int = 0
    total_photos: int = 0
    oldest_message: Optional[datetime] = None
    newest_message: Optional[datetime] = None


class ChannelResolveRequest(BaseModel):
    """Request to resolve channel from username/link/ID"""
    channel_input: str  # @username, t.me/xxx, or ID
    worker_id: Optional[str] = None  # Specific worker to use for resolving


class ChannelResolveResponse(BaseModel):
    """Response for channel resolution"""
    channel_id: int
    title: str
    username: Optional[str] = None
    description: Optional[str] = None
    photo_url: Optional[str] = None
    members_count: int = 0
    videos_count: int = 0
    photos_count: int = 0
    files_count: int = 0
    is_private: bool = False
    can_access: bool = True
    error: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "channel_id": -1001234567890,
                "title": "Media INDO",
                "username": "@MediaINDO",
                "description": "Hutan dan pegunungan adalah alam yang sangat indah",
                "members_count": 415,
                "videos_count": 14902,
                "photos_count": 4341,
                "files_count": 778,
                "is_private": False,
                "can_access": True
            }
        }


class ChannelPreviewResponse(BaseModel):
    """Response for channel preview"""
    channel_id: int
    title: str
    username: Optional[str] = None
    stats: ChannelStats
    
    class Config:
        json_schema_extra = {
            "example": {
                "channel_id": -1001234567890,
                "title": "My Channel",
                "username": "@my_channel",
                "stats": {
                    "total_videos": 500,
                    "total_documents": 50,
                    "total_photos": 100,
                    "oldest_message": "2024-01-01T00:00:00Z",
                    "newest_message": "2026-02-01T00:00:00Z"
                }
            }
        }


class ChannelValidateResponse(BaseModel):
    """Response for channel validation"""
    valid: bool
    can_read: bool
    can_write: bool
    error: Optional[str] = None
