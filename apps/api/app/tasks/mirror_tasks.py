"""
Mirror Tasks - Celery tasks for channel mirroring
"""
import asyncio
from uuid import UUID
from celery import shared_task
from loguru import logger

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, max_retries=3)
def process_mirror_job(self, job_id: str):
    """
    Process a mirror job.
    This task dispatches the job to the Pyrogram worker.
    
    The actual video downloading/uploading is done by the worker service,
    not directly in this Celery task. This task is responsible for:
    1. Updating job status in database
    2. Sending job to worker via Redis queue
    3. Monitoring job progress
    """
    logger.info(f"Processing mirror job: {job_id}")
    
    try:
        # Import here to avoid circular imports
        from supabase import create_client
        from app.config import settings
        
        supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
        
        # Update job status to running
        supabase.table('mirror_jobs').update({
            'status': 'running'
        }).eq('id', job_id).execute()
        
        # Send job to worker queue
        # The worker will pick this up and process it
        _dispatch_to_worker(job_id)
        
        logger.info(f"Mirror job {job_id} dispatched to worker")
        
    except Exception as e:
        logger.error(f"Error processing mirror job {job_id}: {e}")
        
        # Update job status to failed
        try:
            from supabase import create_client
            from app.config import settings
            
            supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
            supabase.table('mirror_jobs').update({
                'status': 'failed',
                'error_message': str(e)
            }).eq('id', job_id).execute()
        except Exception as update_error:
            logger.error(f"Failed to update job status: {update_error}")
        
        raise self.retry(exc=e)


@celery_app.task
def cancel_mirror_job(job_id: str):
    """Send cancellation signal to worker"""
    logger.info(f"Cancelling mirror job: {job_id}")
    
    import redis
    from app.config import settings
    
    r = redis.from_url(settings.REDIS_URL)
    r.publish('mirror:cancel', job_id)


@celery_app.task
def resume_mirror_job(job_id: str):
    """Resume a paused mirror job"""
    logger.info(f"Resuming mirror job: {job_id}")
    
    import redis
    from app.config import settings
    
    r = redis.from_url(settings.REDIS_URL)
    r.publish('mirror:resume', job_id)


def _dispatch_to_worker(job_id: str):
    """
    Dispatch job to Pyrogram worker via Redis queue.
    The worker is a separate service that handles actual Telegram operations.
    """
    import redis
    import json
    from app.config import settings
    
    r = redis.from_url(settings.REDIS_URL)
    
    # Push job to worker queue
    r.lpush('worker:mirror:queue', json.dumps({
        'job_id': job_id,
        'type': 'mirror'
    }))
    
    # Also publish for immediate processing if worker is listening
    r.publish('worker:jobs', json.dumps({
        'job_id': job_id,
        'type': 'mirror'
    }))
