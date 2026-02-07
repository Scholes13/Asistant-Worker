"""
DLQ (Dead Letter Queue) schemas - Pydantic models for failed task management
"""
from pydantic import BaseModel, Field
from typing import Optional, Any, Dict
from uuid import UUID
from datetime import datetime
from enum import Enum


class DLQStatus(str, Enum):
    FAILED = "failed"
    RETRYING = "retrying"
    ABANDONED = "abandoned"
    RESOLVED = "resolved"


class DLQEntryCreate(BaseModel):
    """Create DLQ entry for failed task"""
    job_id: Optional[UUID] = None
    user_id: UUID
    task_name: str
    task_args: Optional[Dict[str, Any]] = None
    task_kwargs: Optional[Dict[str, Any]] = None
    error_type: str
    error_message: str
    error_traceback: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    worker_id: Optional[str] = None
    source_data: Optional[Dict[str, Any]] = None


class DLQEntryUpdate(BaseModel):
    """Update DLQ entry"""
    status: Optional[DLQStatus] = None
    retry_count: Optional[int] = None
    last_retry_at: Optional[datetime] = None
    resolution_note: Optional[str] = None
    resolved_at: Optional[datetime] = None


class DLQEntryResponse(BaseModel):
    """DLQ entry response"""
    id: UUID
    job_id: Optional[UUID]
    user_id: UUID
    task_name: str
    task_args: Optional[Dict[str, Any]]
    task_kwargs: Optional[Dict[str, Any]]
    error_type: str
    error_message: str
    error_traceback: Optional[str]
    retry_count: int
    max_retries: int
    status: DLQStatus
    resolution_note: Optional[str]
    worker_id: Optional[str]
    source_data: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime]
    last_retry_at: Optional[datetime]

    class Config:
        from_attributes = True


class DLQListResponse(BaseModel):
    """List of DLQ entries"""
    entries: list[DLQEntryResponse]
    total: int
    page: int
    page_size: int


class DLQRetryRequest(BaseModel):
    """Request to retry DLQ entry"""
    entry_id: UUID
    force: bool = Field(False, description="Force retry even if max_retries exceeded")
