"""
Network Monitor - Track download/upload speeds in real-time
"""
import time
import psutil
from typing import Optional
from loguru import logger


class NetworkMonitor:
    """
    Monitor network activity and calculate speeds
    """
    
    def __init__(self):
        self.last_measurement_time = time.time()
        self.last_bytes_sent = 0
        self.last_bytes_recv = 0
        
        # Session totals
        self.session_bytes_downloaded = 0
        self.session_bytes_uploaded = 0
        
        # Speed history (for averaging)
        self.download_speed_history = []
        self.upload_speed_history = []
        self.history_max_size = 10  # Keep last 10 measurements
        
        # Current task tracking
        self.current_file_name: Optional[str] = None
        self.current_file_size_bytes: Optional[int] = None
        self.current_file_downloaded_bytes: int = 0
        self.current_task_start_time: Optional[float] = None
        
        # Initialize baseline
        try:
            net_io = psutil.net_io_counters()
            self.last_bytes_sent = net_io.bytes_sent
            self.last_bytes_recv = net_io.bytes_recv
        except Exception as e:
            logger.warning(f"Could not initialize network monitor: {e}")
    
    def update_speeds(self) -> tuple[float, float]:
        """
        Update and return current download and upload speeds in Mbps
        Returns: (download_mbps, upload_mbps)
        """
        try:
            current_time = time.time()
            net_io = psutil.net_io_counters()
            
            # Calculate time delta
            time_delta = current_time - self.last_measurement_time
            if time_delta < 0.1:  # Avoid division by very small numbers
                return (0.0, 0.0)
            
            # Calculate bytes transferred
            bytes_recv_delta = net_io.bytes_recv - self.last_bytes_recv
            bytes_sent_delta = net_io.bytes_sent - self.last_bytes_sent
            
            # Calculate speeds in Mbps (Megabits per second)
            download_mbps = (bytes_recv_delta * 8) / (time_delta * 1_000_000)
            upload_mbps = (bytes_sent_delta * 8) / (time_delta * 1_000_000)
            
            # Update session totals
            self.session_bytes_downloaded += bytes_recv_delta
            self.session_bytes_uploaded += bytes_sent_delta
            
            # Update history
            self.download_speed_history.append(download_mbps)
            self.upload_speed_history.append(upload_mbps)
            
            # Keep history size limited
            if len(self.download_speed_history) > self.history_max_size:
                self.download_speed_history.pop(0)
            if len(self.upload_speed_history) > self.history_max_size:
                self.upload_speed_history.pop(0)
            
            # Update last measurement
            self.last_measurement_time = current_time
            self.last_bytes_sent = net_io.bytes_sent
            self.last_bytes_recv = net_io.bytes_recv
            
            return (round(download_mbps, 2), round(upload_mbps, 2))
            
        except Exception as e:
            logger.error(f"Failed to update network speeds: {e}")
            return (0.0, 0.0)
    
    def get_average_speeds(self) -> tuple[float, float]:
        """
        Get average download and upload speeds from history
        Returns: (avg_download_mbps, avg_upload_mbps)
        """
        if not self.download_speed_history or not self.upload_speed_history:
            return (0.0, 0.0)
        
        avg_download = sum(self.download_speed_history) / len(self.download_speed_history)
        avg_upload = sum(self.upload_speed_history) / len(self.upload_speed_history)
        
        return (round(avg_download, 2), round(avg_upload, 2))
    
    def start_file_task(self, file_name: str, file_size_bytes: int):
        """Start tracking a new file download/upload task"""
        self.current_file_name = file_name
        self.current_file_size_bytes = file_size_bytes
        self.current_file_downloaded_bytes = 0
        self.current_task_start_time = time.time()
        logger.debug(f"Started tracking file: {file_name} ({file_size_bytes / (1024*1024):.2f} MB)")
    
    def update_file_progress(self, downloaded_bytes: int):
        """Update progress of current file task"""
        self.current_file_downloaded_bytes = downloaded_bytes
    
    def get_current_task_progress(self) -> Optional[dict]:
        """
        Get progress information for current task
        Returns: dict with progress info or None if no active task
        """
        if not self.current_file_name or not self.current_file_size_bytes:
            return None
        
        progress_percent = (
            (self.current_file_downloaded_bytes / self.current_file_size_bytes) * 100
            if self.current_file_size_bytes > 0 else 0
        )
        
        # Calculate ETA
        eta_seconds = None
        if self.current_task_start_time and self.current_file_downloaded_bytes > 0:
            elapsed = time.time() - self.current_task_start_time
            if elapsed > 0:
                speed_bytes_per_sec = self.current_file_downloaded_bytes / elapsed
                if speed_bytes_per_sec > 0:
                    remaining_bytes = self.current_file_size_bytes - self.current_file_downloaded_bytes
                    eta_seconds = int(remaining_bytes / speed_bytes_per_sec)
        
        return {
            "file_name": self.current_file_name,
            "file_size_mb": round(self.current_file_size_bytes / (1024 * 1024), 2),
            "downloaded_mb": round(self.current_file_downloaded_bytes / (1024 * 1024), 2),
            "progress_percent": round(progress_percent, 1),
            "eta_seconds": eta_seconds
        }
    
    def finish_file_task(self):
        """Mark current file task as finished"""
        logger.debug(f"Finished tracking file: {self.current_file_name}")
        self.current_file_name = None
        self.current_file_size_bytes = None
        self.current_file_downloaded_bytes = 0
        self.current_task_start_time = None
    
    def get_metrics(self) -> dict:
        """Get all network metrics"""
        download_mbps, upload_mbps = self.update_speeds()
        avg_download, avg_upload = self.get_average_speeds()
        current_task = self.get_current_task_progress()
        
        return {
            "download_speed_mbps": download_mbps,
            "upload_speed_mbps": upload_mbps,
            "avg_download_speed_mbps": avg_download,
            "avg_upload_speed_mbps": avg_upload,
            "total_bytes_downloaded": self.session_bytes_downloaded,
            "total_bytes_uploaded": self.session_bytes_uploaded,
            "current_file": current_task["file_name"] if current_task else None,
            "current_file_size_mb": current_task["file_size_mb"] if current_task else None,
            "current_progress_percent": current_task["progress_percent"] if current_task else None,
            "estimated_time_remaining_seconds": current_task["eta_seconds"] if current_task else None
        }
    
    def reset(self):
        """Reset all metrics"""
        self.session_bytes_downloaded = 0
        self.session_bytes_uploaded = 0
        self.download_speed_history.clear()
        self.upload_speed_history.clear()
        self.finish_file_task()
