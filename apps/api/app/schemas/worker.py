from pydantic import BaseModel, Field, computed_field
from typing import Optional, Literal
from datetime import datetime


WorkerStatusType = Literal['connected', 'disconnected', 'connecting', 'error', 'flood_wait']


class WorkerBase(BaseModel):
    """Base schema for telegram worker"""
    name: str = Field(..., min_length=1, max_length=100, description="Worker display name")
    description: Optional[str] = Field(None, max_length=500)
    account_type: Literal['userbot', 'bot'] = Field('userbot', description="Account type")
    can_download: bool = Field(True, description="Can this worker download files")
    can_upload: bool = Field(True, description="Can this worker upload files")
    priority: int = Field(10, ge=1, le=100, description="Priority for load balancing (lower = higher)")


class WorkerCreate(WorkerBase):
    """Schema for creating a new worker"""
    # For Userbot
    session_string: Optional[str] = Field(None, description="Pyrogram session string")
    phone_number: Optional[str] = Field(None, description="Phone number for userbot")
    
    # For Bot API
    bot_token: Optional[str] = Field(None, description="Bot API token")


class WorkerUpdate(BaseModel):
    """Schema for updating a worker"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    is_active: Optional[bool] = None
    can_download: Optional[bool] = None
    can_upload: Optional[bool] = None
    priority: Optional[int] = Field(None, ge=1, le=100)
    
    # Credentials update (optional)
    session_string: Optional[str] = None
    bot_token: Optional[str] = None


class WorkerResponse(WorkerBase):
    """Schema for worker response"""
    id: str
    user_id: str
    
    # Telegram info
    telegram_id: Optional[int] = None
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    
    # Status
    is_active: bool
    is_connected: bool
    connection_error: Optional[str] = None
    last_connected_at: Optional[datetime] = None
    last_used_at: Optional[datetime] = None
    
    # Statistics
    total_uploads: int = 0
    total_downloads: int = 0
    total_errors: int = 0
    
    # Flood wait info
    flood_wait_until: Optional[datetime] = None
    
    created_at: datetime
    updated_at: datetime
    
    @computed_field
    @property
    def status(self) -> WorkerStatusType:
        """Compute status based on connection state"""
        if self.flood_wait_until and self.flood_wait_until > datetime.now(self.flood_wait_until.tzinfo):
            return 'flood_wait'
        if self.connection_error:
            return 'error'
        if self.is_connected:
            return 'connected'
        return 'disconnected'

    class Config:
        from_attributes = True


class WorkerListResponse(BaseModel):
    """Schema for list of workers"""
    workers: list[WorkerResponse]
    total: int


class WorkerConnectRequest(BaseModel):
    """Schema for connecting/testing a worker"""
    worker_id: str


class WorkerConnectResponse(BaseModel):
    """Schema for connection test response"""
    success: bool
    worker_id: str
    telegram_id: Optional[int] = None
    username: Optional[str] = None
    first_name: Optional[str] = None
    error: Optional[str] = None


class WorkerStatsResponse(BaseModel):
    """Schema for worker statistics"""
    worker_id: str
    worker_name: str
    total_uploads: int
    total_downloads: int
    total_errors: int
    success_rate: float
    last_used_at: Optional[datetime]
    is_connected: bool
    is_available: bool  # Connected and not in flood wait
