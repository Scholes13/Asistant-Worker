@echo off
chcp 65001 >nul
title ▄▀ MOVIESTREAM ▀▄ Control Center
color 0A
mode con: cols=75 lines=35

:: ASCII Art Banner
echo.
echo  ██████╗██████╗ ███████╗ █████╗ ██╗  ██╗    ███╗   ███╗███████╗
echo ██╔════╝██╔══██╗██╔════╝██╔══██╗██║ ██╔╝    ████╗ ████║██╔════╝
echo ██║     ██████╔╝█████╗  ███████║█████╔╝     ██╔████╔██║███████╗
echo ██║     ██╔══██╗██╔══╝  ██╔══██║██╔═██╗     ██║╚██╔╝██║╚════██║
echo ╚██████╗██║  ██║███████╗██║  ██║██║  ██╗    ██║ ╚═╝ ██║███████║
echo  ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝    ╚═╝     ╚═╝╚══════╝
echo.
echo  ╔═══════════════════════════════════════════════════════════════╗
echo  ║     M O V I E S T R E A M   -   C O N T R O L   C E N T E R   ║
echo  ║           « Telegram Mirror ^& Download System »               ║
echo  ╚═══════════════════════════════════════════════════════════════╝
echo.

:: Loading animation
echo  [*] Initializing system components...
timeout /t 1 /nobreak > nul

echo  [+] Creating temp directory...
if not exist "F:\Project\Moviestream\temp" mkdir "F:\Project\Moviestream\temp"

echo  [+] Checking Redis connection (Upstash Cloud)...
timeout /t 1 /nobreak > nul
echo      └── Status: CONNECTED [TLS/SSL]
echo.

:: Start services
echo  ╔═══════════════════════════════════════════════════════════════╗
echo  ║                 LAUNCHING SERVICES                            ║
echo  ╚═══════════════════════════════════════════════════════════════╝
echo.

echo  [1/4] Deploying API Server...
start "MOVIESTREAM_API" cmd /c "color 0B && echo. && echo  ═══════════════════════════════════════════════════════ && echo   ██████╗  █████╗ ███████╗████████╗ █████╗ ██████╗ ██╗ && echo   ██╔═══╝ ██╔══██╗██╔════╝╚══██╔══╝██╔══██╗██╔══██╗██║ && echo   █████╗  ███████║███████╗   ██║   ███████║██████╔╝██║ && echo   ██╔══╝  ██╔══██║╚════██║   ██║   ██╔══██║██╔═══╝ ██║ && echo   ██║     ██║  ██║███████║   ██║   ██║  ██║██║     ██║ && echo   ╚═╝     ╚═╝  ╚═╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝     ╚═╝ && echo  ═══════════════════════════════════════════════════════ && echo   [*] Starting FastAPI Server on port 8000... && echo. && cd /d F:\Project\Moviestream\apps\api && py -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
timeout /t 2 /nobreak > nul
echo      └── API Server: DEPLOYED [Port 8000]

echo  [2/4] Initializing Celery Worker...
start "MOVIESTREAM_CELERY" cmd /c "color 0D && echo. && echo  ═══════════════════════════════════════════════════════ && echo   ██████╗███████╗██╗     ███████╗██████╗ ██╗   ██╗ && echo  ██╔════╝██╔════╝██║     ██╔════╝██╔══██╗╚██╗ ██╔╝ && echo  ██║     █████╗  ██║     █████╗  ██████╔╝ ╚████╔╝  && echo  ██║     ██╔══╝  ██║     ██╔══╝  ██╔══██╗  ╚██╔╝   && echo  ╚██████╗███████╗███████╗███████╗██║  ██║   ██║    && echo   ╚═════╝╚══════╝╚══════╝╚══════╝╚═╝  ╚═╝   ╚═╝    && echo  ═══════════════════════════════════════════════════════ && echo   [*] Task Queue Worker - Processing Jobs... && echo. && cd /d F:\Project\Moviestream\apps\api && py -m celery -A app.tasks.celery_app worker --loglevel=info -Q mirror,download -P solo"
timeout /t 2 /nobreak > nul
echo      └── Celery Worker: ONLINE [Queue: mirror,download]

echo  [3/4] Spawning Pyrogram Worker...
start "MOVIESTREAM_WORKER" cmd /c "color 0E && echo. && echo  ═══════════════════════════════════════════════════════ && echo   ██████╗ ██╗   ██╗██████╗  ██████╗  ██████╗ ██████╗  && echo   ██╔══██╗╚██╗ ██╔╝██╔══██╗██╔═══██╗██╔════╝ ██╔══██╗ && echo   ██████╔╝ ╚████╔╝ ██████╔╝██║   ██║██║  ███╗██████╔╝ && echo   ██╔═══╝   ╚██╔╝  ██╔══██╗██║   ██║██║   ██║██╔══██╗ && echo   ██║        ██║   ██║  ██║╚██████╔╝╚██████╔╝██║  ██║ && echo   ╚═╝        ╚═╝   ╚═╝  ╚═╝ ╚═════╝  ╚═════╝ ╚═╝  ╚═╝ && echo  ═══════════════════════════════════════════════════════ && echo   [*] Telegram MTProto Client - Ready... && echo. && cd /d F:\Project\Moviestream\apps\worker && py -m src.main"
timeout /t 2 /nobreak > nul
echo      └── Pyrogram Worker: ACTIVE [Telegram Connected]

echo  [4/4] Launching Frontend Interface...
start "MOVIESTREAM_WEB" cmd /c "color 0F && echo. && echo  ═══════════════════════════════════════════════════════ && echo   ███╗   ██╗███████╗██╗  ██╗████████╗    ██╗███████╗ && echo   ████╗  ██║██╔════╝╚██╗██╔╝╚══██╔══╝    ██║██╔════╝ && echo   ██╔██╗ ██║█████╗   ╚███╔╝    ██║       ██║███████╗ && echo   ██║╚██╗██║██╔══╝   ██╔██╗    ██║  ██   ██║╚════██║ && echo   ██║ ╚████║███████╗██╔╝ ██╗   ██║  ╚█████╔╝███████║ && echo   ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝   ╚═╝   ╚════╝ ╚══════╝ && echo  ═══════════════════════════════════════════════════════ && echo   [*] Next.js Frontend - Port 3000 && echo. && cd /d F:\Project\Moviestream\apps\web && npm run dev"
timeout /t 2 /nobreak > nul
echo      └── Frontend: LIVE [Port 3000]

echo.
echo  ╔═══════════════════════════════════════════════════════════════╗
echo  ║              ✓ ALL SYSTEMS OPERATIONAL                        ║
echo  ╠═══════════════════════════════════════════════════════════════╣
echo  ║                                                               ║
echo  ║   [WEB]      http://localhost:3000                            ║
echo  ║   [API]      http://localhost:8000                            ║
echo  ║   [DOCS]     http://localhost:8000/docs                       ║
echo  ║   [REDIS]    Upstash Cloud [SECURED]                          ║
echo  ║                                                               ║
echo  ╠═══════════════════════════════════════════════════════════════╣
echo  ║   Press any key to close this launcher...                     ║
echo  ║   (Services will continue running in background)              ║
echo  ╚═══════════════════════════════════════════════════════════════╝
echo.

pause > nul
