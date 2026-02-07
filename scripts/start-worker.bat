@echo off
chcp 65001 >nul
title MOVIESTREAM_WORKER
color 0E
mode con: cols=70 lines=30

echo.
echo  ██████╗ ██╗   ██╗██████╗  ██████╗  ██████╗ ██████╗  █████╗ ███╗   ███╗
echo  ██╔══██╗╚██╗ ██╔╝██╔══██╗██╔═══██╗██╔════╝ ██╔══██╗██╔══██╗████╗ ████║
echo  ██████╔╝ ╚████╔╝ ██████╔╝██║   ██║██║  ███╗██████╔╝███████║██╔████╔██║
echo  ██╔═══╝   ╚██╔╝  ██╔══██╗██║   ██║██║   ██║██╔══██╗██╔══██║██║╚██╔╝██║
echo  ██║        ██║   ██║  ██║╚██████╔╝╚██████╔╝██║  ██║██║  ██║██║ ╚═╝ ██║
echo  ╚═╝        ╚═╝   ╚═╝  ╚═╝ ╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝
echo.
echo  ╔════════════════════════════════════════════════════════════════════╗
echo  ║     TELEGRAM MTPROTO WORKER - MIRROR ^& DOWNLOAD ENGINE            ║
echo  ╚════════════════════════════════════════════════════════════════════╝
echo.
echo  [*] Initializing Pyrogram client...
echo  [*] Connecting to Telegram servers...
echo.

cd /d F:\Project\Moviestream\apps\worker
py -m src.main

pause
