"""
Stats Service - Business logic for statistics
"""
from datetime import date, timedelta
from supabase import Client

from app.schemas.stats import (
    StatsOverviewResponse,
    StatsDailyResponse,
    MonthlyStats,
    DailyStatItem
)


class StatsService:
    """Service for statistics and analytics"""
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
    
    async def get_overview(self, user_id: str) -> StatsOverviewResponse:
        """Get user statistics overview"""
        # Total downloads
        downloads_result = self.supabase.table('download_logs')\
            .select('id', count='exact')\
            .eq('user_id', user_id)\
            .eq('status', 'completed')\
            .execute()
        
        # Total successful mirrors (from mirror_history)
        mirrors_result = self.supabase.table('mirror_jobs')\
            .select('success_count')\
            .eq('user_id', user_id)\
            .execute()
        
        total_mirrors = sum(job.get('success_count', 0) for job in mirrors_result.data)
        
        # This month's stats
        first_of_month = date.today().replace(day=1)
        
        month_downloads = self.supabase.table('download_logs')\
            .select('id', count='exact')\
            .eq('user_id', user_id)\
            .eq('status', 'completed')\
            .gte('created_at', first_of_month.isoformat())\
            .execute()
        
        return StatsOverviewResponse(
            total_downloads=downloads_result.count or 0,
            total_uploads=downloads_result.count or 0,  # Approximate
            total_mirrors=total_mirrors,
            data_processed_gb=0.0,  # TODO: Calculate from file sizes
            this_month=MonthlyStats(
                downloads=month_downloads.count or 0,
                uploads=month_downloads.count or 0,
                mirrors=0  # TODO: Calculate
            )
        )
    
    async def get_daily_stats(
        self,
        user_id: str,
        from_date: date,
        to_date: date
    ) -> StatsDailyResponse:
        """Get daily statistics for date range"""
        # Get downloads grouped by date
        downloads_result = self.supabase.table('download_logs')\
            .select('created_at')\
            .eq('user_id', user_id)\
            .eq('status', 'completed')\
            .gte('created_at', from_date.isoformat())\
            .lte('created_at', to_date.isoformat())\
            .execute()
        
        # Count downloads per day
        daily_counts = {}
        for dl in downloads_result.data:
            day = dl['created_at'][:10]  # Extract date part
            daily_counts[day] = daily_counts.get(day, 0) + 1
        
        # Build response for each day in range
        data = []
        current = from_date
        while current <= to_date:
            day_str = current.isoformat()
            data.append(DailyStatItem(
                date=current,
                downloads=daily_counts.get(day_str, 0),
                uploads=daily_counts.get(day_str, 0),  # Approximate
                mirrors=0  # TODO: Calculate
            ))
            current += timedelta(days=1)
        
        return StatsDailyResponse(
            data=data,
            from_date=from_date,
            to_date=to_date
        )
