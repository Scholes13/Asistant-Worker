"""
Mirror schemas - Pydantic models for mirror operations
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from enum import Enum


class MediaType(str, Enum):
    VIDEO = "video"
    ALL = "all"
    VIDEO_PHOTO = "video+photo"
    DOCUMENT = "document"


class MirrorStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class DestinationType(str, Enum):
    """Destination type for mirror/download jobs"""
    TELEGRAM = "telegram"           # Upload to Telegram channel only
    LOCAL = "local"                 # Save to local storage only
    BOTH = "both"                   # Upload to Telegram AND save locally
    DOWNLOAD_ONLY = "download_only" # Just download, no processing


class MirrorOptions(BaseModel):
    """Options for mirror job"""
    media_type: MediaType = MediaType.VIDEO
    limit: Optional[int] = Field(None, description="Limit number of videos (null = all)")
    from_date: Optional[datetime] = None
    to_date: Optional[datetime] = None
    preserve_caption: bool = True
    caption_template: Optional[str] = None


class MirrorStartRequest(BaseModel):
    """Request to start a mirror job"""
    source_channel: str = Field(..., description="Source channel (@username or -100xxx)")
    target_channel: Optional[str] = Field(None, description="Target channel (@username or -100xxx). Required if destination_type includes telegram")
    options: Optional[MirrorOptions] = None
    
    # Worker selection
    download_worker_id: Optional[UUID] = Field(None, description="Worker ID for downloading. Auto-select if null")
    upload_worker_id: Optional[UUID] = Field(None, description="Worker ID for uploading. Auto-select if null")
    
    # Destination options
    destination_type: DestinationType = Field(default=DestinationType.TELEGRAM, description="Where to save the downloaded content")
    local_storage_path: Optional[str] = Field(None, description="Path for local storage (required if destination includes local)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "source_channel": "@source_channel",
                "target_channel": "@target_channel",
                "options": {
                    "media_type": "video",
                    "limit": 100,
                    "preserve_caption": True
                },
                "destination_type": "telegram",
                "download_worker_id": None,
                "upload_worker_id": None
            }
        }


class MirrorProgress(BaseModel):
    """Progress information for a mirror job"""
    total: int = 0
    processed: int = 0
    success: int = 0
    failed: int = 0
    skipped: int = 0


class MirrorStartResponse(BaseModel):
    """Response after starting a mirror job"""
    job_id: UUID
    status: MirrorStatus
    estimated_count: int = 0
    message: str = "Mirror job queued"


class MirrorStatusResponse(BaseModel):
    """Status response for a mirror job"""
    job_id: UUID
    status: MirrorStatus
    source_channel: str
    target_channel: Optional[str]
    destination_type: DestinationType
    download_worker_id: Optional[UUID] = None
    upload_worker_id: Optional[UUID] = None
    progress: MirrorProgress
    current_video: Optional[str] = None
    eta_minutes: Optional[int] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime


class MirrorJobSummary(BaseModel):
    """Summary of a mirror job for listing"""
    id: UUID
    source_channel_name: Optional[str]
    target_channel_name: Optional[str]
    status: MirrorStatus
    destination_type: DestinationType = DestinationType.TELEGRAM
    local_storage_path: Optional[str] = None
    progress: MirrorProgress
    created_at: datetime
    completed_at: Optional[datetime] = None


class MirrorJobListResponse(BaseModel):
    """Response for listing mirror jobs"""
    jobs: List[MirrorJobSummary]
    total: int
    page: int
    limit: int


class MirrorCancelResponse(BaseModel):
    """Response after cancelling/pausing/resuming a job"""
    success: bool
    message: str
    job_id: UUID
    status: MirrorStatus
