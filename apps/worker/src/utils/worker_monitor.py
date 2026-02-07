"""
Worker Monitoring - System metrics collection and heartbeat
"""
import psutil
import platform
from datetime import datetime
from loguru import logger
from typing import Optional

from src.config import settings
from src.utils.network_monitor import NetworkMonitor


class WorkerMonitor:
    """
    Collects system metrics for worker health monitoring
    """
    
    def __init__(self, worker_id: str, worker_name: Optional[str] = None):
        self.worker_id = worker_id
        self.worker_name = worker_name or f"worker-{platform.node()}"
        self.worker_version = "1.0.0"  # TODO: Get from package version
        
        self.start_time = datetime.utcnow()
        self.completed_tasks = 0
        self.failed_tasks = 0
        self.active_tasks = 0
        
        # Network monitoring
        self.network_monitor = NetworkMonitor()
    
    def get_metrics(self) -> dict:
        """
        Collect current system metrics
        """
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_used_mb = memory.used // (1024 * 1024)
            memory_total_mb = memory.total // (1024 * 1024)
            
            # Disk usage (check temp directory)
            disk = psutil.disk_usage(settings.TEMP_DIR)
            disk_percent = disk.percent
            disk_used_gb = disk.used // (1024 * 1024 * 1024)
            disk_total_gb = disk.total // (1024 * 1024 * 1024)
            
            # Uptime
            uptime_seconds = int((datetime.utcnow() - self.start_time).total_seconds())
            
            # Network speed from network monitor
            network_metrics = self.network_monitor.get_metrics()
            
            return {
                "worker_id": self.worker_id,
                "worker_name": self.worker_name,
                "worker_version": self.worker_version,
                "cpu_percent": round(cpu_percent, 2),
                "memory_percent": round(memory_percent, 2),
                "memory_used_mb": memory_used_mb,
                "memory_total_mb": memory_total_mb,
                "disk_percent": round(disk_percent, 2),
                "disk_used_gb": disk_used_gb,
                "disk_total_gb": disk_total_gb,
                "active_tasks": self.active_tasks,
                "completed_tasks": self.completed_tasks,
                "failed_tasks": self.failed_tasks,
                "uptime_seconds": uptime_seconds,
                "download_speed_mbps": network_metrics["download_speed_mbps"],
                "upload_speed_mbps": network_metrics["upload_speed_mbps"],
                "status": self._get_status(),
                "last_task_at": None  # Will be updated when task runs
            }
        
        except Exception as e:
            logger.error(f"Failed to collect metrics: {e}")
            return {
                "worker_id": self.worker_id,
                "worker_name": self.worker_name,
                "status": "error",
                "error_message": str(e)
            }
    
    def _get_status(self) -> str:
        """Determine worker status based on metrics"""
        try:
            cpu = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            
            # If high resource usage and active tasks, mark as busy
            if self.active_tasks > 0 and (cpu > 80 or memory.percent > 80):
                return "busy"
            
            # If active tasks but not overloaded
            if self.active_tasks > 0:
                return "online"
            
            # Idle but healthy
            return "online"
        
        except Exception:
            return "error"
    
    def task_started(self):
        """Record task start"""
        self.active_tasks += 1
    
    def task_completed(self, success: bool = True):
        """Record task completion"""
        self.active_tasks = max(0, self.active_tasks - 1)
        
        if success:
            self.completed_tasks += 1
        else:
            self.failed_tasks += 1
    
    def get_health_check(self) -> dict:
        """Simple health check for worker"""
        metrics = self.get_metrics()
        
        is_healthy = (
            metrics.get("cpu_percent", 100) < 95 and
            metrics.get("memory_percent", 100) < 95 and
            metrics.get("disk_percent", 100) < 95
        )
        
        return {
            "healthy": is_healthy,
            "worker_id": self.worker_id,
            "status": metrics.get("status", "unknown"),
            "uptime_seconds": metrics.get("uptime_seconds", 0),
            "active_tasks": self.active_tasks,
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks
        }
    
    def get_network_metrics(self) -> dict:
        """Get detailed network metrics for queue monitoring"""
        return self.network_monitor.get_metrics()
    
    def start_file_download(self, file_name: str, file_size_bytes: int):
        """Start tracking a file download"""
        self.network_monitor.start_file_task(file_name, file_size_bytes)
    
    def update_file_progress(self, downloaded_bytes: int):
        """Update download progress"""
        self.network_monitor.update_file_progress(downloaded_bytes)
    
    def finish_file_download(self):
        """Mark file download as complete"""
        self.network_monitor.finish_file_task()
