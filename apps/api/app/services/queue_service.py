"""
Queue Service - Business logic for queue management
"""
from typing import Optional
from supabase import Client
from loguru import logger
import redis

from app.schemas.queue import QueueStatusResponse
from app.config import get_settings

settings = get_settings()


class QueueService:
    """Service for managing task queue"""
    
    def __init__(self, supabase: Client, redis_client: Optional[redis.Redis] = None):
        self.supabase = supabase
        if redis_client:
            self.redis = redis_client
        else:
            # Support SSL connection (rediss://) for Upstash
            self.redis = redis.from_url(
                settings.REDIS_URL,
                decode_responses=True,
                ssl_cert_reqs=None  # Required for Upstash
            )
    
    async def get_status(self, user_id: str) -> QueueStatusResponse:
        """Get queue status for user"""
        # Count active jobs
        active_result = self.supabase.table('mirror_jobs')\
            .select('id', count='exact')\
            .eq('user_id', user_id)\
            .eq('status', 'running')\
            .execute()
        
        # Count pending jobs
        pending_result = self.supabase.table('mirror_jobs')\
            .select('id', count='exact')\
            .eq('user_id', user_id)\
            .eq('status', 'queued')\
            .execute()
        
        active_jobs = active_result.count or 0
        pending_jobs = pending_result.count or 0
        
        # Get worker status from monitoring
        worker_status = await self._get_worker_status()
        
        # Get disk usage from first online worker
        disk_usage = await self._get_disk_usage()
        
        return QueueStatusResponse(
            queue_length=active_jobs + pending_jobs,
            active_jobs=active_jobs,
            pending_jobs=pending_jobs,
            worker_status=worker_status,
            disk_usage_percent=disk_usage
        )
    
    async def _get_worker_status(self) -> str:
        """Get overall worker status"""
        try:
            result = self.supabase.table('worker_health')\
                .select('status')\
                .eq('status', 'online')\
                .execute()
            
            online_count = len(result.data) if result.data else 0
            
            if online_count == 0:
                return "offline"
            elif online_count < 2:
                return "degraded"
            else:
                return "healthy"
        
        except Exception as e:
            logger.error(f"Failed to get worker status: {e}")
            return "unknown"
    
    async def _get_disk_usage(self) -> Optional[float]:
        """Get disk usage from first available worker"""
        try:
            result = self.supabase.table('worker_health')\
                .select('disk_percent')\
                .eq('status', 'online')\
                .order('last_heartbeat', desc=True)\
                .limit(1)\
                .execute()
            
            if result.data and result.data[0].get('disk_percent'):
                return float(result.data[0]['disk_percent'])
            
            return None
        
        except Exception as e:
            logger.error(f"Failed to get disk usage: {e}")
            return None
    
    async def get_global_status(self) -> dict:
        """Get global queue status (all users)"""
        # Count all active jobs
        active_result = self.supabase.table('mirror_jobs')\
            .select('id', count='exact')\
            .eq('status', 'running')\
            .execute()
        
        # Count all pending jobs
        pending_result = self.supabase.table('mirror_jobs')\
            .select('id', count='exact')\
            .eq('status', 'queued')\
            .execute()
        
        return {
            "active_jobs": active_result.count or 0,
            "pending_jobs": pending_result.count or 0,
            "total_queued": (active_result.count or 0) + (pending_result.count or 0),
            "worker_status": "healthy"
        }
