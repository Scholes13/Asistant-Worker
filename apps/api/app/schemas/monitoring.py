"""
Monitoring schemas - Pydantic models for worker and queue monitoring
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from enum import Enum


class WorkerStatus(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    BUSY = "busy"
    ERROR = "error"


class WorkerHealthMetrics(BaseModel):
    """Worker health metrics"""
    worker_id: str
    worker_name: Optional[str] = None
    worker_version: Optional[str] = None
    
    # System metrics
    cpu_percent: Optional[float] = None
    memory_percent: Optional[float] = None
    memory_used_mb: Optional[int] = None
    memory_total_mb: Optional[int] = None
    disk_percent: Optional[float] = None
    disk_used_gb: Optional[int] = None
    disk_total_gb: Optional[int] = None
    
    # Worker metrics
    active_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    uptime_seconds: Optional[int] = None
    
    # Network metrics
    download_speed_mbps: Optional[float] = None
    upload_speed_mbps: Optional[float] = None
    
    # Status
    status: WorkerStatus = WorkerStatus.ONLINE
    last_task_at: Optional[datetime] = None
    error_message: Optional[str] = None


class WorkerHealthUpdate(BaseModel):
    """Update worker health (heartbeat)"""
    cpu_percent: Optional[float] = None
    memory_percent: Optional[float] = None
    memory_used_mb: Optional[int] = None
    memory_total_mb: Optional[int] = None
    disk_percent: Optional[float] = None
    disk_used_gb: Optional[int] = None
    disk_total_gb: Optional[int] = None
    active_tasks: Optional[int] = None
    status: Optional[WorkerStatus] = None
    error_message: Optional[str] = None


class WorkerHealthResponse(BaseModel):
    """Worker health response"""
    id: UUID
    worker_id: str
    worker_name: Optional[str] = None
    worker_version: Optional[str] = None
    cpu_percent: Optional[float] = None
    memory_percent: Optional[float] = None
    memory_used_mb: Optional[int] = None
    memory_total_mb: Optional[int] = None
    disk_percent: Optional[float] = None
    disk_used_gb: Optional[int] = None
    disk_total_gb: Optional[int] = None
    active_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    uptime_seconds: Optional[int] = None
    download_speed_mbps: Optional[float] = None
    upload_speed_mbps: Optional[float] = None
    status: WorkerStatus = WorkerStatus.OFFLINE
    last_task_at: Optional[datetime] = None
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    last_heartbeat: Optional[datetime] = None

    class Config:
        from_attributes = True


class QueueMetricsSnapshot(BaseModel):
    """Queue metrics at a point in time with detailed network stats"""
    queue_name: str
    pending_count: int = 0
    active_count: int = 0
    failed_count: int = 0
    completed_count: int = 0
    processing_rate: Optional[float] = None  # tasks per minute
    average_task_duration: Optional[float] = None  # seconds
    
    # Network & Performance Metrics (NEW)
    download_speed_mbps: Optional[float] = None  # Current download speed in Mbps
    upload_speed_mbps: Optional[float] = None    # Current upload speed in Mbps
    avg_download_speed_mbps: Optional[float] = None  # Average download speed
    avg_upload_speed_mbps: Optional[float] = None    # Average upload speed
    total_bytes_downloaded: Optional[int] = None  # Total bytes downloaded (session)
    total_bytes_uploaded: Optional[int] = None    # Total bytes uploaded (session)
    
    # Active Task Details (NEW)
    current_file: Optional[str] = None  # Current file being processed
    current_file_size_mb: Optional[float] = None  # Size of current file
    current_progress_percent: Optional[float] = None  # Progress of current task
    estimated_time_remaining_seconds: Optional[int] = None  # ETA for current task
    
    measured_at: datetime = Field(default_factory=datetime.utcnow)


class MonitoringDashboardResponse(BaseModel):
    """Complete monitoring dashboard data"""
    workers: List[WorkerHealthResponse]
    queue_metrics: List[QueueMetricsSnapshot]
    total_pending: int
    total_active: int
    total_failed: int
    dlq_count: int
    system_status: str  # healthy, degraded, critical


class WorkerListResponse(BaseModel):
    """List of workers"""
    workers: List[WorkerHealthResponse]
    total: int
    online_count: int
    offline_count: int
