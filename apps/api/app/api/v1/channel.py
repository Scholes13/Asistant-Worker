"""
Channel API endpoints - Telegram channel operations
"""
import json
import asyncio
from fastapi import APIRouter, Depends, HTTPException, status, Query
from loguru import logger
import redis.asyncio as aioredis

from app.schemas.channel import ChannelPreviewResponse, ChannelValidateResponse, ChannelResolveRequest, ChannelResolveResponse
from app.api.deps import get_current_user, get_supabase
from app.services.channel_service import ChannelService
from app.config import get_settings

router = APIRouter()
settings = get_settings()


@router.post("/resolve", response_model=ChannelResolveResponse)
async def resolve_channel(
    request: ChannelResolveRequest,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Resolve channel from username, link, or ID.
    Accepts: @username, t.me/username, https://t.me/username, or numeric ID
    Returns: channel info including ID, title, photo, member count
    """
    logger.info(f"User {current_user['id']} resolving channel: {request.channel_input}")
    
    # Parse input to get clean identifier
    channel_input = request.channel_input.strip()
    
    # Handle t.me links
    if 't.me/' in channel_input:
        # Extract username from link
        parts = channel_input.split('t.me/')
        if len(parts) > 1:
            channel_input = '@' + parts[1].split('/')[0].split('?')[0]
    
    # Ensure @ prefix for usernames
    if not channel_input.startswith('@') and not channel_input.startswith('-') and not channel_input.isdigit():
        channel_input = '@' + channel_input
    
    try:
        # Connect to Redis and send request to worker
        redis_client = await aioredis.from_url(settings.REDIS_URL)
        
        # Create request
        request_id = f"resolve:{current_user['id']}:{asyncio.get_event_loop().time()}"
        request_data = {
            'request_id': request_id,
            'channel': channel_input,
            'worker_id': request.worker_id  # Optional: specific worker to use
        }
        
        # Send request via pubsub
        await redis_client.publish('worker:channel:resolve', json.dumps(request_data))
        
        # Wait for response (with timeout)
        pubsub = redis_client.pubsub()
        await pubsub.subscribe(f'channel:resolved:{request_id}')
        
        timeout = 30  # 30 seconds timeout
        start_time = asyncio.get_event_loop().time()
        
        while asyncio.get_event_loop().time() - start_time < timeout:
            message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if message and message['type'] == 'message':
                response_data = json.loads(message['data'])
                await pubsub.unsubscribe(f'channel:resolved:{request_id}')
                await redis_client.close()
                
                if response_data.get('error'):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=response_data['error']
                    )
                
                return ChannelResolveResponse(**response_data)
        
        await pubsub.unsubscribe(f'channel:resolved:{request_id}')
        await redis_client.close()
        
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Worker did not respond in time. Make sure a worker is running."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error resolving channel: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to resolve channel: {str(e)}"
        )
async def preview_channel(
    channel: str = Query(..., description="Channel username (@channel) or ID (-100xxx)"),
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Preview channel information before mirroring.
    Returns video count, date range, etc.
    """
    logger.info(f"User {current_user['id']} previewing channel: {channel}")
    
    service = ChannelService(supabase)
    result = await service.preview_channel(channel)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found or not accessible"
        )
    
    return result


@router.get("/validate", response_model=ChannelValidateResponse)
async def validate_channel(
    channel: str = Query(..., description="Channel username (@channel) or ID (-100xxx)"),
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Validate channel access (can read/write).
    """
    service = ChannelService(supabase)
    result = await service.validate_access(channel)
    
    return result
