"""
Worker Main - Entry point for the Pyrogram worker
"""
import asyncio
import json
import signal
import os
from loguru import logger
import redis.asyncio as redis
from supabase import create_client

from src.config import settings
from src.telegram_client import TelegramClient
from src.services.mirror_service import MirrorService
from src.services.download_service import DownloadService
from src.services.sync_service import SyncService
from src.services.heartbeat_service import HeartbeatService
from src.utils.anti_ban import AntiBanManager
from src.utils.disk_manager import DiskManager
from src.utils.worker_monitor import WorkerMonitor
from src.utils.network_metrics_publisher import NetworkMetricsPublisher


class Worker:
    """Main worker class that processes jobs from Redis queue"""
    
    def __init__(self, worker_id: str = None):
        self.running = False
        self.telegram = None
        self.supabase = None
        self.redis = None
        
        # Worker ID from database (can be passed via CLI arg or ENV)
        self.worker_id = worker_id or os.environ.get('WORKER_ID')
        
        # Active worker ID (after connection, from TelegramClient)
        self.active_worker_id = None
        
        self.anti_ban = AntiBanManager()
        self.disk_manager = DiskManager()
        
        self.mirror_service = None
        self.download_service = None
        self.sync_service = None
        self.worker_monitor = None
        self.heartbeat_service = None
        self.network_metrics_publisher = None
    
    async def start(self):
        """Start the worker"""
        logger.info("Starting Moviestream Worker...")
        
        # Initialize Supabase first
        self.supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
        
        # Initialize Telegram client (reads from DB if worker_id provided)
        self.telegram = await TelegramClient.get_client(self.worker_id)
        
        # Get the active worker ID from TelegramClient
        self.active_worker_id = TelegramClient.get_worker_id()
        logger.info(f"Worker initialized with ID: {self.active_worker_id}")
        
        # Initialize Redis
        self.redis = await redis.from_url(settings.REDIS_URL)
        
        # Update telegram account info in database
        await self._update_telegram_info()
        
        # Set worker status in Redis (for runtime monitoring)
        await self.redis.set("worker:status", "running")
        if self.active_worker_id:
            await self.redis.set(f"worker:{self.active_worker_id}:status", "running")
        
        # Initialize services
        self.mirror_service = MirrorService(
            telegram=self.telegram,
            supabase=self.supabase,
            anti_ban=self.anti_ban,
            disk_manager=self.disk_manager,
            redis_client=self.redis  # Pass Redis for queue metrics
        )
        
        self.download_service = DownloadService(
            telegram=self.telegram,
            supabase=self.supabase,
            anti_ban=self.anti_ban,
            disk_manager=self.disk_manager
        )
        
        self.sync_service = SyncService(
            telegram=self.telegram,
            supabase=self.supabase,
            anti_ban=self.anti_ban,
            disk_manager=self.disk_manager
        )
        
        # Start sync monitoring (for real-time sync rules)
        await self.sync_service.start_sync_monitoring()
        
        # Initialize worker monitoring
        if self.active_worker_id:
            self.worker_monitor = WorkerMonitor(
                worker_id=self.active_worker_id,
                worker_name=f"Worker-{self.active_worker_id[:8]}"
            )
            
            # Start heartbeat service
            self.heartbeat_service = HeartbeatService(self.worker_monitor)
            asyncio.create_task(self.heartbeat_service.start())
            
            # Start network metrics publisher
            self.network_metrics_publisher = NetworkMetricsPublisher(
                redis_client=self.redis,
                worker_monitor=self.worker_monitor
            )
            asyncio.create_task(self.network_metrics_publisher.start())
            
            logger.info("Worker monitoring, heartbeat, and network metrics started")
        
        # Check for existing jobs that need to be resumed on startup
        await self._check_pending_jobs_on_startup()
        
        # Start job processing loop
        self.running = True
        await self._process_jobs()
    
    async def _check_pending_jobs_on_startup(self):
        """Check for jobs in 'running' status that need to be resumed after worker restart"""
        try:
            # Find jobs that were running (likely interrupted by restart)
            result = self.supabase.table('mirror_jobs')\
                .select('id, status, source_channel_name')\
                .in_('status', ['running'])\
                .execute()
            
            if result.data:
                logger.info(f"Found {len(result.data)} interrupted jobs on startup")
                for job in result.data:
                    job_id = job['id']
                    source = job.get('source_channel_name', 'unknown')
                    logger.info(f"🔄 Auto-resuming interrupted job: {job_id} (source: {source})")
                    # Process in background
                    asyncio.create_task(self._process_resumed_job(job_id))
            else:
                logger.info("No interrupted jobs found on startup")
                
        except Exception as e:
            logger.error(f"Error checking pending jobs on startup: {e}")
    
    async def _update_telegram_info(self):
        """Update Telegram account info in database (telegram_workers table)"""
        try:
            me = await self.telegram.get_me()
            
            # Get worker_id from TelegramClient
            worker_id = TelegramClient._worker_id
            
            if worker_id:
                # Update database with actual Telegram account info
                update_data = {
                    'telegram_id': me.id,
                    'username': me.username or '',
                    'first_name': me.first_name or '',
                    'last_name': me.last_name or '',
                    'phone_number': me.phone_number or '',
                    'is_connected': True,
                    'connection_error': None,
                }
                
                self.supabase.table('telegram_workers').update(update_data).eq('id', worker_id).execute()
                logger.info(f"Updated worker {worker_id} with Telegram info: @{me.username} ({me.first_name})")
            
            # Also store basic info in Redis for quick status checks
            account_info = {
                "id": str(me.id),
                "username": me.username or "",
                "first_name": me.first_name or "",
                "last_name": me.last_name or "",
                "phone": me.phone_number or "",
                "worker_id": worker_id or ""
            }
            await self.redis.hset("telegram:account", mapping=account_info)
            
            logger.info(f"Telegram connected as: @{me.username} ({me.first_name})")
        except Exception as e:
            logger.error(f"Failed to update telegram info: {e}")
    
    async def stop(self):
        """Stop the worker gracefully"""
        logger.info("Stopping worker...")
        self.running = False
        
        # Stop network metrics publisher
        if self.network_metrics_publisher:
            await self.network_metrics_publisher.stop()
        
        # Stop heartbeat service
        if self.heartbeat_service:
            await self.heartbeat_service.stop()
        
        # Update worker status
        if self.redis:
            await self.redis.set("worker:status", "stopped")
        
        if self.sync_service:
            await self.sync_service.stop_sync_monitoring()
        
        if self.redis:
            await self.redis.close()
        
        await TelegramClient.close()
        logger.info("Worker stopped")
    
    async def _process_resumed_job(self, job_id: str):
        """Process a resumed job - re-trigger mirror processing"""
        try:
            # Check if job exists and is in correct state
            result = self.supabase.table('mirror_jobs')\
                .select('*')\
                .eq('id', job_id)\
                .single()\
                .execute()
            
            if not result.data:
                logger.warning(f"Resumed job {job_id} not found in database")
                return
            
            job = result.data
            status = job.get('status')
            
            # Only process if job is running (resume sets it to running)
            if status != 'running':
                logger.info(f"Job {job_id} status is '{status}', not processing")
                return
            
            logger.info(f"🔄 Re-starting mirror job {job_id} after resume...")
            
            # Process the job
            await self.mirror_service.process_mirror_job(job_id)
            
        except Exception as e:
            logger.error(f"Error processing resumed job {job_id}: {e}")
            # Update job as failed
            self.supabase.table('mirror_jobs').update({
                'status': 'failed',
                'error_message': f'Failed to resume: {str(e)}'
            }).eq('id', job_id).execute()
    
    async def _process_jobs(self):
        """Main job processing loop"""
        logger.info("Listening for jobs...")
        
        # Subscribe to job notifications
        pubsub = self.redis.pubsub()
        await pubsub.subscribe(
            'worker:jobs', 
            'mirror:cancel', 
            'mirror:pause', 
            'mirror:resume',
            'worker:channel:resolve'  # Channel resolution requests
        )
        
        while self.running:
            try:
                # Check for immediate jobs via pubsub
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                
                if message:
                    await self._handle_pubsub_message(message)
                
                # Also check queues directly
                await self._check_job_queues()
                
                # Brief pause
                await asyncio.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Error in job processing loop: {e}")
                await asyncio.sleep(5)
    
    async def _handle_pubsub_message(self, message: dict):
        """Handle pubsub messages"""
        channel = message.get('channel', b'').decode()
        data = message.get('data', b'')
        
        if isinstance(data, bytes):
            data = data.decode()
        
        try:
            if channel == 'mirror:cancel':
                logger.info(f"Received cancel signal for job: {data}")
                self.mirror_service.cancel_job(data)
            elif channel == 'mirror:pause':
                logger.info(f"Received pause signal for job: {data}")
                self.mirror_service.pause_job(data)
            elif channel == 'mirror:resume':
                logger.info(f"Received resume signal for job: {data}")
                self.mirror_service.resume_job(data)
                # IMPORTANT: Re-trigger job processing if job is not currently in loop
                # This handles the case where worker was restarted while job was paused
                logger.info(f"Re-triggering job processing for resumed job: {data}")
                asyncio.create_task(self._process_resumed_job(data))
            elif channel == 'worker:jobs':
                job_data = json.loads(data)
                await self._process_job(job_data)
            elif channel == 'worker:channel:resolve':
                request_data = json.loads(data)
                await self._handle_channel_resolve(request_data)
        except Exception as e:
            logger.error(f"Error handling pubsub message: {e}")
    
    async def _handle_channel_resolve(self, request_data: dict):
        """Handle channel resolution request from API"""
        request_id = request_data.get('request_id')
        channel_input = request_data.get('channel')
        requested_worker_id = request_data.get('worker_id')
        
        # Check if this request is for a specific worker
        if requested_worker_id and requested_worker_id != self.active_worker_id:
            logger.debug(f"Ignoring channel resolve request for different worker: {requested_worker_id}")
            return
        
        logger.info(f"Resolving channel: {channel_input}")
        
        response_data = {
            'channel_id': 0,
            'title': '',
            'username': None,
            'description': None,
            'photo_url': None,
            'members_count': 0,
            'videos_count': 0,
            'photos_count': 0,
            'files_count': 0,
            'is_private': False,
            'can_access': False,
            'error': None
        }
        
        try:
            # Try to get chat info
            chat = await self.telegram.get_chat(channel_input)
            
            response_data['channel_id'] = chat.id
            response_data['title'] = chat.title or chat.first_name or ''
            response_data['username'] = f"@{chat.username}" if chat.username else None
            response_data['description'] = chat.description or chat.bio or None
            response_data['members_count'] = chat.members_count or 0
            response_data['is_private'] = bool(chat.has_protected_content) or (not chat.username)
            response_data['can_access'] = True
            
            # Try to get media counts (this is expensive, do quick estimate)
            try:
                # Get counts from chat.full_chat if available
                if hasattr(chat, 'linked_chat'):
                    response_data['photos_count'] = 0
                    response_data['videos_count'] = 0
                    response_data['files_count'] = 0
                    
                # Note: Accurate counts require iterating all messages
                # which is slow, so we skip for resolve endpoint
                logger.info(f"Resolved channel: {chat.title} (ID: {chat.id})")
            except Exception as e:
                logger.warning(f"Could not get media counts: {e}")
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Failed to resolve channel {channel_input}: {error_msg}")
            
            if 'PEER_ID_INVALID' in error_msg or 'not found' in error_msg.lower():
                response_data['error'] = f"Channel '{channel_input}' not found. Make sure the worker account has joined this channel."
            elif 'private' in error_msg.lower() or 'CHANNEL_PRIVATE' in error_msg:
                response_data['error'] = f"Channel is private. Worker needs to be invited first."
            else:
                response_data['error'] = f"Cannot access channel: {error_msg}"
        
        # Send response back via pubsub
        await self.redis.publish(f'channel:resolved:{request_id}', json.dumps(response_data))
    
    async def _check_job_queues(self):
        """Check and process jobs from queues"""
        # Check mirror queue
        mirror_job = await self.redis.rpop('worker:mirror:queue')
        if mirror_job:
            job_data = json.loads(mirror_job)
            await self._process_job(job_data)
        
        # Check download queue
        download_job = await self.redis.rpop('worker:download:queue')
        if download_job:
            job_data = json.loads(download_job)
            await self._process_job(job_data)
    
    async def _is_job_for_this_worker(self, job_id: str, job_type: str = 'mirror') -> bool:
        """Check if job is assigned to this worker or unassigned"""
        if not self.active_worker_id:
            logger.warning("Worker ID not set, cannot verify job ownership")
            return True  # Allow if no worker ID set (backwards compatibility)
        
        try:
            if job_type == 'mirror':
                result = self.supabase.table('mirror_jobs').select('download_worker_id, upload_worker_id').eq('id', job_id).single().execute()
                if result.data:
                    download_worker = result.data.get('download_worker_id')
                    upload_worker = result.data.get('upload_worker_id')
                    
                    # Job is for this worker if:
                    # 1. No worker assigned (null) - any worker can take it
                    # 2. This worker is assigned for download or upload
                    if download_worker is None and upload_worker is None:
                        logger.info(f"Job {job_id} has no assigned worker, this worker will process it")
                        return True
                    
                    if download_worker == self.active_worker_id or upload_worker == self.active_worker_id:
                        logger.info(f"Job {job_id} is assigned to this worker")
                        return True
                    
                    logger.info(f"Job {job_id} is assigned to different worker(s): download={download_worker}, upload={upload_worker}")
                    return False
            
            elif job_type == 'download':
                result = self.supabase.table('download_logs').select('worker_id').eq('id', job_id).single().execute()
                if result.data:
                    worker_id = result.data.get('worker_id')
                    if worker_id is None or worker_id == self.active_worker_id:
                        return True
                    logger.info(f"Download {job_id} is assigned to different worker: {worker_id}")
                    return False
            
            return True  # Default: allow processing
            
        except Exception as e:
            logger.error(f"Error checking job ownership: {e}")
            return True  # Allow on error to prevent job being stuck
    
    async def _process_job(self, job_data: dict):
        """Process a single job"""
        job_type = job_data.get('type')
        
        # Track task start
        if self.worker_monitor:
            self.worker_monitor.task_started()
        
        try:
            if job_type == 'mirror':
                job_id = job_data['job_id']
                
                # Check if this job is for this worker
                if not await self._is_job_for_this_worker(job_id, 'mirror'):
                    logger.info(f"Skipping mirror job {job_id} - not assigned to this worker")
                    # Re-queue the job for the correct worker
                    await self.redis.lpush('worker:mirror:queue', json.dumps(job_data))
                    if self.worker_monitor:
                        self.worker_monitor.task_completed(success=True)  # Not an error, just skipped
                    return
                
                await self.mirror_service.process_mirror_job(job_id)
                
                # Track success
                if self.worker_monitor:
                    self.worker_monitor.task_completed(success=True)
                
            elif job_type == 'download':
                download_id = job_data['download_id']
                
                # Check if this job is for this worker
                if not await self._is_job_for_this_worker(download_id, 'download'):
                    logger.info(f"Skipping download {download_id} - not assigned to this worker")
                    await self.redis.lpush('worker:download:queue', json.dumps(job_data))
                    if self.worker_monitor:
                        self.worker_monitor.task_completed(success=True)
                    return
                
                upload_immediately = job_data.get('upload_immediately', True)
                await self.download_service.process_download(download_id, upload_immediately)
                
                # Track success
                if self.worker_monitor:
                    self.worker_monitor.task_completed(success=True)
                
            else:
                logger.warning(f"Unknown job type: {job_type}")
                if self.worker_monitor:
                    self.worker_monitor.task_completed(success=False)
                
        except Exception as e:
            logger.error(f"Error processing job {job_data}: {e}")
            # Track failure
            if self.worker_monitor:
                self.worker_monitor.task_completed(success=False)


async def main():
    """Entry point"""
    worker = Worker()
    
    # Handle shutdown signals (cross-platform)
    import sys
    if sys.platform != "win32":
        loop = asyncio.get_event_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, lambda: asyncio.create_task(worker.stop()))
    
    try:
        await worker.start()
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt, shutting down...")
        await worker.stop()


if __name__ == "__main__":
    asyncio.run(main())
