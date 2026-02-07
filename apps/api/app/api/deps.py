"""
API Dependencies - Authentication and database connections
"""
from functools import lru_cache
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import create_client, Client
from loguru import logger

from app.config import get_settings

# Security scheme
security = HTTPBearer()

# Global Supabase client (singleton pattern)
_supabase_client: Client | None = None


def get_supabase() -> Client:
    """
    Get Supabase client instance (singleton).
    Reuses the same client across all requests for better performance.
    """
    global _supabase_client
    if _supabase_client is None:
        settings = get_settings()
        _supabase_client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_ROLE_KEY
        )
        logger.info("Supabase client initialized (singleton)")
    return _supabase_client


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase)
) -> dict:
    """
    Validate JWT token and return current user.
    Token should be obtained from Supabase Auth.
    """
    token = credentials.credentials
    
    try:
        # Verify token with Supabase
        user_response = supabase.auth.get_user(token)
        
        if not user_response or not user_response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
                headers={"WWW-Authenticate": "Bearer"}
            )
        
        user = user_response.user
        logger.info(f"Authenticated user: {user.id} ({user.email})")
        
        # Get user profile from database
        profile_response = supabase.table('profiles').select('*').eq('id', user.id).execute()
        
        if profile_response.data and len(profile_response.data) > 0:
            return {
                'id': user.id,
                'email': user.email,
                'role': 'user',  # Default role
                **profile_response.data[0]
            }
        
        # Auto-create profile if it doesn't exist
        logger.info(f"Creating profile for user {user.id} ({user.email})")
        new_profile = {
            'id': user.id,
            'email': user.email,
            'full_name': user.user_metadata.get('full_name', user.user_metadata.get('name', '')),
            'avatar_url': user.user_metadata.get('avatar_url', user.user_metadata.get('picture', '')),
        }
        
        try:
            supabase.table('profiles').insert(new_profile).execute()
        except Exception as insert_err:
            logger.warning(f"Could not create profile (may already exist): {insert_err}")
        
        return {
            'id': user.id,
            'email': user.email,
            'role': 'user',
            **new_profile
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Auth error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )


async def get_admin_user(
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Verify current user is admin.
    """
    if current_user.get('role') != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user
