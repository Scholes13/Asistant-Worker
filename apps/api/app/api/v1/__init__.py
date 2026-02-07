"""
API v1 Router - combines all endpoint routers
"""
from fastapi import APIRouter

from app.api.v1 import (
    mirror, download, sync, queue, channel, stats, 
    connection, worker, filesystem, session,
    dlq, monitoring
)

router = APIRouter()

# Include all routers
router.include_router(mirror.router, prefix="/mirror", tags=["Mirror"])
router.include_router(download.router, prefix="/download", tags=["Download"])
router.include_router(sync.router, prefix="/sync", tags=["Sync"])
router.include_router(queue.router, prefix="/queue", tags=["Queue"])
router.include_router(channel.router, prefix="/channel", tags=["Channel"])
router.include_router(stats.router, prefix="/stats", tags=["Stats"])
router.include_router(connection.router, prefix="/connection", tags=["Connection"])
router.include_router(worker.router, prefix="/workers", tags=["Workers"])
router.include_router(filesystem.router, prefix="/filesystem", tags=["Filesystem"])
router.include_router(session.router, prefix="/session", tags=["Session"])
router.include_router(dlq.router, prefix="/dlq", tags=["Dead Letter Queue"])
router.include_router(monitoring.router, prefix="/monitoring", tags=["Monitoring"])
