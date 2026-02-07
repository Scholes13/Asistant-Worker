"""
Celery Application Configuration
"""
from celery import Celery

from app.config import get_settings

settings = get_settings()

# Fix Upstash Redis URL - add ssl_cert_reqs parameter
redis_url = settings.REDIS_URL
if redis_url.startswith('rediss://') and 'ssl_cert_reqs' not in redis_url:
    # Add SSL parameter for Upstash
    separator = '&' if '?' in redis_url else '?'
    redis_url = f"{redis_url}{separator}ssl_cert_reqs=CERT_NONE"

celery_app = Celery(
    "moviestream",
    broker=redis_url,
    backend=redis_url,
    include=[
        "app.tasks.mirror_tasks",
        "app.tasks.download_tasks",
    ],
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    
    # Task execution settings
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    
    # Retry settings
    task_default_retry_delay=60,
    task_max_retries=3,
    
    # Rate limiting - to prevent overwhelming Telegram
    task_default_rate_limit="2/m",  # 2 tasks per minute
    
    # Worker settings
    worker_prefetch_multiplier=1,
    worker_concurrency=1,  # Single worker to maintain delays
    
    # Task result settings
    result_expires=3600 * 24,  # Results expire after 24 hours
    
    # Task routing
    task_routes={
        "app.tasks.mirror_tasks.*": {"queue": "mirror"},
        "app.tasks.download_tasks.*": {"queue": "download"},
    },
    
    # Beat schedule for periodic tasks
    beat_schedule={
        "cleanup-temp-files": {
            "task": "app.tasks.maintenance.cleanup_temp_files",
            "schedule": 3600.0,  # Every hour
        },
    },
)
