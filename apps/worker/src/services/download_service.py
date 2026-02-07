"""
Download Service - Handles external URL downloads (YouTube, TikTok, etc.)
"""
import asyncio
import os
import random
from datetime import datetime
from typing import Optional
from loguru import logger
from pyrogram import Client
from pyrogram.errors import FloodWait
from supabase import Client as SupabaseClient
import yt_dlp

from src.config import settings
from src.utils.anti_ban import AntiBanManager
from src.utils.disk_manager import DiskManager


class DownloadService:
    """Service for downloading from external URLs"""
    
    def __init__(
        self,
        telegram: Client,
        supabase: SupabaseClient,
        anti_ban: AntiBanManager,
        disk_manager: DiskManager
    ):
        self.telegram = telegram
        self.supabase = supabase
        self.anti_ban = anti_ban
        self.disk_manager = disk_manager
    
    async def process_download(
        self,
        download_id: str,
        upload_immediately: bool = True
    ):
        """
        Process a download job.
        Downloads from external URL and optionally uploads to Telegram.
        """
        logger.info(f"Starting download: {download_id}")
        
        # Get download details
        download = await self._get_download(download_id)
        if not download:
            logger.error(f"Download {download_id} not found")
            return
        
        url = download['url']
        quality = download.get('quality', '720')
        target_channel = download.get('target_channel_id')
        
        file_path = None
        
        try:
            # Update status
            await self._update_download(download_id, {
                'status': 'downloading'
            })
            
            # Download video
            file_path, info = await self._download_video(url, quality, download_id)
            
            # Update with video info
            await self._update_download(download_id, {
                'title': info.get('title'),
                'file_size': os.path.getsize(file_path),
                'duration': info.get('duration'),
                'status': 'downloaded'
            })
            
            # Upload to Telegram if requested
            if upload_immediately and target_channel:
                await self._update_download(download_id, {'status': 'uploading'})
                
                await self.anti_ban.wait_if_needed()
                
                message = await self._upload_to_telegram(
                    file_path=file_path,
                    target_channel=target_channel,
                    title=info.get('title', 'Video')
                )
                
                await self._update_download(download_id, {
                    'status': 'completed',
                    'target_message_id': message.id,
                    'completed_at': datetime.utcnow().isoformat()
                })
            else:
                await self._update_download(download_id, {
                    'status': 'completed',
                    'completed_at': datetime.utcnow().isoformat()
                })
            
            logger.info(f"Download {download_id} completed successfully")
            
        except Exception as e:
            logger.error(f"Download {download_id} failed: {e}")
            await self._update_download(download_id, {
                'status': 'failed',
                'error_message': str(e)
            })
            
        finally:
            # Cleanup
            if file_path:
                await self.disk_manager.cleanup_file(file_path)
    
    async def _download_video(
        self,
        url: str,
        quality: str,
        download_id: str
    ) -> tuple[str, dict]:
        """Download video using yt-dlp"""
        output_path = await self.disk_manager.get_temp_path(extension='mp4')
        
        # Configure yt-dlp
        ydl_opts = {
            'format': self._get_format_string(quality),
            'outtmpl': output_path.replace('.mp4', '.%(ext)s'),
            'merge_output_format': 'mp4',
            'quiet': True,
            'no_warnings': True,
            'progress_hooks': [
                lambda d: self._progress_hook(d, download_id)
            ],
            # Safety limits
            'max_filesize': settings.MAX_FILE_SIZE_MB * 1024 * 1024,
        }
        
        # Run in thread pool to not block
        loop = asyncio.get_event_loop()
        info = await loop.run_in_executor(
            None,
            self._run_yt_dlp,
            url,
            ydl_opts
        )
        
        # Find downloaded file
        actual_path = output_path.replace('.mp4', '.mp4')  # yt-dlp might change extension
        if not os.path.exists(actual_path):
            # Try to find the file
            base = output_path.replace('.mp4', '')
            for ext in ['.mp4', '.mkv', '.webm']:
                if os.path.exists(base + ext):
                    actual_path = base + ext
                    break
        
        return actual_path, info
    
    def _run_yt_dlp(self, url: str, opts: dict) -> dict:
        """Run yt-dlp (blocking)"""
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            return info
    
    def _progress_hook(self, d: dict, download_id: str):
        """Progress hook for yt-dlp"""
        if d['status'] == 'downloading':
            # Update progress in database (throttled)
            progress = d.get('_percent_str', '0%')
            # Could update DB here, but throttle to avoid too many writes
            pass
    
    def _get_format_string(self, quality: str) -> str:
        """Get yt-dlp format string for quality"""
        quality_map = {
            '360': 'bestvideo[height<=360]+bestaudio/best[height<=360]',
            '480': 'bestvideo[height<=480]+bestaudio/best[height<=480]',
            '720': 'bestvideo[height<=720]+bestaudio/best[height<=720]',
            '1080': 'bestvideo[height<=1080]+bestaudio/best[height<=1080]',
            'best': 'bestvideo+bestaudio/best'
        }
        return quality_map.get(quality, quality_map['720'])
    
    async def _upload_to_telegram(
        self,
        file_path: str,
        target_channel: int,
        title: str
    ) -> 'Message':
        """Upload downloaded video to Telegram"""
        try:
            message = await self.telegram.send_video(
                chat_id=target_channel,
                video=file_path,
                caption=title,
                supports_streaming=True
            )
            
            # Apply anti-ban delay
            delay = random.uniform(settings.MIN_DELAY_SECONDS, settings.MAX_DELAY_SECONDS)
            await asyncio.sleep(delay)
            
            return message
            
        except FloodWait as e:
            logger.warning(f"FloodWait: sleeping {e.value} seconds")
            await asyncio.sleep(e.value)
            return await self._upload_to_telegram(file_path, target_channel, title)
    
    async def _get_download(self, download_id: str) -> Optional[dict]:
        """Get download from database"""
        result = self.supabase.table('download_logs')\
            .select('*')\
            .eq('id', download_id)\
            .single()\
            .execute()
        return result.data
    
    async def _update_download(self, download_id: str, data: dict):
        """Update download in database"""
        self.supabase.table('download_logs')\
            .update(data)\
            .eq('id', download_id)\
            .execute()
