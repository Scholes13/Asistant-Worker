"""
Queue schemas - Pydantic models for queue operations
"""
from pydantic import BaseModel
from typing import Optional


class QueueStatusResponse(BaseModel):
    """Response for queue status"""
    queue_length: int = 0
    active_jobs: int = 0
    pending_jobs: int = 0
    worker_status: str = "unknown"
    disk_usage_percent: Optional[int] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "queue_length": 5,
                "active_jobs": 2,
                "pending_jobs": 3,
                "worker_status": "healthy",
                "disk_usage_percent": 45
            }
        }
