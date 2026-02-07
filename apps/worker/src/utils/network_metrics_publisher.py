"""
Network Metrics Publisher - Publishes network stats to Redis for API consumption
"""
import asyncio
import redis.asyncio as redis
from loguru import logger
from src.utils.worker_monitor import WorkerMonitor


class NetworkMetricsPublisher:
    """
    Publishes network metrics to Redis periodically
    """
    
    def __init__(self, redis_client: redis.Redis, worker_monitor: WorkerMonitor):
        self.redis = redis_client
        self.worker_monitor = worker_monitor
        self.running = False
        self.publish_interval = 2  # Publish every 2 seconds
    
    async def start(self):
        """Start publishing metrics"""
        self.running = True
        logger.info("Network metrics publisher started")
        
        while self.running:
            try:
                await self._publish_metrics()
                await asyncio.sleep(self.publish_interval)
            except Exception as e:
                logger.error(f"Error publishing network metrics: {e}")
                await asyncio.sleep(5)  # Wait longer on error
    
    async def stop(self):
        """Stop publishing metrics"""
        self.running = False
        logger.info("Network metrics publisher stopped")
    
    async def _publish_metrics(self):
        """Publish current network metrics to Redis"""
        try:
            metrics = self.worker_monitor.get_network_metrics()
            
            # Publish to mirror queue metrics
            await self.redis.hset(
                "worker:mirror:network_metrics",
                mapping={
                    "download_speed_mbps": str(metrics.get("download_speed_mbps", 0)),
                    "upload_speed_mbps": str(metrics.get("upload_speed_mbps", 0)),
                    "avg_download_speed_mbps": str(metrics.get("avg_download_speed_mbps", 0)),
                    "avg_upload_speed_mbps": str(metrics.get("avg_upload_speed_mbps", 0)),
                    "total_bytes_downloaded": str(metrics.get("total_bytes_downloaded", 0)),
                    "total_bytes_uploaded": str(metrics.get("total_bytes_uploaded", 0)),
                    "current_file": metrics.get("current_file") or "",
                    "current_file_size_mb": str(metrics.get("current_file_size_mb", 0)),
                    "current_progress_percent": str(metrics.get("current_progress_percent", 0)),
                    "estimated_time_remaining_seconds": str(metrics.get("estimated_time_remaining_seconds") or 0)
                }
            )
            
            # Set TTL to prevent stale data
            await self.redis.expire("worker:mirror:network_metrics", 10)
            
        except Exception as e:
            logger.error(f"Failed to publish network metrics: {e}")
