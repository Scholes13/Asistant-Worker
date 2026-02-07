"""
Download schemas - Pydantic models for download operations
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from enum import Enum


class DownloadStatus(str, Enum):
    QUEUED = "queued"
    DOWNLOADING = "downloading"
    UPLOADING = "uploading"
    COMPLETED = "completed"
    FAILED = "failed"


class DownloadQuality(str, Enum):
    Q360 = "360"
    Q480 = "480"
    Q720 = "720"
    Q1080 = "1080"
    BEST = "best"


class DownloadURLRequest(BaseModel):
    """Request to download from external URL"""
    url: HttpUrl = Field(..., description="URL to download from")
    quality: DownloadQuality = DownloadQuality.Q720
    target_channel: Optional[str] = Field(None, description="Target channel for upload")
    upload_immediately: bool = True
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://youtube.com/watch?v=xxx",
                "quality": "720",
                "target_channel": "@my_channel",
                "upload_immediately": True
            }
        }


class DownloadURLResponse(BaseModel):
    """Response after queuing a download"""
    download_id: UUID
    status: DownloadStatus
    platform: str
    estimated_size_mb: Optional[int] = None
    message: str = "Download queued"


class DownloadStatusResponse(BaseModel):
    """Status response for a download"""
    download_id: UUID
    status: DownloadStatus
    url: str
    platform: str
    title: Optional[str] = None
    progress: int = 0  # 0-100
    speed_mbps: Optional[float] = None
    eta_seconds: Optional[int] = None
    file_size_mb: Optional[int] = None
    error_message: Optional[str] = None
    target_message_id: Optional[int] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


class DownloadHistoryItem(BaseModel):
    """Single download history item"""
    id: UUID
    url: str
    platform: str
    title: Optional[str]
    file_size: Optional[int]
    quality: Optional[str]
    status: DownloadStatus
    created_at: datetime
    completed_at: Optional[datetime]


class DownloadHistoryResponse(BaseModel):
    """Response for download history"""
    downloads: List[DownloadHistoryItem]
    total: int
    page: int
    limit: int
