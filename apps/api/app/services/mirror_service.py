"""
Mirror Service - Business logic for channel mirroring
"""
import json
from uuid import UUID
from typing import Optional
from loguru import logger
from supabase import Client
import redis as sync_redis

from app.config import get_settings
from app.schemas.mirror import (
    MirrorStartResponse, 
    MirrorStatusResponse,
    MirrorJobListResponse,
    MirrorCancelResponse,
    MirrorProgress,
    MirrorStatus,
    MirrorOptions,
    MirrorJobSummary
)


class MirrorService:
    """Service for managing mirror jobs"""
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
    
    async def start_mirror_job(
        self,
        user_id: str,
        source_channel: str,
        target_channel: Optional[str] = None,
        options: Optional[MirrorOptions] = None,
        destination_type: str = 'telegram',
        local_storage_path: Optional[str] = None,
        download_worker_id: Optional[str] = None,
        upload_worker_id: Optional[str] = None,
    ) -> MirrorStartResponse:
        """
        Start a new mirror job.
        Creates job in database and dispatches to Celery worker.
        """
        # Create job in database
        job_data = {
            'user_id': user_id,
            'source_channel_id': self._parse_channel_id(source_channel),
            'source_channel_name': source_channel,
            'target_channel_id': self._parse_channel_id(target_channel) if target_channel else None,
            'target_channel_name': target_channel,
            'status': MirrorStatus.QUEUED.value,
            'job_type': 'full',
            'options': options.model_dump() if options else {},
            'destination_type': destination_type,
            'local_storage_path': local_storage_path,
            'download_worker_id': download_worker_id,
            'upload_worker_id': upload_worker_id,
        }
        
        # Apply options
        if options:
            if options.limit:
                job_data['job_type'] = 'last_n'
                job_data['last_n'] = options.limit
            if options.from_date:
                job_data['job_type'] = 'date_range'
                job_data['from_date'] = options.from_date.isoformat()
            if options.to_date:
                job_data['to_date'] = options.to_date.isoformat()
        
        result = self.supabase.table('mirror_jobs').insert(job_data).execute()
        
        if not result.data:
            raise Exception("Failed to create mirror job")
        
        job = result.data[0]
        job_id = UUID(job['id'])
        
        # Dispatch job to Redis queue for worker to process
        await self._dispatch_to_worker(str(job_id))
        
        logger.info(f"Created and dispatched mirror job {job_id}")
        
        return MirrorStartResponse(
            job_id=job_id,
            status=MirrorStatus.QUEUED,
            estimated_count=0,  # Will be updated by worker
            message="Mirror job queued successfully"
        )
    
    async def _dispatch_to_worker(self, job_id: str):
        """Send job to Redis queue for worker processing"""
        settings = get_settings()
        
        try:
            # Connect to Redis (synchronous client, wrapped in async method)
            redis_client = sync_redis.from_url(settings.REDIS_URL)
            
            # Create job message
            job_message = json.dumps({
                'type': 'mirror',
                'job_id': job_id
            })
            
            # Push to worker queue
            redis_client.lpush('worker:mirror:queue', job_message)
            
            # Also publish to pubsub for immediate notification
            redis_client.publish('worker:jobs', job_message)
            
            logger.info(f"Dispatched mirror job {job_id} to worker queue")
            
            redis_client.close()
        except Exception as e:
            logger.error(f"Failed to dispatch job to worker: {e}")
            # Job is still in database, worker can pick it up later
            raise
    
    async def get_job_status(self, job_id: UUID, user_id: str) -> Optional[MirrorStatusResponse]:
        """Get status of a mirror job"""
        result = self.supabase.table('mirror_jobs')\
            .select('*')\
            .eq('id', str(job_id))\
            .eq('user_id', user_id)\
            .single()\
            .execute()
        
        if not result.data:
            return None
        
        job = result.data
        
        return MirrorStatusResponse(
            job_id=UUID(job['id']),
            status=MirrorStatus(job['status']),
            source_channel=job['source_channel_name'] or str(job['source_channel_id']),
            target_channel=job['target_channel_name'] or str(job['target_channel_id']),
            progress=MirrorProgress(
                total=job.get('total_messages', 0),
                processed=job.get('processed_count', 0),
                success=job.get('success_count', 0),
                failed=job.get('failed_count', 0),
                skipped=job.get('skipped_count', 0)
            ),
            current_video=job.get('current_video'),
            eta_minutes=self._calculate_eta(job),
            started_at=job.get('started_at'),
            completed_at=job.get('completed_at'),
            created_at=job['created_at']
        )
    
    async def cancel_job(self, job_id: UUID, user_id: str) -> MirrorCancelResponse:
        """Cancel a running mirror job"""
        result = self.supabase.table('mirror_jobs')\
            .update({'status': MirrorStatus.CANCELLED.value})\
            .eq('id', str(job_id))\
            .eq('user_id', user_id)\
            .execute()
        
        # Send cancel signal to worker via Redis
        await self._send_worker_signal('mirror:cancel', str(job_id))
        
        return MirrorCancelResponse(
            success=True,
            message="Mirror job cancelled",
            job_id=job_id,
            status=MirrorStatus.CANCELLED
        )
    
    async def pause_job(self, job_id: UUID, user_id: str) -> MirrorCancelResponse:
        """Pause a running mirror job"""
        result = self.supabase.table('mirror_jobs')\
            .update({'status': MirrorStatus.PAUSED.value})\
            .eq('id', str(job_id))\
            .eq('user_id', user_id)\
            .execute()
        
        # Send pause signal to worker via Redis
        await self._send_worker_signal('mirror:pause', str(job_id))
        
        return MirrorCancelResponse(
            success=True,
            message="Mirror job paused",
            job_id=job_id,
            status=MirrorStatus.PAUSED
        )
    
    async def resume_job(self, job_id: UUID, user_id: str) -> MirrorCancelResponse:
        """Resume a paused mirror job"""
        result = self.supabase.table('mirror_jobs')\
            .update({'status': MirrorStatus.RUNNING.value})\
            .eq('id', str(job_id))\
            .eq('user_id', user_id)\
            .execute()
        
        # Send resume signal to worker via Redis
        await self._send_worker_signal('mirror:resume', str(job_id))
        
        return MirrorCancelResponse(
            success=True,
            message="Mirror job resumed",
            job_id=job_id,
            status=MirrorStatus.RUNNING
        )
    
    async def _send_worker_signal(self, channel: str, job_id: str):
        """Send signal to worker via Redis pubsub"""
        settings = get_settings()
        try:
            redis_client = sync_redis.from_url(settings.REDIS_URL)
            redis_client.publish(channel, job_id)
            logger.info(f"Sent signal to {channel}: {job_id}")
            redis_client.close()
        except Exception as e:
            logger.error(f"Failed to send worker signal: {e}")
    
    async def list_jobs(
        self,
        user_id: str,
        status_filter: Optional[str] = None,
        page: int = 1,
        limit: int = 20
    ) -> MirrorJobListResponse:
        """List mirror jobs for user"""
        query = self.supabase.table('mirror_jobs')\
            .select('*', count='exact')\
            .eq('user_id', user_id)\
            .order('created_at', desc=True)
        
        if status_filter and status_filter != 'all':
            query = query.eq('status', status_filter)
        
        # Pagination
        offset = (page - 1) * limit
        query = query.range(offset, offset + limit - 1)
        
        result = query.execute()
        
        jobs = [
            MirrorJobSummary(
                id=UUID(job['id']),
                source_channel_name=job.get('source_channel_name'),
                target_channel_name=job.get('target_channel_name'),
                status=MirrorStatus(job['status']),
                destination_type=job.get('destination_type', 'telegram'),
                local_storage_path=job.get('local_storage_path'),
                progress=MirrorProgress(
                    total=job.get('total_messages', 0),
                    processed=job.get('processed_count', 0),
                    success=job.get('success_count', 0),
                    failed=job.get('failed_count', 0),
                    skipped=job.get('skipped_count', 0)
                ),
                created_at=job['created_at'],
                completed_at=job.get('completed_at')
            )
            for job in result.data
        ]
        
        return MirrorJobListResponse(
            jobs=jobs,
            total=result.count or 0,
            page=page,
            limit=limit
        )
    
    def _parse_channel_id(self, channel: str) -> Optional[int]:
        """Parse channel string to ID. Returns None for usernames (to be resolved by worker)"""
        if not channel:
            return None
        # Remove @ prefix if present
        channel = channel.strip()
        if channel.startswith('-100'):
            return int(channel)
        if channel.lstrip('-').isdigit():
            return int(channel)
        # For @username or plain username, return None - worker will resolve it
        return None
    
    def _calculate_eta(self, job: dict) -> Optional[int]:
        """Calculate estimated time remaining in minutes"""
        total = job.get('total_messages', 0)
        processed = job.get('processed_count', 0)
        
        if total == 0 or processed == 0:
            return None
        
        remaining = total - processed
        # Assume ~35 seconds per video (with delays)
        return int((remaining * 35) / 60)
