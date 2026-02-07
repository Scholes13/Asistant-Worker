@echo off
chcp 65001 >nul
title ▄▀ MOVIESTREAM ▀▄ Terminator
color 0C
mode con: cols=65 lines=28

echo.
echo  ████████╗███████╗██████╗ ███╗   ███╗██╗███╗   ██╗ █████╗ ████████╗███████╗
echo  ╚══██╔══╝██╔════╝██╔══██╗████╗ ████║██║████╗  ██║██╔══██╗╚══██╔══╝██╔════╝
echo     ██║   █████╗  ██████╔╝██╔████╔██║██║██╔██╗ ██║███████║   ██║   █████╗  
echo     ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║██║╚██╗██║██╔══██║   ██║   ██╔══╝  
echo     ██║   ███████╗██║  ██║██║ ╚═╝ ██║██║██║ ╚████║██║  ██║   ██║   ███████╗
echo     ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝   ╚═╝   ╚══════╝
echo.
echo  ╔═════════════════════════════════════════════════════════╗
echo  ║        MOVIESTREAM - KILLING ALL PROCESSES              ║
echo  ╚═════════════════════════════════════════════════════════╝
echo.

echo  [!] Killing processes on port 8000 (API)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 2^>nul') do (
    taskkill /PID %%a /F >nul 2>&1
)
timeout /t 1 /nobreak > nul

echo  [!] Killing processes on port 3000 (Frontend)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :3000 2^>nul') do (
    taskkill /PID %%a /F >nul 2>&1
)
timeout /t 1 /nobreak > nul

echo  [!] Killing Python processes...
taskkill /IM "python.exe" /F >nul 2>&1
taskkill /IM "py.exe" /F >nul 2>&1
timeout /t 1 /nobreak > nul

echo  [!] Killing Node processes...
taskkill /IM "node.exe" /F >nul 2>&1
timeout /t 1 /nobreak > nul

echo  [!] Killing Celery processes...
taskkill /IM "celery.exe" /F >nul 2>&1
timeout /t 1 /nobreak > nul

echo  [!] Closing all CMD windows with MOVIESTREAM title...
taskkill /FI "WINDOWTITLE eq MOVIESTREAM*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Administrator: *MOVIESTREAM*" /F >nul 2>&1
timeout /t 1 /nobreak > nul

echo.
echo  ╔═════════════════════════════════════════════════════════╗
echo  ║              ✗ ALL PROCESSES TERMINATED                 ║
echo  ╚═════════════════════════════════════════════════════════╝
echo.
echo  Window will close in 3 seconds...
timeout /t 3 /nobreak > nul
exit
