"""
Download Service - Business logic for external URL downloads
"""
from uuid import UUID
from typing import Optional
from loguru import logger
from supabase import Client
import re

from app.schemas.download import (
    DownloadURLResponse,
    DownloadStatusResponse,
    DownloadHistoryResponse,
    DownloadHistoryItem,
    DownloadStatus
)


class DownloadService:
    """Service for managing external URL downloads"""
    
    # Platform detection patterns
    PLATFORM_PATTERNS = {
        'youtube': r'(youtube\.com|youtu\.be)',
        'tiktok': r'tiktok\.com',
        'instagram': r'instagram\.com',
        'twitter': r'(twitter\.com|x\.com)',
        'facebook': r'facebook\.com'
    }
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
    
    async def queue_download(
        self,
        user_id: str,
        url: str,
        quality: str = "720",
        target_channel: Optional[str] = None,
        upload_immediately: bool = True
    ) -> DownloadURLResponse:
        """
        Queue a download from external URL.
        """
        platform = self._detect_platform(url)
        
        # Create download record
        download_data = {
            'user_id': user_id,
            'url': url,
            'platform': platform,
            'quality': quality,
            'status': DownloadStatus.QUEUED.value,
            'target_channel_id': self._parse_channel_id(target_channel) if target_channel else None
        }
        
        result = self.supabase.table('download_logs').insert(download_data).execute()
        
        if not result.data:
            raise Exception("Failed to create download record")
        
        download = result.data[0]
        download_id = UUID(download['id'])
        
        # TODO: Dispatch to Celery worker
        # from app.tasks.download_tasks import process_download
        # process_download.delay(str(download_id), upload_immediately)
        
        logger.info(f"Queued download {download_id} from {platform}")
        
        return DownloadURLResponse(
            download_id=download_id,
            status=DownloadStatus.QUEUED,
            platform=platform,
            estimated_size_mb=None,
            message=f"Download from {platform} queued"
        )
    
    async def get_status(self, download_id: UUID, user_id: str) -> Optional[DownloadStatusResponse]:
        """Get status of a download"""
        result = self.supabase.table('download_logs')\
            .select('*')\
            .eq('id', str(download_id))\
            .eq('user_id', user_id)\
            .single()\
            .execute()
        
        if not result.data:
            return None
        
        dl = result.data
        
        return DownloadStatusResponse(
            download_id=UUID(dl['id']),
            status=DownloadStatus(dl['status']),
            url=dl['url'],
            platform=dl['platform'] or 'unknown',
            title=dl.get('title'),
            progress=dl.get('progress', 0),
            file_size_mb=int(dl['file_size'] / 1024 / 1024) if dl.get('file_size') else None,
            error_message=dl.get('error_message'),
            target_message_id=dl.get('target_message_id'),
            created_at=dl['created_at'],
            completed_at=dl.get('completed_at')
        )
    
    async def get_history(
        self,
        user_id: str,
        page: int = 1,
        limit: int = 20,
        platform: Optional[str] = None
    ) -> DownloadHistoryResponse:
        """Get download history"""
        query = self.supabase.table('download_logs')\
            .select('*', count='exact')\
            .eq('user_id', user_id)\
            .order('created_at', desc=True)
        
        if platform:
            query = query.eq('platform', platform)
        
        offset = (page - 1) * limit
        query = query.range(offset, offset + limit - 1)
        
        result = query.execute()
        
        downloads = [
            DownloadHistoryItem(
                id=UUID(dl['id']),
                url=dl['url'],
                platform=dl['platform'] or 'unknown',
                title=dl.get('title'),
                file_size=dl.get('file_size'),
                quality=dl.get('quality'),
                status=DownloadStatus(dl['status']),
                created_at=dl['created_at'],
                completed_at=dl.get('completed_at')
            )
            for dl in result.data
        ]
        
        return DownloadHistoryResponse(
            downloads=downloads,
            total=result.count or 0,
            page=page,
            limit=limit
        )
    
    def _detect_platform(self, url: str) -> str:
        """Detect platform from URL"""
        for platform, pattern in self.PLATFORM_PATTERNS.items():
            if re.search(pattern, url, re.IGNORECASE):
                return platform
        return 'other'
    
    def _parse_channel_id(self, channel: str) -> Optional[int]:
        """Parse channel string to ID"""
        if not channel:
            return None
        if channel.startswith('-100'):
            return int(channel)
        return 0
