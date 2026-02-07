"""
DLQ Service - Business logic for Dead Letter Queue management
"""
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from supabase import Client
from loguru import logger

from app.schemas.dlq import (
    DLQEntryCreate,
    DLQEntryUpdate,
    DLQEntryResponse,
    DLQListResponse,
    DLQStatus
)


class DLQService:
    """Service for managing Dead Letter Queue"""
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
    
    async def add_to_dlq(self, entry: DLQEntryCreate) -> DLQEntryResponse:
        """
        Add failed task to Dead Letter Queue
        """
        try:
            data = entry.model_dump()
            
            result = self.supabase.table('dead_letter_queue')\
                .insert(data)\
                .execute()
            
            logger.warning(
                f"Task added to DLQ: {entry.task_name} "
                f"Error: {entry.error_type} - {entry.error_message}"
            )
            
            return DLQEntryResponse(**result.data[0])
        
        except Exception as e:
            logger.error(f"Failed to add to DLQ: {e}")
            raise
    
    async def get_dlq_entries(
        self,
        user_id: Optional[UUID] = None,
        status: Optional[DLQStatus] = None,
        page: int = 1,
        page_size: int = 50
    ) -> DLQListResponse:
        """
        Get DLQ entries with pagination and filters
        """
        try:
            query = self.supabase.table('dead_letter_queue')\
                .select('*', count='exact')
            
            # Apply filters
            if user_id:
                query = query.eq('user_id', str(user_id))
            
            if status:
                query = query.eq('status', status.value)
            
            # Apply pagination
            offset = (page - 1) * page_size
            query = query.order('created_at', desc=True)\
                .range(offset, offset + page_size - 1)
            
            result = query.execute()
            
            entries = [DLQEntryResponse(**entry) for entry in result.data]
            
            return DLQListResponse(
                entries=entries,
                total=result.count or 0,
                page=page,
                page_size=page_size
            )
        
        except Exception as e:
            logger.error(f"Failed to get DLQ entries: {e}")
            raise
    
    async def get_dlq_entry(self, entry_id: UUID) -> Optional[DLQEntryResponse]:
        """Get single DLQ entry by ID"""
        try:
            result = self.supabase.table('dead_letter_queue')\
                .select('*')\
                .eq('id', str(entry_id))\
                .single()\
                .execute()
            
            if result.data:
                return DLQEntryResponse(**result.data)
            
            return None
        
        except Exception as e:
            logger.error(f"Failed to get DLQ entry {entry_id}: {e}")
            return None
    
    async def update_dlq_entry(
        self,
        entry_id: UUID,
        update: DLQEntryUpdate
    ) -> Optional[DLQEntryResponse]:
        """Update DLQ entry"""
        try:
            data = update.model_dump(exclude_unset=True)
            
            result = self.supabase.table('dead_letter_queue')\
                .update(data)\
                .eq('id', str(entry_id))\
                .execute()
            
            if result.data:
                logger.info(f"DLQ entry {entry_id} updated: {data}")
                return DLQEntryResponse(**result.data[0])
            
            return None
        
        except Exception as e:
            logger.error(f"Failed to update DLQ entry {entry_id}: {e}")
            raise
    
    async def retry_dlq_entry(
        self,
        entry_id: UUID,
        force: bool = False
    ) -> dict:
        """
        Retry a failed task from DLQ
        Returns status and message
        """
        try:
            entry = await self.get_dlq_entry(entry_id)
            
            if not entry:
                return {"success": False, "message": "Entry not found"}
            
            # Check if can retry
            if entry.retry_count >= entry.max_retries and not force:
                return {
                    "success": False,
                    "message": f"Max retries ({entry.max_retries}) exceeded. Use force=true to override."
                }
            
            # Update status to retrying
            await self.update_dlq_entry(
                entry_id,
                DLQEntryUpdate(
                    status=DLQStatus.RETRYING,
                    retry_count=entry.retry_count + 1,
                    last_retry_at=datetime.utcnow()
                )
            )
            
            # TODO: Requeue the task to Celery
            # This will be implemented in the Celery integration
            
            logger.info(f"DLQ entry {entry_id} marked for retry (attempt {entry.retry_count + 1})")
            
            return {
                "success": True,
                "message": f"Task queued for retry (attempt {entry.retry_count + 1})"
            }
        
        except Exception as e:
            logger.error(f"Failed to retry DLQ entry {entry_id}: {e}")
            return {"success": False, "message": str(e)}
    
    async def resolve_dlq_entry(
        self,
        entry_id: UUID,
        resolution_note: str
    ) -> Optional[DLQEntryResponse]:
        """Mark DLQ entry as resolved"""
        try:
            return await self.update_dlq_entry(
                entry_id,
                DLQEntryUpdate(
                    status=DLQStatus.RESOLVED,
                    resolution_note=resolution_note,
                    resolved_at=datetime.utcnow()
                )
            )
        
        except Exception as e:
            logger.error(f"Failed to resolve DLQ entry {entry_id}: {e}")
            raise
    
    async def abandon_dlq_entry(
        self,
        entry_id: UUID,
        reason: str
    ) -> Optional[DLQEntryResponse]:
        """Mark DLQ entry as abandoned (give up)"""
        try:
            return await self.update_dlq_entry(
                entry_id,
                DLQEntryUpdate(
                    status=DLQStatus.ABANDONED,
                    resolution_note=f"Abandoned: {reason}"
                )
            )
        
        except Exception as e:
            logger.error(f"Failed to abandon DLQ entry {entry_id}: {e}")
            raise
    
    async def get_dlq_stats(self, user_id: Optional[UUID] = None) -> dict:
        """Get DLQ statistics"""
        try:
            query = self.supabase.table('dead_letter_queue').select('status')
            
            if user_id:
                query = query.eq('user_id', str(user_id))
            
            result = query.execute()
            
            stats = {
                "total": len(result.data),
                "failed": 0,
                "retrying": 0,
                "abandoned": 0,
                "resolved": 0
            }
            
            for entry in result.data:
                status = entry.get('status', 'failed')
                stats[status] = stats.get(status, 0) + 1
            
            return stats
        
        except Exception as e:
            logger.error(f"Failed to get DLQ stats: {e}")
            return {"total": 0, "failed": 0, "retrying": 0, "abandoned": 0, "resolved": 0}
