"""
Filesystem API - Browse server directories for local storage selection
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
from pathlib import Path
import os
from loguru import logger

from app.api.deps import get_current_user

router = APIRouter()


class FolderItem(BaseModel):
    """Single folder item"""
    name: str
    path: str
    is_dir: bool = True
    has_children: bool = False


class FolderListResponse(BaseModel):
    """Response for folder listing"""
    current_path: str
    parent_path: Optional[str]
    folders: List[FolderItem]
    drives: Optional[List[str]] = None


def get_windows_drives() -> List[str]:
    """Get available Windows drives"""
    drives = []
    for letter in 'CDEFGHIJKLMNOPQRSTUVWXYZ':
        drive = f"{letter}:/"
        if os.path.exists(drive):
            drives.append(drive)
    return drives


@router.get("/browse", response_model=FolderListResponse)
async def browse_folders(
    path: str = Query(None, description="Path to browse. Empty for root/drives"),
    current_user: dict = Depends(get_current_user)
):
    """
    Browse server filesystem for folder selection.
    Returns list of folders at given path.
    """
    try:
        # If no path provided, return drives (Windows) or root (Linux)
        if not path or path == "/":
            if os.name == 'nt':  # Windows
                drives = get_windows_drives()
                return FolderListResponse(
                    current_path="/",
                    parent_path=None,
                    folders=[
                        FolderItem(name=d, path=d, has_children=True)
                        for d in drives
                    ],
                    drives=drives
                )
            else:  # Linux/Mac
                path = "/"
        
        # Normalize path
        target_path = Path(path).resolve()
        
        # Security check - prevent accessing sensitive directories
        sensitive_paths = ['/etc', '/root', 'C:/Windows', 'C:/Program Files']
        for sensitive in sensitive_paths:
            if str(target_path).lower().startswith(sensitive.lower()):
                raise HTTPException(status_code=403, detail="Access denied to this directory")
        
        if not target_path.exists():
            raise HTTPException(status_code=404, detail="Path not found")
        
        if not target_path.is_dir():
            raise HTTPException(status_code=400, detail="Path is not a directory")
        
        # List folders only (not files)
        folders = []
        try:
            for item in sorted(target_path.iterdir()):
                if item.is_dir() and not item.name.startswith('.'):
                    # Check if it has subdirectories
                    has_children = False
                    try:
                        has_children = any(
                            sub.is_dir() for sub in item.iterdir() 
                            if not sub.name.startswith('.')
                        )
                    except PermissionError:
                        pass
                    
                    folders.append(FolderItem(
                        name=item.name,
                        path=str(item).replace('\\', '/'),
                        has_children=has_children
                    ))
        except PermissionError:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        # Get parent path
        parent_path = None
        if target_path.parent != target_path:
            parent = str(target_path.parent).replace('\\', '/')
            if os.name == 'nt' and len(parent) == 2:  # e.g., "C:"
                parent = parent + "/"
            if parent != str(target_path).replace('\\', '/'):
                parent_path = parent
        
        # For drive root like "C:/", parent should be "/"
        if os.name == 'nt' and len(str(target_path)) <= 3:
            parent_path = "/"
        
        return FolderListResponse(
            current_path=str(target_path).replace('\\', '/'),
            parent_path=parent_path,
            folders=folders,
            drives=get_windows_drives() if os.name == 'nt' else None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error browsing filesystem: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/create-folder")
async def create_folder(
    path: str = Query(..., description="Full path of folder to create"),
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new folder at the specified path.
    """
    try:
        folder_path = Path(path)
        folder_path.mkdir(parents=True, exist_ok=True)
        return {"success": True, "path": str(folder_path).replace('\\', '/')}
    except Exception as e:
        logger.error(f"Error creating folder: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/validate")
async def validate_path(
    path: str = Query(..., description="Path to validate"),
    current_user: dict = Depends(get_current_user)
):
    """
    Validate if a path exists and is writable.
    """
    try:
        folder_path = Path(path)
        exists = folder_path.exists()
        is_dir = folder_path.is_dir() if exists else False
        writable = os.access(folder_path, os.W_OK) if exists else False
        
        # Check parent if path doesn't exist
        can_create = False
        if not exists:
            parent = folder_path.parent
            can_create = parent.exists() and os.access(parent, os.W_OK)
        
        return {
            "path": str(folder_path).replace('\\', '/'),
            "exists": exists,
            "is_directory": is_dir,
            "writable": writable,
            "can_create": can_create
        }
    except Exception as e:
        return {
            "path": path,
            "exists": False,
            "is_directory": False,
            "writable": False,
            "can_create": False,
            "error": str(e)
        }
