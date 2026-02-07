"""
Monitoring API Router - Endpoints for system monitoring and health checks
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional

from app.api.deps import get_current_user, get_supabase
from app.schemas.monitoring import (
    WorkerHealthMetrics,
    WorkerHealthResponse,
    WorkerListResponse,
    MonitoringDashboardResponse,
    QueueMetricsSnapshot
)
from app.services.monitoring_service import MonitoringService
from supabase import Client
import redis
from app.config import get_settings

settings = get_settings()

router = APIRouter()


def get_redis_client():
    """Dependency for Redis client - supports Upstash SSL"""
    return redis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
        ssl_cert_reqs=None  # Required for Upstash
    )


@router.get("/dashboard", response_model=MonitoringDashboardResponse)
async def get_dashboard(
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase),
    redis_client: redis.Redis = Depends(get_redis_client)
):
    """
    Get complete monitoring dashboard data
    
    Includes:
    - Worker health status
    - Queue metrics
    - DLQ statistics
    - System status
    """
    service = MonitoringService(supabase, redis_client)
    
    return await service.get_dashboard_data()


@router.get("/workers", response_model=WorkerListResponse)
async def get_workers(
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Get all workers with their health status
    """
    service = MonitoringService(supabase)
    
    return await service.get_all_workers()


@router.get("/workers/{worker_id}", response_model=WorkerHealthResponse)
async def get_worker(
    worker_id: str,
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Get health metrics for specific worker
    """
    service = MonitoringService(supabase)
    
    worker = await service.get_worker_health(worker_id)
    
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    
    return worker


@router.post("/workers/{worker_id}/heartbeat")
async def worker_heartbeat(
    worker_id: str,
    metrics: WorkerHealthMetrics,
    supabase: Client = Depends(get_supabase)
):
    """
    Worker heartbeat endpoint (called by workers)
    
    Workers should call this every 30-60 seconds with current metrics
    
    TODO: Add worker authentication token
    """
    service = MonitoringService(supabase)
    
    return await service.upsert_worker_health(worker_id, metrics)


@router.post("/workers/{worker_id}/offline")
async def mark_worker_offline(
    worker_id: str,
    supabase: Client = Depends(get_supabase)
):
    """
    Mark worker as offline (called when worker shuts down)
    
    TODO: Add worker authentication token
    """
    service = MonitoringService(supabase)
    
    success = await service.mark_worker_offline(worker_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to mark worker offline")
    
    return {"success": True, "message": f"Worker {worker_id} marked offline"}


@router.post("/cleanup-stale-workers")
async def cleanup_stale_workers(
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Cleanup stale workers (no heartbeat in 2+ minutes)
    
    TODO: Make this a scheduled task
    """
    service = MonitoringService(supabase)
    
    count = await service.cleanup_stale_workers()
    
    return {
        "success": True,
        "message": f"Marked {count} stale workers as offline"
    }


@router.get("/queue/{queue_name}", response_model=QueueMetricsSnapshot)
async def get_queue_metrics(
    queue_name: str,
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase),
    redis_client: redis.Redis = Depends(get_redis_client)
):
    """
    Get current metrics for specific queue
    
    - **queue_name**: Name of queue (mirror, download, celery)
    """
    service = MonitoringService(supabase, redis_client)
    
    return await service.get_queue_metrics(queue_name)


@router.get("/queue/{queue_name}/history")
async def get_queue_history(
    queue_name: str,
    hours: int = Query(24, ge=1, le=168),  # Max 1 week
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Get historical queue metrics for charting
    
    - **queue_name**: Name of queue
    - **hours**: Hours of history to fetch (default: 24, max: 168)
    """
    service = MonitoringService(supabase)
    
    history = await service.get_queue_history(queue_name, hours)
    
    return {
        "queue_name": queue_name,
        "hours": hours,
        "data_points": len(history),
        "history": history
    }


@router.get("/health")
async def health_check():
    """
    Simple health check endpoint (no auth required)
    """
    return {
        "status": "healthy",
        "service": "moviestream-api",
        "timestamp": "2026-02-01T00:00:00Z"
    }
