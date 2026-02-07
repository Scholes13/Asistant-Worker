"""
Download Tasks - Celery tasks for external URL downloads
"""
from celery import shared_task
from loguru import logger

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, max_retries=3)
def process_download(self, download_id: str, upload_immediately: bool = True):
    """
    Process a download from external URL.
    This task dispatches the download to the worker service.
    """
    logger.info(f"Processing download: {download_id}")
    
    try:
        from supabase import create_client
        from app.config import settings
        
        supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
        
        # Update status to downloading
        supabase.table('download_logs').update({
            'status': 'downloading'
        }).eq('id', download_id).execute()
        
        # Dispatch to worker
        _dispatch_download_to_worker(download_id, upload_immediately)
        
        logger.info(f"Download {download_id} dispatched to worker")
        
    except Exception as e:
        logger.error(f"Error processing download {download_id}: {e}")
        
        try:
            from supabase import create_client
            from app.config import settings
            
            supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
            supabase.table('download_logs').update({
                'status': 'failed',
                'error_message': str(e)
            }).eq('id', download_id).execute()
        except Exception as update_error:
            logger.error(f"Failed to update download status: {update_error}")
        
        raise self.retry(exc=e)


@celery_app.task
def process_batch_download(download_ids: list[str], upload_immediately: bool = True):
    """Process multiple downloads in batch"""
    for download_id in download_ids:
        process_download.delay(download_id, upload_immediately)


def _dispatch_download_to_worker(download_id: str, upload_immediately: bool):
    """Dispatch download job to worker via Redis"""
    import redis
    import json
    from app.config import settings
    
    r = redis.from_url(settings.REDIS_URL)
    
    r.lpush('worker:download:queue', json.dumps({
        'download_id': download_id,
        'type': 'download',
        'upload_immediately': upload_immediately
    }))
    
    r.publish('worker:jobs', json.dumps({
        'download_id': download_id,
        'type': 'download'
    }))
