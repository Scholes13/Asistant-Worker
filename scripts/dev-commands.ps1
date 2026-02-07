# Moviestream - Quick Start Scripts for PowerShell
# Save this file and run commands from F:\Project\Moviestream

# ============================================
# INDIVIDUAL SERVICES
# ============================================

# 1. Start Redis (Docker)
function Start-Redis {
    Write-Host "Starting Redis..." -ForegroundColor Cyan
    docker run -d -p 6379:6379 --name redis redis:7-alpine 2>$null
    if ($LASTEXITCODE -ne 0) {
        docker start redis
    }
    Write-Host "Redis started on port 6379" -ForegroundColor Green
}

# 2. Start API Server
function Start-API {
    Write-Host "Starting API Server..." -ForegroundColor Cyan
    Set-Location F:\Project\Moviestream\apps\api
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
}

# 3. Start Celery Worker
function Start-Celery {
    Write-Host "Starting Celery Worker..." -ForegroundColor Cyan
    Set-Location F:\Project\Moviestream\apps\api
    celery -A app.tasks.celery_app worker --loglevel=info -Q mirror,download -P solo
}

# 4. Start Pyrogram Worker
function Start-Worker {
    Write-Host "Starting Pyrogram Worker..." -ForegroundColor Cyan
    Set-Location F:\Project\Moviestream\apps\worker
    py -m src.main
}

# 5. Start Frontend
function Start-Frontend {
    Write-Host "Starting Frontend..." -ForegroundColor Cyan
    Set-Location F:\Project\Moviestream\apps\web
    npm run dev
}

# ============================================
# UTILITY COMMANDS
# ============================================

# Check all services status
function Check-Status {
    Write-Host "`n=== Moviestream Services Status ===" -ForegroundColor Yellow
    
    # Redis
    Write-Host "`nRedis: " -NoNewline
    try {
        $redis = redis-cli ping 2>$null
        if ($redis -eq "PONG") {
            Write-Host "Running" -ForegroundColor Green
        } else {
            Write-Host "Not Running" -ForegroundColor Red
        }
    } catch {
        Write-Host "Not Running" -ForegroundColor Red
    }
    
    # API
    Write-Host "API: " -NoNewline
    try {
        $api = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/monitoring/health" -TimeoutSec 2
        Write-Host "Running ($($api.status))" -ForegroundColor Green
    } catch {
        Write-Host "Not Running" -ForegroundColor Red
    }
    
    # Frontend
    Write-Host "Frontend: " -NoNewline
    try {
        $web = Invoke-WebRequest -Uri "http://localhost:3000" -TimeoutSec 2
        Write-Host "Running" -ForegroundColor Green
    } catch {
        Write-Host "Not Running" -ForegroundColor Red
    }
    
    Write-Host ""
}

# Install all dependencies
function Install-Dependencies {
    Write-Host "Installing all dependencies..." -ForegroundColor Cyan
    
    # API
    Write-Host "`n[API] Installing Python packages..." -ForegroundColor Yellow
    Set-Location F:\Project\Moviestream\apps\api
    pip install -r requirements.txt
    
    # Worker
    Write-Host "`n[Worker] Installing Python packages..." -ForegroundColor Yellow
    Set-Location F:\Project\Moviestream\apps\worker
    pip install -r requirements.txt
    
    # Frontend
    Write-Host "`n[Frontend] Installing npm packages..." -ForegroundColor Yellow
    Set-Location F:\Project\Moviestream\apps\web
    npm install
    
    Write-Host "`nAll dependencies installed!" -ForegroundColor Green
    Set-Location F:\Project\Moviestream
}

# ============================================
# DOCKER COMMANDS
# ============================================

function Start-Docker-All {
    Write-Host "Starting all services with Docker..." -ForegroundColor Cyan
    Set-Location F:\Project\Moviestream\docker
    docker-compose up -d
    Write-Host "All services started!" -ForegroundColor Green
}

function Stop-Docker-All {
    Write-Host "Stopping all Docker services..." -ForegroundColor Cyan
    Set-Location F:\Project\Moviestream\docker
    docker-compose down
    Write-Host "All services stopped!" -ForegroundColor Green
}

function Show-Docker-Logs {
    Set-Location F:\Project\Moviestream\docker
    docker-compose logs -f
}

# ============================================
# HELP
# ============================================

function Show-Help {
    Write-Host @"

===========================================
  MOVIESTREAM - Quick Commands
===========================================

INDIVIDUAL SERVICES:
  Start-Redis      - Start Redis server (Docker)
  Start-API        - Start FastAPI backend (port 8000)
  Start-Celery     - Start Celery task worker
  Start-Worker     - Start Pyrogram worker
  Start-Frontend   - Start Next.js frontend (port 3000)

UTILITIES:
  Check-Status          - Check all services status
  Install-Dependencies  - Install all dependencies

DOCKER:
  Start-Docker-All  - Start all with docker-compose
  Stop-Docker-All   - Stop all Docker services
  Show-Docker-Logs  - View Docker logs

QUICK START (5 terminals):
  Terminal 1: Start-Redis
  Terminal 2: Start-API
  Terminal 3: Start-Celery
  Terminal 4: Start-Worker (optional)
  Terminal 5: Start-Frontend

===========================================
"@ -ForegroundColor Cyan
}

# Show help on load
Write-Host "`nMoviestream scripts loaded! Type 'Show-Help' for commands." -ForegroundColor Green
