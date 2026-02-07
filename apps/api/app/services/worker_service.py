"""
Worker Service - Business logic for managing Telegram workers
"""
from typing import Optional
from datetime import datetime
from loguru import logger
from supabase import Client


class WorkerService:
    """Service for managing Telegram workers"""
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
    
    async def list_workers(self, user_id: str) -> dict:
        """Get all workers for a user"""
        try:
            response = self.supabase.table('telegram_workers') \
                .select('*') \
                .eq('user_id', user_id) \
                .order('priority', desc=False) \
                .order('created_at', desc=False) \
                .execute()
            
            return {
                'workers': response.data,
                'total': len(response.data)
            }
        except Exception as e:
            logger.error(f"Error listing workers: {e}")
            raise
    
    async def get_worker(self, worker_id: str, user_id: str) -> Optional[dict]:
        """Get a specific worker"""
        try:
            response = self.supabase.table('telegram_workers') \
                .select('*') \
                .eq('id', worker_id) \
                .eq('user_id', user_id) \
                .single() \
                .execute()
            
            return response.data
        except Exception as e:
            logger.error(f"Error getting worker {worker_id}: {e}")
            return None
    
    async def create_worker(self, user_id: str, data: dict) -> dict:
        """Create a new worker"""
        try:
            worker_data = {
                'user_id': user_id,
                'name': data['name'],
                'description': data.get('description'),
                'account_type': data.get('account_type', 'userbot'),
                'session_string': data.get('session_string'),
                'phone_number': data.get('phone_number'),
                'bot_token': data.get('bot_token'),
                'can_download': data.get('can_download', True),
                'can_upload': data.get('can_upload', True),
                'priority': data.get('priority', 10),
                'is_active': True,
                'is_connected': False,
            }
            
            response = self.supabase.table('telegram_workers') \
                .insert(worker_data) \
                .execute()
            
            return response.data[0]
        except Exception as e:
            logger.error(f"Error creating worker: {e}")
            raise
    
    async def update_worker(self, worker_id: str, user_id: str, data: dict) -> Optional[dict]:
        """Update a worker"""
        try:
            # Filter out None values
            update_data = {k: v for k, v in data.items() if v is not None}
            update_data['updated_at'] = datetime.utcnow().isoformat()
            
            response = self.supabase.table('telegram_workers') \
                .update(update_data) \
                .eq('id', worker_id) \
                .eq('user_id', user_id) \
                .execute()
            
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error updating worker {worker_id}: {e}")
            raise
    
    async def delete_worker(self, worker_id: str, user_id: str) -> bool:
        """Delete a worker"""
        try:
            self.supabase.table('telegram_workers') \
                .delete() \
                .eq('id', worker_id) \
                .eq('user_id', user_id) \
                .execute()
            
            return True
        except Exception as e:
            logger.error(f"Error deleting worker {worker_id}: {e}")
            raise
    
    async def update_connection_status(
        self, 
        worker_id: str, 
        is_connected: bool,
        telegram_id: Optional[int] = None,
        username: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        error: Optional[str] = None
    ) -> bool:
        """Update worker connection status"""
        try:
            update_data = {
                'is_connected': is_connected,
                'connection_error': error,
                'updated_at': datetime.utcnow().isoformat()
            }
            
            if is_connected:
                update_data['last_connected_at'] = datetime.utcnow().isoformat()
                update_data['connection_error'] = None
                
                if telegram_id:
                    update_data['telegram_id'] = telegram_id
                if username:
                    update_data['username'] = username
                if first_name:
                    update_data['first_name'] = first_name
                if last_name:
                    update_data['last_name'] = last_name
            
            self.supabase.table('telegram_workers') \
                .update(update_data) \
                .eq('id', worker_id) \
                .execute()
            
            return True
        except Exception as e:
            logger.error(f"Error updating connection status for worker {worker_id}: {e}")
            return False
    
    async def get_available_worker(
        self, 
        user_id: str, 
        capability: str = 'both'  # 'download', 'upload', 'both'
    ) -> Optional[dict]:
        """Get the best available worker for a task"""
        try:
            query = self.supabase.table('telegram_workers') \
                .select('*') \
                .eq('user_id', user_id) \
                .eq('is_active', True) \
                .eq('is_connected', True)
            
            # Filter by capability
            if capability == 'download':
                query = query.eq('can_download', True)
            elif capability == 'upload':
                query = query.eq('can_upload', True)
            else:  # both
                query = query.eq('can_download', True).eq('can_upload', True)
            
            response = query \
                .order('priority', desc=False) \
                .order('last_used_at', desc=False, nullsfirst=True) \
                .limit(1) \
                .execute()
            
            if response.data:
                worker = response.data[0]
                # Check flood wait
                if worker.get('flood_wait_until'):
                    flood_until = datetime.fromisoformat(worker['flood_wait_until'].replace('Z', '+00:00'))
                    if flood_until > datetime.utcnow():
                        # Worker is in flood wait, try next
                        return None
                return worker
            
            return None
        except Exception as e:
            logger.error(f"Error getting available worker: {e}")
            return None
    
    async def set_flood_wait(self, worker_id: str, wait_seconds: int) -> bool:
        """Set flood wait for a worker"""
        try:
            from datetime import timedelta
            flood_until = datetime.utcnow() + timedelta(seconds=wait_seconds)
            
            self.supabase.table('telegram_workers') \
                .update({
                    'last_flood_wait_at': datetime.utcnow().isoformat(),
                    'flood_wait_until': flood_until.isoformat(),
                    'updated_at': datetime.utcnow().isoformat()
                }) \
                .eq('id', worker_id) \
                .execute()
            
            return True
        except Exception as e:
            logger.error(f"Error setting flood wait for worker {worker_id}: {e}")
            return False
    
    async def log_activity(
        self,
        worker_id: str,
        activity_type: str,
        status: str,
        job_id: Optional[str] = None,
        message: Optional[str] = None,
        file_name: Optional[str] = None,
        file_size: Optional[int] = None,
        duration_seconds: Optional[int] = None,
        error_message: Optional[str] = None,
        details: Optional[dict] = None
    ) -> bool:
        """Log worker activity"""
        try:
            log_data = {
                'worker_id': worker_id,
                'activity_type': activity_type,
                'status': status,
                'job_id': job_id,
                'message': message,
                'file_name': file_name,
                'file_size': file_size,
                'duration_seconds': duration_seconds,
                'error_message': error_message,
                'details': details or {}
            }
            
            self.supabase.table('worker_activity_logs') \
                .insert(log_data) \
                .execute()
            
            return True
        except Exception as e:
            logger.error(f"Error logging activity for worker {worker_id}: {e}")
            return False
    
    async def increment_stats(self, worker_id: str, stat_type: str) -> bool:
        """Increment worker statistics"""
        try:
            # Get current stats
            response = self.supabase.table('telegram_workers') \
                .select('total_uploads, total_downloads, total_errors') \
                .eq('id', worker_id) \
                .single() \
                .execute()
            
            if response.data:
                stats = response.data
                update_data = {'updated_at': datetime.utcnow().isoformat()}
                
                if stat_type == 'upload':
                    update_data['total_uploads'] = stats['total_uploads'] + 1
                elif stat_type == 'download':
                    update_data['total_downloads'] = stats['total_downloads'] + 1
                elif stat_type == 'error':
                    update_data['total_errors'] = stats['total_errors'] + 1
                
                update_data['last_used_at'] = datetime.utcnow().isoformat()
                
                self.supabase.table('telegram_workers') \
                    .update(update_data) \
                    .eq('id', worker_id) \
                    .execute()
            
            return True
        except Exception as e:
            logger.error(f"Error incrementing stats for worker {worker_id}: {e}")
            return False
