# Copilot Instructions - Moviestream Bot

## Project Overview

**Moviestream** adalah platform modular untuk auto-download video dari berbagai sumber (YouTube, TikTok, Instagram, Telegram Channels) dan auto-upload ke Telegram Channel target. Mendukung channel mirroring (copy semua video dari Channel A ke Channel B).

### 🏗️ Architecture Vision (Modular Monorepo)

Project ini menggunakan arsitektur **Modular Monorepo** yang memungkinkan penambahan modul baru tanpa merombak sistem:

```
apps/
├── web/              # Dashboard (Control Panel) - Admin UI
├── api/              # Central API Hub - Otak utama semua modul
├── worker/           # Telegram Worker (Pyrogram) - Current
│
# Future Modules (Pluggable):
├── streaming-web/    # Public Streaming Website (untuk user nonton)
├── news-worker/      # News Aggregator Worker
├── gdrive-worker/    # Google Drive Upload Worker
└── [custom-module]/  # Modul lain sesuai kebutuhan
```

**Keunggulan Arsitektur:**
- **API sebagai Hub**: Semua modul (worker, frontend) berkomunikasi via `apps/api`
- **Database Terpusat**: Supabase dipakai bersama semua modul
- **Queue Terpisah**: Setiap worker punya queue Redis sendiri (mirror, download, news, etc.)
- **Pluggable Workers**: Tambah worker baru tanpa mengganggu yang ada

## 🚀 Current Progress (Updated: 2 Feb 2026)

### ✅ Completed
- [x] Project structure setup (monorepo)
- [x] Database schema & migrations (Supabase)
- [x] FastAPI backend with 62+ routes
- [x] Next.js frontend with dashboard
- [x] Pyrogram worker setup
- [x] Celery task queue integration
- [x] Upstash Redis (cloud) integration with SSL
- [x] Dead Letter Queue (DLQ) for failed tasks
- [x] Worker health monitoring system
- [x] Queue metrics tracking
- [x] Anti-ban system (delays, night mode, rest periods)
- [x] Development scripts (start.bat, stop.bat)
- [x] Analytics dashboard with charts (recharts)
- [x] Global loading bar (YouTube-style)
- [x] Network speed monitoring (download/upload Mbps)
- [x] Real-time task progress tracking with ETA
- [x] Bandwidth usage statistics
- [x] Job pause/resume persistence (survives worker restart)
- [x] Smart job resuming (continues from last processed video)

### 🔄 In Progress
- [ ] Frontend monitoring dashboard UI polish
- [ ] WhatsApp/Telegram notification alerts

### 📋 Pending
- [ ] Video download from external URLs (YouTube, TikTok, etc.)
- [ ] Full mirror functionality testing
- [ ] Production deployment

### 🔮 Future Modules (Roadmap)
- [ ] `apps/streaming-web` - Public website untuk streaming video
- [ ] `apps/news-worker` - News aggregator dari berbagai sumber
- [ ] `apps/gdrive-worker` - Upload backup ke Google Drive

## Tech Stack

### Frontend (apps/web/)
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS + shadcn/ui
- **State**: Zustand + TanStack Query
- **Auth**: Supabase Auth (OAuth, Magic Link)
- **Realtime**: Supabase Realtime Subscriptions

### Backend API (apps/api/)
- **Framework**: FastAPI (Python 3.11+)
- **Validation**: Pydantic v2
- **Task Queue**: Celery + Redis
- **Database Client**: Supabase Python SDK

### Worker (apps/worker/)
- **Telegram Client**: Pyrogram 2.0+ (MTProto)
- **Video Download**: yt-dlp
- **Video Processing**: FFmpeg
- **Task Consumer**: Celery

### Database (Supabase)
- **Database**: PostgreSQL (managed by Supabase)
- **Auth**: Supabase Auth
- **Realtime**: Supabase Realtime
- **Storage**: Supabase Storage (optional, for thumbnails)

## Project Structure

```
moviestream/
├── apps/
│   ├── web/                 # Next.js Frontend (Admin Dashboard)
│   │   ├── src/
│   │   │   ├── app/         # App Router pages
│   │   │   ├── components/  # React components
│   │   │   │   ├── ui/      # shadcn/ui components
│   │   │   │   ├── layout/  # Dashboard layout, sidebar
│   │   │   │   ├── mirror/  # Mirror job components
│   │   │   │   ├── monitoring/ # Monitoring dashboard
│   │   │   │   ├── analytics/  # Charts & analytics
│   │   │   │   └── dlq/     # Dead letter queue management
│   │   │   ├── lib/         # Utilities (supabase client, api client)
│   │   │   ├── hooks/       # Custom hooks
│   │   │   ├── store/       # Zustand stores
│   │   │   └── types/       # TypeScript types
│   │   └── package.json
│   │
│   ├── api/                 # FastAPI Backend (Central Hub)
│   │   ├── app/
│   │   │   ├── api/v1/      # API routes (mirror, download, sync, monitoring, dlq)
│   │   │   ├── core/        # Core modules (security, supabase)
│   │   │   ├── schemas/     # Pydantic schemas
│   │   │   ├── services/    # Business logic
│   │   │   └── tasks/       # Celery tasks
│   │   └── requirements.txt
│   │
│   └── worker/              # Telegram Worker (Pyrogram)
│       ├── src/
│       │   ├── services/    # Download/Upload services
│       │   ├── handlers/    # Task handlers
│       │   └── utils/       # Anti-ban, disk manager, etc.
│       └── requirements.txt
│
│   # Future modules (pluggable):
│   # ├── streaming-web/     # Public streaming website
│   # ├── news-worker/       # News aggregator
│   # └── gdrive-worker/     # Google Drive backup
│
├── supabase/
│   └── migrations/          # SQL migrations (7 files)
│
├── scripts/
│   ├── start.bat            # Windows: Start all services
│   ├── stop.bat             # Windows: Stop all services
│   └── dev-commands.ps1     # PowerShell helper functions
│
└── docker/
    └── docker-compose.yml
```

## Key Database Tables (Supabase)

```sql
-- Main tables
profiles          -- User profiles (extends auth.users)
mirror_jobs       -- Mirror job tracking with progress
mirror_history    -- Individual video mirror records
sync_rules        -- Auto-sync configurations
download_logs     -- External URL download history
user_settings     -- Per-user preferences

-- Monitoring tables (NEW)
dead_letter_queue -- Failed tasks for retry/analysis
worker_health     -- Worker CPU/RAM/Disk metrics
queue_metrics     -- Queue length history
```

## API Endpoints Pattern

FastAPI endpoints follow this pattern:
- `POST /api/v1/mirror/start` - Start mirror job
- `GET /api/v1/mirror/status/{job_id}` - Get job status
- `POST /api/v1/mirror/cancel/{job_id}` - Cancel job
- `POST /api/v1/sync/add` - Add sync rule
- `POST /api/v1/download/url` - Download from URL

### Monitoring & DLQ Endpoints (NEW)
- `GET /api/v1/monitoring/dashboard` - Full monitoring dashboard
- `GET /api/v1/monitoring/workers` - List all workers
- `POST /api/v1/monitoring/workers/{id}/heartbeat` - Worker heartbeat
- `GET /api/v1/dlq/entries` - List failed tasks
- `POST /api/v1/dlq/retry` - Retry failed task
- `GET /api/v1/dlq/stats` - DLQ statistics

## Code Style Guidelines

### Python (FastAPI & Worker)
- Use `async/await` for all I/O operations
- Use Pydantic models for request/response validation
- Use `loguru` for logging
- Handle `FloodWait` errors from Pyrogram
- Implement randomized delays (25-45 seconds) between uploads
- Use type hints everywhere

```python
# Example FastAPI endpoint
@router.post("/mirror/start", response_model=MirrorJobResponse)
async def start_mirror(
    request: MirrorStartRequest,
    current_user: User = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
) -> MirrorJobResponse:
    # Implementation
    pass
```

```python
# Example Pyrogram with anti-ban
async def upload_video(client: Client, chat_id: int, video_path: str):
    try:
        await client.send_video(chat_id, video_path)
    except FloodWait as e:
        await asyncio.sleep(e.value)
        await client.send_video(chat_id, video_path)
    
    # Human-like delay
    await asyncio.sleep(random.uniform(25, 45))
```

### TypeScript (Next.js)
- Use TypeScript strict mode
- Use React Server Components where possible
- Use Zustand for client state
- Use TanStack Query for server state
- Use Supabase Realtime for live updates

```typescript
// Example Supabase Realtime subscription
const { data: job } = useQuery({
  queryKey: ['mirror-job', jobId],
  queryFn: () => supabase.from('mirror_jobs').select('*').eq('id', jobId).single()
})

// Realtime subscription
useEffect(() => {
  const channel = supabase
    .channel('mirror-job-updates')
    .on('postgres_changes', 
      { event: 'UPDATE', schema: 'public', table: 'mirror_jobs', filter: `id=eq.${jobId}` },
      (payload) => queryClient.setQueryData(['mirror-job', jobId], payload.new)
    )
    .subscribe()
  
  return () => { supabase.removeChannel(channel) }
}, [jobId])
```

## Important Patterns

### Anti-Ban Strategy (Worker)
- Max 2-5 videos per minute
- Randomized delays: `random.uniform(25, 45)` seconds
- Larger delays for big files (>500MB): 60-90 seconds
- Night mode: pause between 02:00-05:00
- Rest period: 10 minutes every 50 videos
- Handle FloodWait by sleeping for `e.value` seconds

### Progress Tracking
- Worker updates `mirror_jobs.processed_count` in Supabase
- Frontend subscribes to Supabase Realtime for live updates
- Throttle progress updates to every 3 seconds to avoid FloodWait

### Error Handling
- Always wrap Pyrogram calls in try/except for FloodWait
- Log errors to Supabase `mirror_history` with error_message
- Implement retry logic (max 3 retries)

## Environment Variables

### Frontend (.env.local)
```
NEXT_PUBLIC_SUPABASE_URL=
NEXT_PUBLIC_SUPABASE_ANON_KEY=
NEXT_PUBLIC_API_URL=
```

### Backend & Worker (.env)
```
SUPABASE_URL=
SUPABASE_SERVICE_ROLE_KEY=
REDIS_URL=
API_ID=
API_HASH=
SESSION_STRING=
BOT_TOKEN=
```

## Common Tasks

### When creating new API endpoint:
1. Create Pydantic schema in `apps/api/app/schemas/`
2. Create route in `apps/api/app/api/v1/`
3. Add business logic in `apps/api/app/services/`
4. If async task needed, create Celery task in `apps/api/app/tasks/`

### When creating new frontend page:
1. Create page in `apps/web/src/app/[route]/page.tsx`
2. Create components in `apps/web/src/components/`
3. Add API calls using TanStack Query
4. Add Realtime subscriptions if needed

### When adding Telegram functionality:
1. Add handler in `apps/worker/src/handlers/`
2. Add service logic in `apps/worker/src/services/`
3. Implement anti-ban delays
4. Update progress to Supabase

## References
- PRD: `docs/PRD.md` (full specification)
- Running Guide: `docs/RUNNING_GUIDE.md` (how to run all services)
- Monitoring Guide: `docs/MONITORING_DLQ_GUIDE.md` (DLQ & monitoring docs)
- Pyrogram Docs: https://docs.pyrogram.org/
- Supabase Docs: https://supabase.com/docs
- FastAPI Docs: https://fastapi.tiangolo.com/
- Next.js Docs: https://nextjs.org/docs

## Quick Start (Development)

### Windows (dengan Upstash Redis Cloud)
```powershell
# Double-click untuk start semua services:
F:\Project\Moviestream\scripts\start.bat

# Atau manual:
# Terminal 1: API
cd F:\Project\Moviestream\apps\api
py -m uvicorn app.main:app --reload --port 8000

# Terminal 2: Celery
cd F:\Project\Moviestream\apps\api
py -m celery -A app.tasks.celery_app worker -l info -P solo

# Terminal 3: Worker
cd F:\Project\Moviestream\apps\worker
py -m src.main

# Terminal 4: Frontend
cd F:\Project\Moviestream\apps\web
npm run dev
```

### URLs
- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
