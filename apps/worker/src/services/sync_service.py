"""
Sync Service - Handles real-time auto-sync for channel pairs
"""
import asyncio
import random
from datetime import datetime
from typing import Optional
from loguru import logger
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.handlers import MessageHandler
from pyrogram.errors import FloodWait
from supabase import Client as SupabaseClient

from src.config import settings
from src.utils.anti_ban import AntiBanManager
from src.utils.disk_manager import DiskManager


class SyncService:
    """Service for real-time channel synchronization"""
    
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
        
        self._active_rules: dict[str, dict] = {}
        self._handlers: list = []
    
    async def start_sync_monitoring(self):
        """
        Start monitoring for sync rules.
        Sets up handlers for new messages in source channels.
        """
        # Load active sync rules
        await self._load_active_rules()
        
        # Set up handler for new messages
        handler = MessageHandler(
            self._on_new_message,
            filters.video | filters.document
        )
        self.telegram.add_handler(handler)
        self._handlers.append(handler)
        
        logger.info(f"Sync monitoring started with {len(self._active_rules)} rules")
    
    async def stop_sync_monitoring(self):
        """Stop sync monitoring"""
        for handler in self._handlers:
            self.telegram.remove_handler(handler)
        self._handlers.clear()
        logger.info("Sync monitoring stopped")
    
    async def _load_active_rules(self):
        """Load all active sync rules from database"""
        result = self.supabase.table('sync_rules')\
            .select('*')\
            .eq('is_active', True)\
            .eq('is_paused', False)\
            .execute()
        
        for rule in result.data:
            self._active_rules[str(rule['source_channel_id'])] = rule
    
    async def reload_rules(self):
        """Reload rules from database"""
        self._active_rules.clear()
        await self._load_active_rules()
    
    async def _on_new_message(self, client: Client, message: Message):
        """Handler for new messages in monitored channels"""
        chat_id = str(message.chat.id)
        
        if chat_id not in self._active_rules:
            return
        
        rule = self._active_rules[chat_id]
        
        # Check if it's a video
        if not (message.video or self._is_video_document(message)):
            return
        
        # Apply filters
        if not await self._passes_filters(message, rule):
            return
        
        logger.info(f"Syncing message {message.id} from {chat_id}")
        
        # Queue the sync
        asyncio.create_task(
            self._sync_message(message, rule)
        )
    
    async def _sync_message(self, message: Message, rule: dict):
        """Sync a single message based on rule"""
        target_channel = rule['target_channel_id']
        rule_id = rule['id']
        
        await self.anti_ban.wait_if_needed()
        
        file_path = None
        
        try:
            # Download
            file_path = await self.disk_manager.get_temp_path()
            await message.download(file_path)
            
            # Prepare caption
            caption = self._prepare_caption(message, rule)
            
            # Upload
            if message.video:
                sent = await self.telegram.send_video(
                    chat_id=target_channel,
                    video=file_path,
                    caption=caption,
                    supports_streaming=True
                )
            else:
                sent = await self.telegram.send_document(
                    chat_id=target_channel,
                    document=file_path,
                    caption=caption
                )
            
            # Log sync
            self.supabase.table('sync_history').insert({
                'rule_id': rule_id,
                'source_message_id': message.id,
                'target_message_id': sent.id,
                'status': 'success'
            }).execute()
            
            # Update rule stats
            self.supabase.table('sync_rules').update({
                'total_synced': rule.get('total_synced', 0) + 1,
                'last_synced_at': datetime.utcnow().isoformat()
            }).eq('id', rule_id).execute()
            
            logger.info(f"Synced message {message.id} -> {sent.id}")
            
        except FloodWait as e:
            logger.warning(f"FloodWait during sync: {e.value}s")
            await asyncio.sleep(e.value)
            # Retry once
            await self._sync_message(message, rule)
            
        except Exception as e:
            logger.error(f"Sync failed for message {message.id}: {e}")
            self.supabase.table('sync_history').insert({
                'rule_id': rule_id,
                'source_message_id': message.id,
                'status': 'failed',
                'error_message': str(e)
            }).execute()
            
        finally:
            if file_path:
                await self.disk_manager.cleanup_file(file_path)
            
            # Apply delay
            delay = random.uniform(settings.MIN_DELAY_SECONDS, settings.MAX_DELAY_SECONDS)
            await asyncio.sleep(delay)
    
    async def _passes_filters(self, message: Message, rule: dict) -> bool:
        """Check if message passes rule filters"""
        filters_config = rule.get('filters', {})
        
        if not filters_config:
            return True
        
        # Min duration filter
        min_duration = filters_config.get('min_duration')
        if min_duration and message.video:
            if message.video.duration < min_duration:
                return False
        
        # Max duration filter
        max_duration = filters_config.get('max_duration')
        if max_duration and message.video:
            if message.video.duration > max_duration:
                return False
        
        # Min file size filter (in bytes)
        min_size = filters_config.get('min_file_size')
        if min_size:
            file_size = self._get_file_size(message)
            if file_size and file_size < min_size:
                return False
        
        # Max file size filter
        max_size = filters_config.get('max_file_size')
        if max_size:
            file_size = self._get_file_size(message)
            if file_size and file_size > max_size:
                return False
        
        # Keyword filter (in caption)
        keywords = filters_config.get('keywords', [])
        if keywords:
            caption = message.caption or ''
            if not any(kw.lower() in caption.lower() for kw in keywords):
                return False
        
        # Exclude keywords
        exclude_keywords = filters_config.get('exclude_keywords', [])
        if exclude_keywords:
            caption = message.caption or ''
            if any(kw.lower() in caption.lower() for kw in exclude_keywords):
                return False
        
        return True
    
    def _prepare_caption(self, message: Message, rule: dict) -> str:
        """Prepare caption based on rule settings"""
        caption_settings = rule.get('caption_settings', {})
        
        original_caption = message.caption or ''
        
        # Keep original
        if caption_settings.get('keep_original', True):
            caption = original_caption
        else:
            caption = ''
        
        # Add prefix
        prefix = caption_settings.get('prefix', '')
        if prefix:
            caption = f"{prefix}\n\n{caption}".strip()
        
        # Add suffix
        suffix = caption_settings.get('suffix', '')
        if suffix:
            caption = f"{caption}\n\n{suffix}".strip()
        
        return caption[:4096]  # Telegram caption limit
    
    def _is_video_document(self, message: Message) -> bool:
        """Check if document is a video"""
        if not message.document:
            return False
        mime = message.document.mime_type or ''
        return mime.startswith('video/')
    
    def _get_file_size(self, message: Message) -> Optional[int]:
        """Get file size from message"""
        if message.video:
            return message.video.file_size
        if message.document:
            return message.document.file_size
        return None
