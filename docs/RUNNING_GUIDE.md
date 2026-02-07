# 🚀 Moviestream - Complete Running Guide

Panduan lengkap untuk menjalankan semua komponen Moviestream: Frontend, Backend API, Worker, dan services pendukung.

---

## 📋 Prerequisites

### Required Software
- **Node.js** >= 18.x (untuk Frontend)
- **Python** >= 3.11 (untuk Backend & Worker)
- **Redis** >= 7.x (untuk Queue)
- **FFmpeg** (untuk video processing)
- **Git** (untuk version control)

### Accounts & Keys
- **Supabase** account dengan project (untuk Database & Auth)
- **Telegram API** credentials (`API_ID` & `API_HASH` dari https://my.telegram.org)

---

## 📁 Project Structure

```
Moviestream/
├── apps/
│   ├── web/        # Next.js Frontend (Port 3000)
│   ├── api/        # FastAPI Backend (Port 8000)
│   └── worker/     # Pyrogram Worker (Background)
├── docker/         # Docker configurations
├── supabase/       # Database migrations
└── docs/           # Documentation
```

---

## ⚙️ Environment Setup

### 1. Clone & Navigate
```powershell
cd F:\Project\Moviestream
```

### 2. Create Environment Files

#### Backend API (`apps/api/.env`)
```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIs...

# Redis
REDIS_URL=redis://localhost:6379/0

# App
DEBUG=true
SECRET_KEY=your-secret-key-change-in-production

# Optional: Telegram (jika API perlu akses langsung)
API_ID=12345678
API_HASH=abcdef1234567890
```

#### Worker (`apps/worker/.env`)
```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=eyJhbGciOiJIUzI1NiIs...

# Redis
REDIS_URL=redis://localhost:6379/0

# Telegram API (WAJIB)
API_ID=12345678
API_HASH=abcdef1234567890abcdef1234567890

# Session - pilih salah satu:
SESSION_STRING=BQC7...  # Recommended: gunakan session string
# PHONE_NUMBER=+62812xxx  # Atau gunakan phone number

# Worker Settings
TEMP_DIR=F:/Project/Moviestream/temp
MAX_FILE_SIZE_MB=2000

# Anti-ban Settings
MIN_DELAY_SECONDS=25
MAX_DELAY_SECONDS=45
NIGHT_MODE_ENABLED=true
```

#### Frontend (`apps/web/.env.local`)
```env
# Supabase (Public keys)
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIs...

# API URL
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 🗄️ Database Setup

### Run Supabase Migrations
```powershell
# Option 1: Using Supabase CLI
cd F:\Project\Moviestream
supabase db push

# Option 2: Manual - Copy SQL dari folder migrations ke Supabase Dashboard
# File: supabase/migrations/*.sql
```

---

## 🏃 Running Services

### Option A: Run Individually (Development)

#### Terminal 1: Redis Server
```powershell
# Jika Redis terinstall di Windows
redis-server

# Atau menggunakan Docker
docker run -d -p 6379:6379 --name redis redis:7-alpine
```

#### Terminal 2: Backend API
```powershell
cd F:\Project\Moviestream\apps\api

# Install dependencies (sekali saja)
pip install -r requirements.txt

# Run API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

✅ API akan berjalan di: `http://localhost:8000`  
📖 Swagger Docs: `http://localhost:8000/docs`

#### Terminal 3: Celery Worker (Task Queue)
```powershell
cd F:\Project\Moviestream\apps\api

# Run Celery worker
celery -A app.tasks.celery_app worker --loglevel=info -Q mirror,download -P solo
```

> **Note Windows:** Gunakan `-P solo` karena Windows tidak support prefork

#### Terminal 4: Pyrogram Worker (Telegram Operations)
```powershell
cd F:\Project\Moviestream\apps\worker

# Install dependencies (sekali saja)
pip install -r requirements.txt

# Run worker
python -m src.main
```

#### Terminal 5: Frontend
```powershell
cd F:\Project\Moviestream\apps\web

# Install dependencies (sekali saja)
npm install

# Run development server
npm run dev
```

✅ Frontend akan berjalan di: `http://localhost:3000`

---

### Option B: Run All with Docker Compose (Production-like)

```powershell
cd F:\Project\Moviestream\docker

# Create .env file di folder docker
# Copy semua environment variables ke docker/.env

# Build & Run semua services
docker-compose up -d

# Lihat logs
docker-compose logs -f

# Stop semua services
docker-compose down
```

---

## 🧪 Verification & Testing

### 1. Check API Health
```powershell
curl http://localhost:8000/api/v1/monitoring/health
```

Expected response:
```json
{"status": "healthy", "service": "moviestream-api"}
```

### 2. Check API Docs
Buka browser: `http://localhost:8000/docs`

### 3. Check Frontend
Buka browser: `http://localhost:3000`

### 4. Check Redis Connection
```powershell
redis-cli ping
# Response: PONG
```

### 5. Test Worker Health (setelah worker running)
```powershell
curl http://localhost:8000/api/v1/monitoring/workers
```

---

## 📊 Quick Commands Reference

### API Commands
```powershell
cd F:\Project\Moviestream\apps\api

# Run API
uvicorn app.main:app --reload --port 8000

# Run Celery Worker
celery -A app.tasks.celery_app worker -l info -Q mirror,download -P solo

# Run Celery Beat (Scheduled tasks)
celery -A app.tasks.celery_app beat -l info

# Check installed packages
pip list

# Run tests
pytest
```

### Worker Commands
```powershell
cd F:\Project\Moviestream\apps\worker

# Run worker
python -m src.main

# Generate new session string
python generate_session.py

# Check Telegram connection
python -c "from src.telegram_client import get_client; import asyncio; asyncio.run(get_client())"
```

### Frontend Commands
```powershell
cd F:\Project\Moviestream\apps\web

# Development
npm run dev

# Build production
npm run build

# Start production
npm start

# Lint check
npm run lint
```

### Docker Commands
```powershell
cd F:\Project\Moviestream\docker

# Start all
docker-compose up -d

# Stop all
docker-compose down

# View logs (all)
docker-compose logs -f

# View logs (specific service)
docker-compose logs -f api
docker-compose logs -f worker

# Rebuild after code changes
docker-compose up -d --build

# Remove everything (including volumes)
docker-compose down -v
```

---

## 🔧 Troubleshooting

### Error: Redis connection refused
```powershell
# Check if Redis is running
redis-cli ping

# Start Redis (Docker)
docker start redis
# atau
docker run -d -p 6379:6379 --name redis redis:7-alpine
```

### Error: Supabase connection failed
- Pastikan `SUPABASE_URL` dan `SUPABASE_SERVICE_ROLE_KEY` benar
- Check di Supabase Dashboard: Settings > API

### Error: Telegram FloodWait
- Worker akan otomatis wait sesuai durasi yang diminta
- Jangan jalankan multiple workers dengan session yang sama

### Error: Module not found (Python)
```powershell
# Reinstall dependencies
pip install -r requirements.txt

# Atau install specific package
pip install <package_name>
```

### Error: Port already in use
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process by PID
taskkill /PID <PID> /F
```

### Frontend: API connection failed
- Pastikan API running di port 8000
- Check CORS settings di API
- Pastikan `NEXT_PUBLIC_API_URL` correct di `.env.local`

---

## 📝 Development Workflow

### Daily Development
1. Start Redis (jika belum running)
2. Start API: `uvicorn app.main:app --reload --port 8000`
3. Start Celery: `celery -A app.tasks.celery_app worker -l info -P solo`
4. Start Worker: `python -m src.main` (opsional, jika perlu Telegram)
5. Start Frontend: `npm run dev`

### Before Commit
```powershell
# API: Check for errors
cd apps/api
python -c "from app.main import app; print('OK')"

# Frontend: Lint check
cd apps/web
npm run lint
```

---

## 🌐 Ports Summary

| Service | Port | URL |
|---------|------|-----|
| Frontend (Next.js) | 3000 | http://localhost:3000 |
| Backend API (FastAPI) | 8000 | http://localhost:8000 |
| API Documentation | 8000 | http://localhost:8000/docs |
| Redis | 6379 | redis://localhost:6379 |

---

## 📚 Additional Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Next.js Docs](https://nextjs.org/docs)
- [Pyrogram Docs](https://docs.pyrogram.org/)
- [Supabase Docs](https://supabase.com/docs)
- [Celery Docs](https://docs.celeryq.dev/)

---

**Last Updated:** February 1, 2026  
**Version:** 1.0.0
