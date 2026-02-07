"""
Mirror Service - Handles channel mirroring operations
"""
import asyncio
import os
import random
import shutil
from datetime import datetime
from typing import Optional, AsyncGenerator
from uuid import UUID
from loguru import logger
from pyrogram import Client
from pyrogram.types import Message
from pyrogram.errors import FloodWait, ChannelPrivate, ChatAdminRequired, PeerIdInvalid, FileReferenceExpired
from supabase import Client as SupabaseClient
import redis.asyncio as redis

from src.config import settings
from src.utils.anti_ban import AntiBanManager
from src.utils.disk_manager import DiskManager


class MirrorService:
    """Service for mirroring videos between channels"""
    
    def __init__(
        self,
        telegram: Client,
        supabase: SupabaseClient,
        anti_ban: AntiBanManager,
        disk_manager: DiskManager,
        redis_client: Optional[redis.Redis] = None
    ):
        self.telegram = telegram
        self.supabase = supabase
        self.anti_ban = anti_ban
        self.disk_manager = disk_manager
        self.redis = redis_client
        
        self._cancelled_jobs: set[str] = set()
        self._paused_jobs: set[str] = set()
    
    async def _mark_job_active_in_redis(self, job_id: str):
        """Mark job as active in Redis for queue metrics"""
        if self.redis:
            try:
                await self.redis.rpush("celery:active:mirror", job_id)
                await self.redis.expire("celery:active:mirror", 300)  # 5 min TTL
                logger.debug(f"Marked job {job_id} as active in Redis")
            except Exception as e:
                logger.warning(f"Failed to mark job active in Redis: {e}")
    
    async def _mark_job_done_in_redis(self, job_id: str):
        """Remove job from active list in Redis"""
        if self.redis:
            try:
                await self.redis.lrem("celery:active:mirror", 0, job_id)
                logger.debug(f"Removed job {job_id} from active list")
            except Exception as e:
                logger.warning(f"Failed to remove job from active list: {e}")
    
    async def _check_job_status_from_db(self, job_id: str) -> str:
        """Check job status from database (for persistent pause/cancel state)"""
        result = self.supabase.table('mirror_jobs')\
            .select('status')\
            .eq('id', job_id)\
            .single()\
            .execute()
        return result.data.get('status') if result.data else 'unknown'
    
    async def _get_last_processed_message_id(self, job_id: str) -> int:
        """Get the last successfully processed message ID for resuming"""
        # Get the minimum message_id from mirror_history (since we iterate from newest to oldest)
        result = self.supabase.table('mirror_history')\
            .select('source_message_id')\
            .eq('job_id', job_id)\
            .order('source_message_id', desc=False)\
            .limit(1)\
            .execute()
        
        if result.data and len(result.data) > 0:
            last_id = result.data[0].get('source_message_id')
            logger.info(f"Found last processed message ID: {last_id}")
            return last_id
        return 0
    
    async def _resolve_channel(self, channel_id: Optional[int], channel_name: Optional[str]) -> Optional[int]:
        """Resolve channel username to ID using Pyrogram and ensure we can access it"""
        resolved_id = None
        
        # Try to resolve from username first (most reliable)
        if channel_name:
            try:
                # Remove @ if present
                username = channel_name.lstrip('@').strip()
                chat = await self.telegram.get_chat(username)
                logger.info(f"Resolved {channel_name} to ID: {chat.id}")
                resolved_id = chat.id
            except Exception as e:
                logger.warning(f"Failed to resolve channel by username {channel_name}: {e}")
        
        # If no resolved_id yet, try with provided channel_id
        if not resolved_id and channel_id and channel_id != 0:
            resolved_id = channel_id
        
        # If still no ID, return None
        if not resolved_id:
            return None
        
        # Now ensure we can access the channel by resolving the peer
        try:
            # Try to get chat info to ensure peer is resolved
            chat = await self.telegram.get_chat(resolved_id)
            logger.info(f"Channel verified: {chat.title or chat.first_name} (ID: {chat.id})")
            return chat.id
        except PeerIdInvalid:
            # Try with -100 prefix for supergroups/channels
            if resolved_id > 0:
                try:
                    prefixed_id = int(f"-100{resolved_id}")
                    chat = await self.telegram.get_chat(prefixed_id)
                    logger.info(f"Channel verified with -100 prefix: {chat.title} (ID: {chat.id})")
                    return chat.id
                except Exception as e:
                    logger.error(f"Failed to resolve channel with -100 prefix: {e}")
            
            logger.error(f"PEER_ID_INVALID for channel {resolved_id}. Make sure the worker account has joined/subscribed to this channel.")
            return None
        except ChannelPrivate:
            logger.error(f"Channel {resolved_id} is private. Worker needs to be invited.")
            return None
        except Exception as e:
            logger.error(f"Failed to verify channel access for {resolved_id}: {e}")
            return None
    
    async def process_mirror_job(self, job_id: str):
        """
        Process a full mirror job.
        Downloads videos from source channel and uploads to target or saves to local storage.
        """
        logger.info(f"Starting mirror job: {job_id}")
        
        # Get job details
        job = await self._get_job(job_id)
        if not job:
            logger.error(f"Job {job_id} not found")
            return
        
        # Resolve channel IDs from usernames if needed
        source_channel = await self._resolve_channel(
            job.get('source_channel_id'),
            job.get('source_channel_name')
        )
        target_channel = await self._resolve_channel(
            job.get('target_channel_id'),
            job.get('target_channel_name')
        )
        
        destination_type = job.get('destination_type', 'telegram')
        local_storage_path = job.get('local_storage_path')
        
        logger.info(f"Job config: source={source_channel}, target={target_channel}, dest_type={destination_type}, local_path={local_storage_path}")
        
        # Validate source channel
        if not source_channel:
            source_info = job.get('source_channel_name') or job.get('source_channel_id')
            raise Exception(
                f"Could not access source channel: {source_info}. "
                "Make sure the worker account has joined/subscribed to this channel. "
                "If using channel ID, try using the channel @username instead."
            )
        
        # Validate target channel if uploading to Telegram
        if destination_type in ['telegram', 'both'] and not target_channel:
            target_info = job.get('target_channel_name') or job.get('target_channel_id')
            raise Exception(
                f"Could not access target channel: {target_info}. "
                "Make sure the worker account is an admin in this channel with posting rights."
            )
        
        # Update job with resolved channel IDs
        await self._update_job(job_id, {
            'source_channel_id': source_channel,
            'target_channel_id': target_channel
        })
        
        # Validate local storage path if needed
        if destination_type in ['local', 'both'] and local_storage_path:
            os.makedirs(local_storage_path, exist_ok=True)
        
        try:
            # Skip counting for speed - we'll update total as we scan
            # (Counting can be VERY slow for large channels)
            logger.info(f"⚡ Skipping total count for speed - will update as we scan messages")
            total_videos = 0  # Will be updated during iteration
            
            # Check if job was paused - respect DB status
            db_status = await self._check_job_status_from_db(job_id)
            if db_status == 'paused':
                logger.info(f"Job {job_id} is paused in database, waiting for resume signal...")
                self._paused_jobs.add(job_id)
            
            # Get last processed message ID for resuming
            last_processed_id = await self._get_last_processed_message_id(job_id)
            is_resuming = last_processed_id > 0
            
            if is_resuming:
                logger.info(f"Resuming job {job_id} from message ID {last_processed_id}")
            else:
                # Fresh start - check if job thinks it's resuming but DB is empty
                current_job = await self._get_job(job_id)
                if current_job.get('processed_count', 0) > 0:
                    logger.warning(
                        f"Job {job_id} has processed_count={current_job.get('processed_count')} "
                        f"but no history in database. Starting from beginning."
                    )
                    # Reset counters for fresh start
                    await self._update_job(job_id, {
                        'processed_count': 0,
                        'success_count': 0,
                        'failed_count': 0,
                        'skipped_count': 0
                    })
                logger.info(f"Starting fresh job {job_id} from newest messages")
            
            # Only update status if not paused, and preserve started_at if resuming
            update_data = {
                'total_messages': total_videos,
            }
            if db_status != 'paused':
                update_data['status'] = 'running'
            if not is_resuming:
                update_data['started_at'] = datetime.utcnow().isoformat()
            
            await self._update_job(job_id, update_data)
            
            # Mark job as active in Redis for queue metrics
            await self._mark_job_active_in_redis(job_id)
            
            # Process videos
            processed = 0
            success = 0
            failed = 0
            skipped = 0
            
            # Track iteration progress to detect infinite loops
            last_progress_time = asyncio.get_event_loop().time()
            max_idle_seconds = 300  # 5 minutes without processing any video = stuck
            
            logger.info(f"Starting video iteration for job {job_id}")
            
            async for message in self._iter_channel_videos(source_channel, job, job_id, offset_id=last_processed_id):
                # Check for cancellation (from memory and DB)
                if job_id in self._cancelled_jobs:
                    logger.info(f"Job {job_id} cancelled")
                    await self._update_job(job_id, {'status': 'cancelled'})
                    return
                
                # Check DB status periodically for pause/cancel
                if processed % 10 == 0:  # Check every 10 videos
                    db_status = await self._check_job_status_from_db(job_id)
                    if db_status == 'cancelled':
                        logger.info(f"Job {job_id} cancelled from dashboard")
                        self._cancelled_jobs.add(job_id)
                        return
                    elif db_status == 'paused':
                        self._paused_jobs.add(job_id)
                        await self._update_job(job_id, {'status': 'paused'})
                
                # Check for pause (from memory, synced with DB)
                while job_id in self._paused_jobs:
                    logger.debug(f"Job {job_id} is paused, checking DB status...")
                    db_status = await self._check_job_status_from_db(job_id)
                    if db_status == 'running':
                        logger.info(f"Job {job_id} resumed from dashboard")
                        self._paused_jobs.discard(job_id)
                        break
                    elif db_status == 'cancelled':
                        logger.info(f"Job {job_id} cancelled while paused")
                        self._cancelled_jobs.add(job_id)
                        await self._update_job(job_id, {'status': 'cancelled'})
                        return
                    await asyncio.sleep(5)
                
                logger.info(f"Processing video #{processed + 1}: message_id={message.id}")
                
                # Update progress timer
                last_progress_time = asyncio.get_event_loop().time()
                
                # Anti-ban checks (skip for first video to start faster)
                if processed > 0:
                    await self.anti_ban.wait_if_needed()
                
                processed += 1
                
                # Check if already mirrored
                if await self._is_already_mirrored(job_id, message.id):
                    logger.debug(f"Video {message.id} already mirrored, skipping")
                    skipped += 1
                    continue
                
                try:
                    # Mirror the video based on destination type
                    logger.info(f"Mirroring video {message.id}...")
                    await self._mirror_message(
                        message=message,
                        target_channel=target_channel,
                        job_id=job_id,
                        destination_type=destination_type,
                        local_storage_path=local_storage_path
                    )
                    success += 1
                    logger.info(f"Video {message.id} mirrored successfully")
                    
                except FloodWait as e:
                    logger.warning(f"FloodWait: sleeping {e.value} seconds")
                    await asyncio.sleep(e.value)
                    # Retry after flood wait
                    try:
                        await self._mirror_message(
                            message, target_channel, job_id,
                            destination_type, local_storage_path
                        )
                        success += 1
                    except Exception as retry_error:
                        logger.error(f"Retry failed: {retry_error}")
                        failed += 1
                        await self._log_error(job_id, message.id, str(retry_error))
                    
                except Exception as e:
                    logger.error(f"Error mirroring message {message.id}: {e}")
                    failed += 1
                    await self._log_error(job_id, message.id, str(e))
                
                # Update progress after each video for realtime updates
                await self._update_job(job_id, {
                    'processed_count': processed,
                    'success_count': success,
                    'failed_count': failed,
                    'skipped_count': skipped,
                    'current_video': f"Processing video #{processed}"
                })
            
            # Check if job ended without processing any videos (potential infinite loop)
            elapsed_time = asyncio.get_event_loop().time() - last_progress_time
            if processed == 0 and elapsed_time > max_idle_seconds:
                logger.warning(
                    f"Job {job_id} idle for {elapsed_time:.0f}s without processing videos. "
                    f"This might indicate an issue with resume logic or empty channel."
                )
                await self._update_job(job_id, {
                    'status': 'failed',
                    'error_message': f'Job idle for {elapsed_time:.0f}s without processing any videos. Channel might be empty or resume offset is incorrect.',
                    'completed_at': datetime.utcnow().isoformat()
                })
                await self._mark_job_done_in_redis(job_id)
                return
            
            # Job completed
            await self._update_job(job_id, {
                'status': 'completed',
                'processed_count': processed,
                'success_count': success,
                'failed_count': failed,
                'skipped_count': skipped,
                'current_video': None,
                'completed_at': datetime.utcnow().isoformat()
            })
            
            # Mark job as done in Redis
            await self._mark_job_done_in_redis(job_id)
            
            logger.info(f"Mirror job {job_id} completed: {success}/{processed} successful")
            
        except Exception as e:
            logger.error(f"Mirror job {job_id} failed: {e}")
            await self._update_job(job_id, {
                'status': 'failed',
                'error_message': str(e)
            })
            await self._mark_job_done_in_redis(job_id)
    
    async def _mirror_message(
        self,
        message: Message,
        target_channel: Optional[int],
        job_id: str,
        destination_type: str = 'telegram',
        local_storage_path: Optional[str] = None
    ):
        """Mirror a single message to target channel and/or local storage"""
        temp_path = await self.disk_manager.get_temp_path()
        file_path = None
        
        try:
            # Download video with retry for FILE_REFERENCE_EXPIRED
            file_path = await self._download_with_retry(message, temp_path)
            
            if message.video:
                caption = message.caption or ""
                filename = message.video.file_name or f"video_{message.id}.mp4"
            elif message.document and message.document.mime_type and message.document.mime_type.startswith('video/'):
                caption = message.caption or ""
                filename = message.document.file_name or f"video_{message.id}.mp4"
            else:
                return
            
            # Check if download was successful
            if not file_path or not os.path.exists(file_path):
                raise Exception(f"Download failed for message {message.id}")
            
            target_message_id = None
            local_file_path = None
            
            # Handle local storage
            if destination_type in ['local', 'both'] and local_storage_path:
                # Copy to local storage with original filename
                local_file_path = os.path.join(local_storage_path, filename)
                # Handle duplicate filenames
                base, ext = os.path.splitext(local_file_path)
                counter = 1
                while os.path.exists(local_file_path):
                    local_file_path = f"{base}_{counter}{ext}"
                    counter += 1
                
                shutil.copy2(file_path, local_file_path)
                logger.info(f"Saved to local: {local_file_path}")
            
            # Handle Telegram upload
            if destination_type in ['telegram', 'both'] and target_channel:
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
                target_message_id = sent.id
                logger.info(f"Uploaded to Telegram: message_id={target_message_id}")
            
            # Log success
            await self._log_mirror(
                job_id=job_id,
                source_message_id=message.id,
                target_message_id=target_message_id,
                status='success',
                local_path=local_file_path
            )
            
        finally:
            # Cleanup temp file
            await self.disk_manager.cleanup_file(file_path)
        
        # Apply delay after each operation (only if uploading to Telegram)
        if destination_type in ['telegram', 'both'] and target_channel:
            delay = random.uniform(settings.MIN_DELAY_SECONDS, settings.MAX_DELAY_SECONDS)
            await asyncio.sleep(delay)
    
    async def _download_with_retry(
        self,
        message: Message,
        temp_path: str,
        max_retries: int = 3
    ) -> Optional[str]:
        """
        Download media with retry logic for FILE_REFERENCE_EXPIRED error.
        
        When file references expire (common during long mirror operations with delays),
        we fetch a fresh message to get new file reference and retry.
        """
        current_message = message
        
        for attempt in range(max_retries):
            try:
                logger.debug(f"Download attempt {attempt + 1}/{max_retries} for message {current_message.id}")
                
                # Use client.download_media() instead of message.download()
                # This is more reliable for handling file references
                file_path = await self.telegram.download_media(
                    current_message,
                    file_name=temp_path
                )
                
                if file_path:
                    logger.info(f"Successfully downloaded message {current_message.id}")
                    return file_path
                else:
                    raise Exception("download_media returned None")
                    
            except FileReferenceExpired as e:
                logger.warning(f"File reference expired for message {current_message.id}, attempt {attempt + 1}/{max_retries}")
                
                if attempt < max_retries - 1:
                    # Fetch fresh message to get new file reference
                    try:
                        fresh_messages = await self.telegram.get_messages(
                            current_message.chat.id,
                            message_ids=current_message.id
                        )
                        
                        if fresh_messages:
                            current_message = fresh_messages
                            logger.info(f"Fetched fresh message, retrying download...")
                            await asyncio.sleep(1)  # Small delay before retry
                        else:
                            raise Exception(f"Could not fetch fresh message {message.id}")
                            
                    except Exception as fetch_error:
                        logger.error(f"Failed to fetch fresh message: {fetch_error}")
                        raise e
                else:
                    logger.error(f"Max retries exceeded for message {message.id}")
                    raise e
                    
            except FloodWait as e:
                logger.warning(f"FloodWait: sleeping for {e.value} seconds")
                await asyncio.sleep(e.value)
                # Don't count FloodWait as a retry attempt, just sleep and continue
                continue
                
            except Exception as e:
                logger.error(f"Download error for message {current_message.id}: {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(2)  # Wait before retry
                    continue
                raise
        
        return None
    
    async def _count_channel_videos(self, channel_id: int) -> int:
        """Quick estimate - return 0 to skip counting (will count during iteration)"""
        logger.info("Skipping pre-count, will count during processing")
        return 0
    
    async def _iter_channel_videos(
        self,
        channel_id: int,
        job: dict,
        job_id: str = None,
        offset_id: int = 0
    ) -> AsyncGenerator[Message, None]:
        """
        Iterate over videos in channel and update total count.
        
        Args:
            channel_id: The channel to iterate
            job: Job data
            job_id: Job ID for updates
            offset_id: Start from this message ID (for resuming). 
                       Messages with ID <= offset_id will be skipped.
        """
        logger.info(f"Starting to iterate videos from channel {channel_id}" + 
                   (f" (resuming from message_id > {offset_id})" if offset_id else " (fresh start)"))
        count = 0
        video_count = 0
        skipped_resume = 0
        
        logger.info(f"Fetching messages from channel {channel_id}... This may take a moment.")
        
        async for message in self.telegram.get_chat_history(channel_id):
            count += 1
            
            # Log first few messages for debugging (use INFO for visibility)
            if count <= 5:
                logger.info(f"📨 Message #{count}: id={message.id}, has_video={bool(message.video)}, offset_id={offset_id}")
            
            # Progress indicator every 50 messages
            if count % 50 == 0:
                logger.info(f"Scanned {count} messages, found {video_count} videos so far...")
            
            # Skip messages we've already processed (for resume)
            # Since get_chat_history returns newest first, we skip until we reach offset_id
            # Only skip if offset_id is set (> 0) - if 0, this is a fresh start
            if offset_id > 0 and message.id >= offset_id:
                skipped_resume += 1
                if skipped_resume % 100 == 0:
                    logger.info(f"Skipping already processed messages... ({skipped_resume} skipped)")
                continue
            
            # If we've processed past the offset, log it once
            if offset_id > 0 and skipped_resume > 0 and video_count == 0:
                logger.info(f"✅ Skipped {skipped_resume} already-processed messages, now processing new videos from message ID {message.id}")
            
            # Update estimated total periodically based on messages seen
            if job_id and count % 100 == 0:
                # Rough estimate: assume we're ~10% through
                estimated_total = count * 10
                await self._update_job(job_id, {'total_messages': estimated_total})
            
            if message.video or (message.document and message.document.mime_type and message.document.mime_type.startswith('video/')):
                video_count += 1
                logger.info(f"🎥 Found video #{video_count}: message_id={message.id}")
                yield message
        
        # Final update with actual total
        if job_id:
            await self._update_job(job_id, {'total_messages': video_count + skipped_resume})
        
        logger.info(f"✅ Finished iterating channel, found {video_count} new videos out of {count} messages" +
                   (f" (skipped {skipped_resume} already processed)" if skipped_resume else ""))
    
    async def _get_job(self, job_id: str) -> Optional[dict]:
        """Get job from database"""
        result = self.supabase.table('mirror_jobs')\
            .select('*')\
            .eq('id', job_id)\
            .single()\
            .execute()
        return result.data
    
    async def _update_job(self, job_id: str, data: dict):
        """Update job in database"""
        self.supabase.table('mirror_jobs')\
            .update(data)\
            .eq('id', job_id)\
            .execute()
    
    async def _is_already_mirrored(self, job_id: str, message_id: int) -> bool:
        """Check if message was already mirrored"""
        result = self.supabase.table('mirror_history')\
            .select('id')\
            .eq('job_id', job_id)\
            .eq('source_message_id', message_id)\
            .eq('status', 'success')\
            .execute()
        return len(result.data) > 0
    
    async def _log_mirror(
        self,
        job_id: str,
        source_message_id: int,
        target_message_id: Optional[int],
        status: str,
        error: Optional[str] = None,
        local_path: Optional[str] = None
    ):
        """Log mirror result"""
        data = {
            'job_id': job_id,
            'source_message_id': source_message_id,
            'target_message_id': target_message_id,
            'status': status,
            'error_message': error
        }
        # Add local_path if the column exists (optional)
        if local_path:
            data['local_path'] = local_path
            
        self.supabase.table('mirror_history').insert(data).execute()
    
    async def _log_error(self, job_id: str, message_id: int, error: str):
        """Log error for a message"""
        await self._log_mirror(job_id, message_id, None, 'failed', error)
    
    def cancel_job(self, job_id: str):
        """Mark job for cancellation"""
        self._cancelled_jobs.add(job_id)
        # Also update DB
        self.supabase.table('mirror_jobs').update({'status': 'cancelled'}).eq('id', job_id).execute()
    
    def pause_job(self, job_id: str):
        """Mark job as paused"""
        self._paused_jobs.add(job_id)
        # Also update DB for persistence
        self.supabase.table('mirror_jobs').update({'status': 'paused'}).eq('id', job_id).execute()
        logger.info(f"Job {job_id} paused (persisted to DB)")
    
    def resume_job(self, job_id: str):
        """Resume paused job"""
        self._paused_jobs.discard(job_id)
        # Also update DB
        self.supabase.table('mirror_jobs').update({'status': 'running'}).eq('id', job_id).execute()
        logger.info(f"Job {job_id} resumed (persisted to DB)")
