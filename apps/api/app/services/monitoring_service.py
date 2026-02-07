"""
Monitoring Service - Business logic for worker and queue monitoring
"""
from typing import List, Optional
from datetime import datetime, timedelta
from uuid import UUID
from supabase import Client
from loguru import logger
import redis
import json

from app.schemas.monitoring import (
    WorkerHealthMetrics,
    WorkerHealthUpdate,
    WorkerHealthResponse,
    QueueMetricsSnapshot,
    MonitoringDashboardResponse,
    WorkerListResponse,
    WorkerStatus
)
from app.config import get_settings

settings = get_settings()


class MonitoringService:
    """Service for monitoring workers and queues"""
    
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
    
    async def upsert_worker_health(
        self,
        worker_id: str,
        metrics: WorkerHealthMetrics
    ) -> WorkerHealthResponse:
        """
        Upsert worker health metrics (heartbeat)
        """
        try:
            data = metrics.model_dump()
            data['worker_id'] = worker_id
            data['last_heartbeat'] = datetime.utcnow().isoformat()
            
            # Upsert (insert or update if exists)
            result = self.supabase.table('worker_health')\
                .upsert(data, on_conflict='worker_id')\
                .execute()
            
            logger.debug(f"Worker {worker_id} heartbeat updated")
            
            return WorkerHealthResponse(**result.data[0])
        
        except Exception as e:
            logger.error(f"Failed to update worker health for {worker_id}: {e}")
            raise
    
    async def get_worker_health(self, worker_id: str) -> Optional[WorkerHealthResponse]:
        """Get health metrics for specific worker"""
        try:
            result = self.supabase.table('worker_health')\
                .select('*')\
                .eq('worker_id', worker_id)\
                .single()\
                .execute()
            
            if result.data:
                return WorkerHealthResponse(**result.data)
            
            return None
        
        except Exception as e:
            logger.error(f"Failed to get worker health for {worker_id}: {e}")
            return None
    
    async def get_all_workers(self) -> WorkerListResponse:
        """Get all workers with their health status"""
        try:
            # Get telegram workers (main source of truth)
            telegram_workers_result = self.supabase.table('telegram_workers')\
                .select('id, name, is_active, is_connected, created_at')\
                .execute()
            
            # Get worker health metrics
            health_result = self.supabase.table('worker_health')\
                .select('*')\
                .execute()
            
            # Create health lookup by worker_id
            health_map = {h['worker_id']: h for h in health_result.data}
            
            workers = []
            for tw in telegram_workers_result.data:
                # Use worker ID as UUID and string
                worker_uuid = UUID(tw['id']) if isinstance(tw['id'], str) else tw['id']
                worker_id = str(tw['id'])
                
                # Get health data if exists
                health = health_map.get(worker_id, {})
                
                # Determine status based on connection state and health
                if not tw.get('is_active', False):
                    status = WorkerStatus.OFFLINE
                elif tw.get('is_connected', False):
                    status = WorkerStatus.ONLINE
                else:
                    status = WorkerStatus.OFFLINE
                
                # Build worker response
                worker = WorkerHealthResponse(
                    id=worker_uuid,
                    worker_id=worker_id,
                    worker_name=tw.get('name', 'Unknown'),
                    status=status,
                    cpu_percent=health.get('cpu_percent'),
                    memory_percent=health.get('memory_percent'),
                    disk_percent=health.get('disk_percent'),
                    active_tasks=health.get('active_tasks', 0),
                    completed_tasks=health.get('completed_tasks', 0),
                    failed_tasks=health.get('failed_tasks', 0),
                    uptime_seconds=health.get('uptime_seconds'),
                    last_heartbeat=health.get('last_heartbeat'),
                    created_at=tw.get('created_at')
                )
                workers.append(worker)
            
            online_count = sum(1 for w in workers if w.status == WorkerStatus.ONLINE)
            offline_count = sum(1 for w in workers if w.status == WorkerStatus.OFFLINE)
            
            return WorkerListResponse(
                workers=workers,
                total=len(workers),
                online_count=online_count,
                offline_count=offline_count
            )
        
        except Exception as e:
            logger.error(f"Failed to get all workers: {e}")
            return WorkerListResponse(workers=[], total=0, online_count=0, offline_count=0)
    
    async def mark_worker_offline(self, worker_id: str) -> bool:
        """Mark worker as offline"""
        try:
            self.supabase.table('worker_health')\
                .update({'status': WorkerStatus.OFFLINE.value})\
                .eq('worker_id', worker_id)\
                .execute()
            
            logger.info(f"Worker {worker_id} marked as offline")
            return True
        
        except Exception as e:
            logger.error(f"Failed to mark worker {worker_id} offline: {e}")
            return False
    
    async def cleanup_stale_workers(self) -> int:
        """
        Mark workers as offline if no heartbeat in last 2 minutes
        Returns number of workers marked offline
        """
        try:
            threshold = datetime.utcnow() - timedelta(minutes=2)
            
            result = self.supabase.table('worker_health')\
                .update({'status': WorkerStatus.OFFLINE.value})\
                .eq('status', WorkerStatus.ONLINE.value)\
                .lt('last_heartbeat', threshold.isoformat())\
                .execute()
            
            count = len(result.data) if result.data else 0
            
            if count > 0:
                logger.warning(f"Marked {count} stale workers as offline")
            
            return count
        
        except Exception as e:
            logger.error(f"Failed to cleanup stale workers: {e}")
            return 0
    
    async def get_queue_metrics(self, queue_name: str = "mirror") -> QueueMetricsSnapshot:
        """
        Get current metrics for a specific queue from Redis with network stats
        """
        try:
            # Get queue lengths from Redis
            pending_key = f"celery:queue:{queue_name}"
            pending_count = self.redis.llen(pending_key)
            
            # Get active tasks (being processed)
            active_key = f"celery:active:{queue_name}"
            active_count = self.redis.llen(active_key)
            
            # Get network metrics from Redis (published by worker)
            network_metrics_key = f"worker:{queue_name}:network_metrics"
            network_data = self.redis.hgetall(network_metrics_key)
            
            # Parse network metrics
            download_speed_mbps = float(network_data.get(b'download_speed_mbps', 0) or 0)
            upload_speed_mbps = float(network_data.get(b'upload_speed_mbps', 0) or 0)
            avg_download_speed_mbps = float(network_data.get(b'avg_download_speed_mbps', 0) or 0)
            avg_upload_speed_mbps = float(network_data.get(b'avg_upload_speed_mbps', 0) or 0)
            total_bytes_downloaded = int(network_data.get(b'total_bytes_downloaded', 0) or 0)
            total_bytes_uploaded = int(network_data.get(b'total_bytes_uploaded', 0) or 0)
            
            # Current task info
            current_file = network_data.get(b'current_file')
            current_file = current_file.decode() if current_file else None
            current_file_size_mb = float(network_data.get(b'current_file_size_mb', 0) or 0)
            current_progress_percent = float(network_data.get(b'current_progress_percent', 0) or 0)
            eta_seconds = network_data.get(b'estimated_time_remaining_seconds')
            eta_seconds = int(eta_seconds) if eta_seconds else None
            
            snapshot = QueueMetricsSnapshot(
                queue_name=queue_name,
                pending_count=pending_count,
                active_count=active_count,
                failed_count=0,  # TODO: Get from result backend
                completed_count=0,  # TODO: Get from result backend
                download_speed_mbps=download_speed_mbps,
                upload_speed_mbps=upload_speed_mbps,
                avg_download_speed_mbps=avg_download_speed_mbps,
                avg_upload_speed_mbps=avg_upload_speed_mbps,
                total_bytes_downloaded=total_bytes_downloaded,
                total_bytes_uploaded=total_bytes_uploaded,
                current_file=current_file,
                current_file_size_mb=current_file_size_mb if current_file_size_mb > 0 else None,
                current_progress_percent=current_progress_percent if current_progress_percent > 0 else None,
                estimated_time_remaining_seconds=eta_seconds,
                measured_at=datetime.utcnow()
            )
            
            # Store snapshot in database (convert datetime to string for JSON)
            snapshot_dict = snapshot.model_dump()
            snapshot_dict['measured_at'] = snapshot_dict['measured_at'].isoformat()
            
            self.supabase.table('queue_metrics')\
                .insert(snapshot_dict)\
                .execute()
            
            return snapshot
        
        except Exception as e:
            logger.error(f"Failed to get queue metrics for {queue_name}: {e}")
            return QueueMetricsSnapshot(
                queue_name=queue_name,
                measured_at=datetime.utcnow()
            )
    
    async def get_all_queue_metrics(self) -> List[QueueMetricsSnapshot]:
        """Get metrics for all queues"""
        queues = ["mirror", "download", "celery"]  # Default queues
        
        metrics = []
        for queue in queues:
            metric = await self.get_queue_metrics(queue)
            metrics.append(metric)
        
        return metrics
    
    async def get_dashboard_data(self) -> MonitoringDashboardResponse:
        """
        Get complete monitoring dashboard data
        """
        try:
            # Get worker health
            workers_response = await self.get_all_workers()
            
            # Get queue metrics
            queue_metrics = await self.get_all_queue_metrics()
            
            # Calculate totals
            total_pending = sum(m.pending_count for m in queue_metrics)
            total_active = sum(m.active_count for m in queue_metrics)
            total_failed = sum(m.failed_count for m in queue_metrics)
            
            # Get DLQ count
            dlq_result = self.supabase.table('dead_letter_queue')\
                .select('id', count='exact')\
                .eq('status', 'failed')\
                .execute()
            
            dlq_count = dlq_result.count or 0
            
            # Determine system status
            online_workers = workers_response.online_count
            
            if online_workers == 0:
                system_status = "critical"
            elif total_failed > 10 or dlq_count > 20:
                system_status = "degraded"
            else:
                system_status = "healthy"
            
            return MonitoringDashboardResponse(
                workers=workers_response.workers,
                queue_metrics=queue_metrics,
                total_pending=total_pending,
                total_active=total_active,
                total_failed=total_failed,
                dlq_count=dlq_count,
                system_status=system_status
            )
        
        except Exception as e:
            logger.error(f"Failed to get dashboard data: {e}")
            raise
    
    async def get_queue_history(
        self,
        queue_name: str,
        hours: int = 24
    ) -> List[QueueMetricsSnapshot]:
        """
        Get historical queue metrics for charting
        """
        try:
            since = datetime.utcnow() - timedelta(hours=hours)
            
            result = self.supabase.table('queue_metrics')\
                .select('*')\
                .eq('queue_name', queue_name)\
                .gte('measured_at', since.isoformat())\
                .order('measured_at', desc=False)\
                .execute()
            
            return [QueueMetricsSnapshot(**m) for m in result.data]
        
        except Exception as e:
            logger.error(f"Failed to get queue history: {e}")
            return []
