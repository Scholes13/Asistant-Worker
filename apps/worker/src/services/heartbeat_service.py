"""
Heartbeat Service - Send periodic health updates to API
"""
import asyncio
from loguru import logger
from supabase import create_client, Client
import httpx

from src.config import settings
from src.utils.worker_monitor import WorkerMonitor


class HeartbeatService:
    """
    Sends periodic heartbeat updates to the API server
    """
    
    def __init__(self, worker_monitor: WorkerMonitor):
        self.monitor = worker_monitor
        self.supabase: Client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_KEY
        )
        self.running = False
        self.interval = 30  # seconds between heartbeats
    
    async def start(self):
        """Start heartbeat loop"""
        self.running = True
        logger.info(f"Starting heartbeat service for worker {self.monitor.worker_id}")
        
        while self.running:
            try:
                await self.send_heartbeat()
                await asyncio.sleep(self.interval)
            
            except Exception as e:
                logger.error(f"Heartbeat failed: {e}")
                await asyncio.sleep(self.interval)
    
    async def stop(self):
        """Stop heartbeat loop"""
        self.running = False
        logger.info("Heartbeat service stopped")
    
    async def send_heartbeat(self):
        """Send heartbeat with current metrics"""
        try:
            metrics = self.monitor.get_metrics()
            
            # Upsert worker health
            self.supabase.table('worker_health')\
                .upsert(metrics, on_conflict='worker_id')\
                .execute()
            
            logger.debug(
                f"Heartbeat sent - CPU: {metrics.get('cpu_percent')}%, "
                f"Memory: {metrics.get('memory_percent')}%, "
                f"Disk: {metrics.get('disk_percent')}%"
            )
        
        except Exception as e:
            logger.error(f"Failed to send heartbeat: {e}")
            raise
    
    async def send_final_heartbeat(self):
        """Send final heartbeat marking worker as offline"""
        try:
            self.supabase.table('worker_health')\
                .update({'status': 'offline'})\
                .eq('worker_id', self.monitor.worker_id)\
                .execute()
            
            logger.info(f"Worker {self.monitor.worker_id} marked as offline")
        
        except Exception as e:
            logger.error(f"Failed to send final heartbeat: {e}")
