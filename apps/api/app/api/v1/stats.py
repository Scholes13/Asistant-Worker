"""
Stats API endpoints - Statistics and analytics
"""
from fastapi import APIRouter, Depends, Query
from datetime import date, timedelta
from loguru import logger

from app.schemas.stats import StatsOverviewResponse, StatsDailyResponse
from app.api.deps import get_current_user, get_supabase
from app.services.stats_service import StatsService

router = APIRouter()


@router.get("/overview", response_model=StatsOverviewResponse)
async def get_stats_overview(
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Get user statistics overview.
    """
    service = StatsService(supabase)
    result = await service.get_overview(current_user['id'])
    
    return result


@router.get("/daily", response_model=StatsDailyResponse)
async def get_daily_stats(
    from_date: date = Query(default=None, description="Start date (default: 30 days ago)"),
    to_date: date = Query(default=None, description="End date (default: today)"),
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """
    Get daily statistics for date range.
    """
    # Default to last 30 days
    if not to_date:
        to_date = date.today()
    if not from_date:
        from_date = to_date - timedelta(days=30)
    
    service = StatsService(supabase)
    result = await service.get_daily_stats(
        user_id=current_user['id'],
        from_date=from_date,
        to_date=to_date
    )
    
    return result
