"""
Sync Service - Business logic for auto-sync rules
"""
from uuid import UUID
from typing import Optional
from loguru import logger
from supabase import Client

from app.schemas.sync import (
    SyncRuleResponse,
    SyncRuleListResponse,
    SyncFilters,
    SyncCaptionSettings
)


class SyncService:
    """Service for managing auto-sync rules"""
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
    
    async def create_rule(
        self,
        user_id: str,
        source_channel: str,
        target_channel: str,
        filters: Optional[SyncFilters] = None,
        caption_settings: Optional[SyncCaptionSettings] = None
    ) -> SyncRuleResponse:
        """Create a new sync rule"""
        rule_data = {
            'user_id': user_id,
            'source_channel_id': self._parse_channel_id(source_channel),
            'source_channel_name': source_channel,
            'target_channel_id': self._parse_channel_id(target_channel),
            'target_channel_name': target_channel,
            'is_active': True,
            'is_paused': False,
            'filters': (filters or SyncFilters()).model_dump(),
            'caption_settings': (caption_settings or SyncCaptionSettings()).model_dump()
        }
        
        result = self.supabase.table('sync_rules').insert(rule_data).execute()
        
        if not result.data:
            raise Exception("Failed to create sync rule")
        
        rule = result.data[0]
        
        logger.info(f"Created sync rule {rule['id']}: {source_channel} -> {target_channel}")
        
        return self._to_response(rule)
    
    async def list_rules(self, user_id: str) -> SyncRuleListResponse:
        """List all sync rules for user"""
        result = self.supabase.table('sync_rules')\
            .select('*', count='exact')\
            .eq('user_id', user_id)\
            .order('created_at', desc=True)\
            .execute()
        
        rules = [self._to_response(rule) for rule in result.data]
        
        return SyncRuleListResponse(
            rules=rules,
            total=result.count or 0
        )
    
    async def delete_rule(self, rule_id: UUID, user_id: str):
        """Delete a sync rule"""
        self.supabase.table('sync_rules')\
            .delete()\
            .eq('id', str(rule_id))\
            .eq('user_id', user_id)\
            .execute()
        
        logger.info(f"Deleted sync rule {rule_id}")
    
    async def pause_rule(self, rule_id: UUID, user_id: str):
        """Pause a sync rule"""
        self.supabase.table('sync_rules')\
            .update({'is_paused': True})\
            .eq('id', str(rule_id))\
            .eq('user_id', user_id)\
            .execute()
    
    async def resume_rule(self, rule_id: UUID, user_id: str):
        """Resume a paused sync rule"""
        self.supabase.table('sync_rules')\
            .update({'is_paused': False})\
            .eq('id', str(rule_id))\
            .eq('user_id', user_id)\
            .execute()
    
    def _parse_channel_id(self, channel: str) -> int:
        """Parse channel string to ID"""
        if channel.startswith('-100'):
            return int(channel)
        return 0
    
    def _to_response(self, rule: dict) -> SyncRuleResponse:
        """Convert database record to response model"""
        filters_data = rule.get('filters', {})
        caption_data = rule.get('caption_settings', {})
        
        return SyncRuleResponse(
            id=UUID(rule['id']),
            source_channel=rule['source_channel_name'] or str(rule['source_channel_id']),
            source_channel_name=rule.get('source_channel_name'),
            target_channel=rule['target_channel_name'] or str(rule['target_channel_id']),
            target_channel_name=rule.get('target_channel_name'),
            is_active=rule['is_active'],
            is_paused=rule['is_paused'],
            filters=SyncFilters(**filters_data) if filters_data else SyncFilters(),
            caption_settings=SyncCaptionSettings(**caption_data) if caption_data else SyncCaptionSettings(),
            total_synced=rule.get('total_synced', 0),
            last_synced_at=rule.get('last_synced_at'),
            created_at=rule['created_at']
        )
