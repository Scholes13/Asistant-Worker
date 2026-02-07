"""
Session Generation API - Generate Telegram session without terminal
"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from loguru import logger
import asyncio
import os
import tempfile
from pyrogram import Client
from pyrogram.errors import SessionPasswordNeeded, PhoneCodeInvalid, PhoneCodeExpired

from app.api.deps import get_current_user, get_supabase

router = APIRouter()


class SessionStartRequest(BaseModel):
    """Request to start session generation"""
    api_id: int
    api_hash: str
    phone_number: str
    worker_name: str


class SessionStartResponse(BaseModel):
    """Response after starting session generation"""
    session_id: str
    phone_code_hash: str
    message: str


class SessionVerifyRequest(BaseModel):
    """Request to verify OTP and complete session"""
    session_id: str
    phone_code_hash: str
    phone_code: str
    api_id: int
    api_hash: str
    phone_number: str
    worker_name: str
    two_factor_password: Optional[str] = None


class SessionVerifyResponse(BaseModel):
    """Response after verifying session"""
    success: bool
    session_string: str
    worker_id: str
    message: str


# Store temporary clients (in production, use Redis)
_temp_clients = {}


@router.post("/start", response_model=SessionStartResponse)
async def start_session_generation(
    request: SessionStartRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Step 1: Start session generation and send OTP to phone
    """
    try:
        # Create temporary session file
        session_id = f"temp_{current_user['id']}_{request.phone_number}"
        session_file = os.path.join(tempfile.gettempdir(), f"{session_id}.session")
        
        # Initialize Pyrogram client
        client = Client(
            name=session_id,
            api_id=request.api_id,
            api_hash=request.api_hash,
            phone_number=request.phone_number,
            workdir=tempfile.gettempdir()
        )
        
        await client.connect()
        
        # Send code to phone
        sent_code = await client.send_code(request.phone_number)
        phone_code_hash = sent_code.phone_code_hash
        
        # Store client temporarily (for verification step)
        _temp_clients[session_id] = {
            'client': client,
            'phone_code_hash': phone_code_hash,
            'api_id': request.api_id,
            'api_hash': request.api_hash,
            'phone_number': request.phone_number,
            'worker_name': request.worker_name,
            'user_id': current_user['id']
        }
        
        logger.info(f"OTP sent to {request.phone_number}")
        
        return SessionStartResponse(
            session_id=session_id,
            phone_code_hash=phone_code_hash,
            message=f"OTP code sent to {request.phone_number}. Please check your Telegram app."
        )
        
    except Exception as e:
        logger.error(f"Failed to start session generation: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to send OTP: {str(e)}"
        )


@router.post("/verify", response_model=SessionVerifyResponse)
async def verify_session_code(
    request: SessionVerifyRequest,
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Step 2: Verify OTP code and complete session generation
    """
    session_id = request.session_id
    
    if session_id not in _temp_clients:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Session expired or invalid. Please start again."
        )
    
    temp_data = _temp_clients[session_id]
    client = temp_data['client']
    
    try:
        # Sign in with OTP code
        try:
            signed_in = await client.sign_in(
                request.phone_number,
                temp_data['phone_code_hash'],
                request.phone_code
            )
        except SessionPasswordNeeded:
            # 2FA enabled - need password
            if not request.two_factor_password:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Two-factor authentication is enabled. Please provide your password."
                )
            
            signed_in = await client.check_password(request.two_factor_password)
        
        # Get user info
        me = await client.get_me()
        
        # Export session string
        session_string = await client.export_session_string()
        
        # Disconnect client
        await client.disconnect()
        
        # Clean up temp session file
        session_file = os.path.join(tempfile.gettempdir(), f"{session_id}.session")
        if os.path.exists(session_file):
            os.remove(session_file)
        
        # Save worker to database with API credentials
        worker_data = {
            'user_id': current_user['id'],
            'name': request.worker_name,
            'telegram_id': me.id,
            'username': me.username or '',
            'first_name': me.first_name or '',
            'last_name': me.last_name or '',
            'phone_number': request.phone_number,
            'api_id': temp_data['api_id'],
            'api_hash': temp_data['api_hash'],
            'session_string': session_string,
            'is_connected': False,
            'is_active': True,
            'account_type': 'userbot'
        }
        
        result = supabase.table('telegram_workers').insert(worker_data).execute()
        
        if not result.data:
            raise Exception("Failed to save worker to database")
        
        worker_id = result.data[0]['id']
        
        # Clean up temp client from memory
        del _temp_clients[session_id]
        
        logger.info(f"Worker {request.worker_name} created successfully with ID: {worker_id}")
        
        return SessionVerifyResponse(
            success=True,
            session_string=session_string,
            worker_id=worker_id,
            message=f"Worker '{request.worker_name}' added successfully! You can now start the worker."
        )
        
    except PhoneCodeInvalid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP code. Please check and try again."
        )
    except PhoneCodeExpired:
        # Clean up
        await client.disconnect()
        del _temp_clients[session_id]
        
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP code expired. Please start again."
        )
    except Exception as e:
        logger.error(f"Failed to verify session: {e}")
        
        # Clean up on error
        try:
            await client.disconnect()
        except:
            pass
        
        if session_id in _temp_clients:
            del _temp_clients[session_id]
        
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to verify code: {str(e)}"
        )


@router.post("/cancel/{session_id}")
async def cancel_session_generation(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Cancel ongoing session generation"""
    if session_id in _temp_clients:
        try:
            client = _temp_clients[session_id]['client']
            await client.disconnect()
        except:
            pass
        
        del _temp_clients[session_id]
        
        # Clean up temp file
        session_file = os.path.join(tempfile.gettempdir(), f"{session_id}.session")
        if os.path.exists(session_file):
            os.remove(session_file)
    
    return {"success": True, "message": "Session generation cancelled"}
