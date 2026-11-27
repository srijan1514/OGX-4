@echo off
setlocal enabledelayedexpansion
title VYRO-X Platform Launcher

echo =====================================================================
echo Starting VYRO-X Platform Services (Ports 8000, 8001, 8002, 5173)
echo Human Intelligence. Agent Evolution. • Work with AI. Stay in Control.
echo =====================================================================

set "PYTHONPATH=%~dp0;%PYTHONPATH%"
cd /d "%~dp0"

if exist "%APPDATA%\fnm\node-versions\v26.13.0\installation\node.exe" (
    set "PATH=%APPDATA%\fnm\node-versions\v26.13.0\installation;!PATH!"
)
if exist "%APPDATA%\fnm\aliases\default\node.exe" (
    set "PATH=%APPDATA%\fnm\aliases\default;!PATH!"
)

python run_servers.py
