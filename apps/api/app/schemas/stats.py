"""
Stats schemas - Pydantic models for statistics
"""
from pydantic import BaseModel
from typing import List
from datetime import date


class MonthlyStats(BaseModel):
    """Monthly statistics"""
    downloads: int = 0
    uploads: int = 0
    mirrors: int = 0


class StatsOverviewResponse(BaseModel):
    """Response for stats overview"""
    total_downloads: int = 0
    total_uploads: int = 0
    total_mirrors: int = 0
    data_processed_gb: float = 0.0
    this_month: MonthlyStats = MonthlyStats()
    
    class Config:
        json_schema_extra = {
            "example": {
                "total_downloads": 1234,
                "total_uploads": 1200,
                "total_mirrors": 50,
                "data_processed_gb": 500.5,
                "this_month": {
                    "downloads": 100,
                    "uploads": 95,
                    "mirrors": 5
                }
            }
        }


class DailyStatItem(BaseModel):
    """Single day statistics"""
    date: date
    downloads: int = 0
    uploads: int = 0
    mirrors: int = 0


class StatsDailyResponse(BaseModel):
    """Response for daily stats"""
    data: List[DailyStatItem]
    from_date: date
    to_date: date
