# Monitoring & Dead Letter Queue Implementation Guide

## Overview

Implementasi sistem monitoring dan Dead Letter Queue (DLQ) untuk Moviestream project. Sistem ini memberikan visibilitas penuh terhadap kesehatan worker, status antrian, dan penanganan error yang lebih baik.

## 🎯 Fitur yang Diimplementasikan

### 1. Dead Letter Queue (DLQ)
**Tujuan:** Menangkap dan mengelola task yang gagal berulang kali, mencegah infinite retry loops.

**Fitur:**
- ✅ Automatic logging failed tasks ke database
- ✅ Retry mechanism dengan max attempts
- ✅ Manual retry dengan force option
- ✅ Mark as resolved/abandoned
- ✅ Statistics per user dan global
- ✅ Filter by status (failed, retrying, abandoned, resolved)

**Database Table:** `dead_letter_queue`

**Endpoints:**
```
GET  /api/v1/dlq/entries              - List DLQ entries (user)
GET  /api/v1/dlq/entries/{id}         - Get specific entry
POST /api/v1/dlq/retry                - Retry failed task
POST /api/v1/dlq/entries/{id}/resolve - Mark as resolved
POST /api/v1/dlq/entries/{id}/abandon - Mark as abandoned
GET  /api/v1/dlq/stats                - User DLQ stats
GET  /api/v1/dlq/admin/entries        - All entries (admin)
GET  /api/v1/dlq/admin/stats          - Global stats (admin)
```

### 2. Worker Health Monitoring
**Tujuan:** Real-time monitoring kesehatan worker (CPU, Memory, Disk, Network).

**Fitur:**
- ✅ Worker heartbeat setiap 30 detik
- ✅ System metrics collection (CPU, RAM, Disk)
- ✅ Task counting (active, completed, failed)
- ✅ Uptime tracking
- ✅ Auto-mark offline jika no heartbeat 2+ menit
- ✅ Worker status: online, offline, busy, error

**Database Table:** `worker_health`

**Endpoints:**
```
GET  /api/v1/monitoring/workers           - List all workers
GET  /api/v1/monitoring/workers/{id}      - Specific worker health
POST /api/v1/monitoring/workers/{id}/heartbeat - Worker heartbeat (internal)
POST /api/v1/monitoring/workers/{id}/offline   - Mark offline
POST /api/v1/monitoring/cleanup-stale-workers  - Cleanup stale
```

### 3. Queue Metrics Monitoring
**Tujuan:** Visibilitas antrian Redis (pending, active, failed tasks).

**Fitur:**
- ✅ Real-time queue length monitoring
- ✅ Historical metrics (time-series data)
- ✅ Per-queue metrics (mirror, download, celery)
- ✅ Processing rate calculation
- ✅ Average task duration

**Database Table:** `queue_metrics`

**Endpoints:**
```
GET /api/v1/monitoring/queue/{name}         - Current queue metrics
GET /api/v1/monitoring/queue/{name}/history - Historical data (24h default)
```

### 4. Monitoring Dashboard
**Tujuan:** Single endpoint untuk semua monitoring data.

**Endpoint:**
```
GET /api/v1/monitoring/dashboard
```

**Response:**
```json
{
  "workers": [...],
  "queue_metrics": [...],
  "total_pending": 10,
  "total_active": 2,
  "total_failed": 1,
  "dlq_count": 5,
  "system_status": "healthy" // healthy | degraded | critical
}
```

## 📁 File Structure

```
apps/
├── api/
│   ├── app/
│   │   ├── schemas/
│   │   │   ├── dlq.py              # DLQ Pydantic models
│   │   │   └── monitoring.py       # Monitoring Pydantic models
│   │   ├── services/
│   │   │   ├── dlq_service.py      # DLQ business logic
│   │   │   ├── monitoring_service.py # Monitoring business logic
│   │   │   └── queue_service.py    # Updated with monitoring
│   │   └── api/v1/
│   │       ├── dlq.py              # DLQ endpoints
│   │       └── monitoring.py       # Monitoring endpoints
│   │
└── worker/
    └── src/
        ├── utils/
        │   └── worker_monitor.py   # System metrics collection
        └── services/
            └── heartbeat_service.py # Heartbeat sender

supabase/
└── migrations/
    └── 20240107000000_add_dlq_and_monitoring.sql
```

## 🚀 Integration Guide

### Step 1: Run Migration
```bash
# Using Supabase CLI
supabase db push

# Or run SQL manually in Supabase Dashboard
```

### Step 2: Update Worker Main.py

```python
# apps/worker/src/main.py
import asyncio
import uuid
from loguru import logger

from src.utils.worker_monitor import WorkerMonitor
from src.services.heartbeat_service import HeartbeatService

# Generate unique worker ID
WORKER_ID = f"worker-{uuid.uuid4().hex[:8]}"

async def main():
    # Initialize monitoring
    monitor = WorkerMonitor(WORKER_ID, worker_name="Primary Mirror Worker")
    heartbeat = HeartbeatService(monitor)
    
    # Start heartbeat in background
    heartbeat_task = asyncio.create_task(heartbeat.start())
    
    try:
        # Your existing worker code here
        logger.info(f"Worker {WORKER_ID} started")
        
        # ... existing mirror/download logic ...
        
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        # Send final heartbeat marking offline
        await heartbeat.send_final_heartbeat()
        await heartbeat.stop()
        heartbeat_task.cancel()

if __name__ == "__main__":
    asyncio.run(main())
```

### Step 3: Add DLQ to Task Error Handler

```python
# apps/worker/src/services/mirror_service.py (atau download_service.py)
from supabase import create_client
from src.config import settings

async def handle_task_error(task_name: str, job_id: str, user_id: str, error: Exception):
    """Send failed task to DLQ"""
    supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
    
    dlq_entry = {
        "job_id": job_id,
        "user_id": user_id,
        "task_name": task_name,
        "error_type": type(error).__name__,
        "error_message": str(error),
        "error_traceback": traceback.format_exc(),
        "retry_count": 0,
        "max_retries": 3,
        "worker_id": WORKER_ID,
        "source_data": {...}  # Context data
    }
    
    supabase.table('dead_letter_queue').insert(dlq_entry).execute()
    logger.error(f"Task {task_name} failed and sent to DLQ: {error}")
```

### Step 4: Update Celery Config (Optional)

```python
# apps/api/app/tasks/celery_app.py

# Add DLQ handler
@celery_app.task(bind=True, max_retries=3)
def mirror_task_with_dlq(self, job_id: str, user_id: str):
    try:
        # ... existing task logic ...
        pass
    except Exception as exc:
        if self.request.retries >= self.max_retries:
            # Send to DLQ
            from app.services.dlq_service import DLQService
            from app.schemas.dlq import DLQEntryCreate
            
            dlq_service = DLQService(supabase)
            asyncio.run(dlq_service.add_to_dlq(
                DLQEntryCreate(
                    job_id=job_id,
                    user_id=user_id,
                    task_name=self.name,
                    error_type=type(exc).__name__,
                    error_message=str(exc),
                    retry_count=self.request.retries
                )
            ))
        else:
            # Retry
            raise self.retry(exc=exc, countdown=60)
```

## 📊 Frontend Integration (Next.js)

### Example: Monitoring Dashboard Component

```typescript
// apps/web/src/components/dashboard/MonitoringDashboard.tsx
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';

export function MonitoringDashboard() {
  const { data: dashboard, isLoading } = useQuery({
    queryKey: ['monitoring-dashboard'],
    queryFn: () => api.get('/monitoring/dashboard').then(r => r.data),
    refetchInterval: 10000 // Refresh every 10s
  });

  if (isLoading) return <div>Loading...</div>;

  return (
    <div className="grid grid-cols-3 gap-4">
      {/* System Status */}
      <div className={`card ${dashboard.system_status === 'healthy' ? 'bg-green-100' : 'bg-red-100'}`}>
        <h3>System Status</h3>
        <p className="text-2xl">{dashboard.system_status}</p>
      </div>

      {/* Workers */}
      <div className="card">
        <h3>Workers</h3>
        <p>{dashboard.workers.filter(w => w.status === 'online').length} online</p>
      </div>

      {/* Queue */}
      <div className="card">
        <h3>Queue</h3>
        <p>{dashboard.total_pending} pending</p>
        <p>{dashboard.total_active} active</p>
      </div>

      {/* DLQ */}
      <div className="card">
        <h3>Failed Tasks</h3>
        <p>{dashboard.dlq_count} in DLQ</p>
      </div>
    </div>
  );
}
```

## 🔧 Environment Variables

No additional env vars needed. Uses existing:
- `SUPABASE_URL`
- `SUPABASE_SERVICE_KEY`
- `REDIS_URL`

## 📝 Testing

### Test DLQ Entry Creation
```bash
curl -X POST http://localhost:8000/api/v1/dlq/entries \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "xxx",
    "task_name": "mirror.upload_video",
    "error_type": "FloodWait",
    "error_message": "Too many requests"
  }'
```

### Test Worker Heartbeat
```bash
curl -X POST http://localhost:8000/api/v1/monitoring/workers/worker-123/heartbeat \
  -H "Content-Type: application/json" \
  -d '{
    "worker_id": "worker-123",
    "cpu_percent": 45.2,
    "memory_percent": 62.1,
    "disk_percent": 35.0,
    "status": "online"
  }'
```

## 🎯 Next Steps (Optional Enhancements)

1. **Alerts & Notifications:**
   - Send Discord/Telegram alert when system_status = "critical"
   - Alert when DLQ count > threshold

2. **Auto-retry DLQ:**
   - Scheduled task to auto-retry DLQ entries during off-peak hours

3. **Metrics Export:**
   - Prometheus/Grafana integration for advanced charting

4. **Worker Auto-scaling:**
   - Spin up more workers when queue_length > threshold

## 📚 References

- Migration: `supabase/migrations/20240107000000_add_dlq_and_monitoring.sql`
- Services: `apps/api/app/services/dlq_service.py`, `monitoring_service.py`
- Schemas: `apps/api/app/schemas/dlq.py`, `monitoring.py`
- Worker: `apps/worker/src/utils/worker_monitor.py`

---

**Implementation Date:** February 1, 2026  
**Version:** 1.0.0  
**Status:** ✅ Ready for Integration
