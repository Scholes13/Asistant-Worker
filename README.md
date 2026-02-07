# Moviestream 🎬

A **modular monorepo platform** for auto-downloading videos from various sources (YouTube, TikTok, Instagram, Telegram Channels) and auto-uploading to Telegram Channel target. Supports full channel mirroring with extensible architecture for future modules.

## 🏗️ Architecture

```
apps/
├── web/              # Dashboard (Control Panel) - Admin UI
├── api/              # Central API Hub - Brain of all modules
├── worker/           # Telegram Worker (Pyrogram) - Current
│
# Future Modules (Pluggable):
├── streaming-web/    # Public Streaming Website
├── news-worker/      # News Aggregator Worker
└── gdrive-worker/    # Google Drive Upload Worker
```

**Design Principles:**
- **API as Hub**: All modules communicate via `apps/api`
- **Shared Database**: Supabase used by all modules
- **Separate Queues**: Each worker has its own Redis queue
- **Pluggable Workers**: Add new workers without disrupting existing ones

## Features

- 📥 **External Downloads**: Download videos from YouTube, TikTok, Instagram, Twitter
- 🔄 **Channel Mirroring**: Copy all videos from one Telegram channel to another
- 🤖 **Auto-Sync**: Real-time sync between channel pairs
- 📊 **Progress Tracking**: Live progress updates via Supabase Realtime
- 🛡️ **Anti-Ban Protection**: Smart delays and rate limiting
- 📈 **Analytics Dashboard**: Charts and statistics (recharts)
- 🔍 **Monitoring**: Worker health, queue metrics, DLQ management
- ⚡ **Global Loading Bar**: YouTube-style navigation feedback

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Next.js 14, TypeScript, Tailwind CSS, shadcn/ui |
| Backend API | FastAPI, Pydantic v2, Celery |
| Worker | Pyrogram 2.0, yt-dlp, FFmpeg |
| Database | Supabase (PostgreSQL) |
| Queue | Redis (Upstash Cloud) |
| Auth | Supabase Auth |

## Project Structure

```
moviestream/
├── apps/
│   ├── web/           # Next.js Frontend (Admin Dashboard)
│   │   └── src/
│   │       ├── app/           # App Router pages
│   │       ├── components/    # UI components (monitoring, analytics, dlq)
│   │       ├── lib/           # API client, utils
│   │       └── hooks/         # Custom React hooks
│   ├── api/           # FastAPI Backend (Central Hub)
│   │   └── app/
│   │       ├── api/v1/        # REST endpoints
│   │       ├── schemas/       # Pydantic models
│   │       ├── services/      # Business logic
│   │       └── tasks/         # Celery tasks
│   └── worker/        # Pyrogram Worker
│       └── src/
│           ├── services/      # Download/upload logic
│           └── utils/         # Anti-ban, disk manager
├── supabase/
│   └── migrations/    # Database migrations (7 files)
├── scripts/           # Dev scripts (start.bat, stop.bat)
├── docker/
│   └── docker-compose.yml
└── docs/
    └── PRD.md
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Redis
- Supabase account
- Telegram API credentials (from https://my.telegram.org)

### 1. Setup Supabase

1. Create a new Supabase project
2. Run the migration in `supabase/migrations/`
3. Copy your project URL and keys

### 2. Setup Backend

```bash
cd apps/api
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt

# Copy and edit environment variables
cp .env.example .env

# Run the API
uvicorn app.main:app --reload
```

### 3. Setup Worker

```bash
cd apps/worker
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Copy and edit environment variables
cp .env.example .env

# Generate Telegram session string (first time only)
python -m src.telegram_client

# Run the worker
python -m src.main
```

### 4. Setup Frontend

```bash
cd apps/web
npm install
cp .env.example .env.local
npm run dev
```

### Using Docker

```bash
cd docker
cp .env.example .env
# Edit .env with your credentials
docker-compose up -d
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/mirror/start` | POST | Start mirror job |
| `/api/v1/mirror/status/{id}` | GET | Get job status |
| `/api/v1/mirror/cancel/{id}` | POST | Cancel job |
| `/api/v1/download/url` | POST | Download from URL |
| `/api/v1/sync/add` | POST | Add sync rule |
| `/api/v1/stats/overview` | GET | Get statistics |
| `/api/v1/monitoring/dashboard` | GET | Full monitoring dashboard |
| `/api/v1/monitoring/workers` | GET | List all workers |
| `/api/v1/dlq/entries` | GET | List failed tasks |
| `/api/v1/dlq/retry` | POST | Retry failed task |

## Anti-Ban Features

The worker implements multiple anti-ban measures:

- **Random delays**: 25-45 seconds between uploads
- **Large file delays**: 60-90 seconds for files >500MB
- **Night mode**: Pause operations during 02:00-05:00
- **Rest periods**: 10 minute break every 50 videos
- **FloodWait handling**: Automatic retry with backoff

## Environment Variables

### API (.env)
```
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_SERVICE_KEY=xxx
REDIS_URL=redis://localhost:6379/0
```

### Worker (.env)
```
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_SERVICE_KEY=xxx
REDIS_URL=redis://localhost:6379/0
API_ID=12345678
API_HASH=xxx
SESSION_STRING=xxx
```

## License

MIT
