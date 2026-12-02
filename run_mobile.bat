@echo off
chcp 65001 > nul
title Receipt Scanner Mobile Server
cd /d "%~dp0"

echo =======================================================
echo    Launching Mobile Server for Smartphones (Wi-Fi)
echo =======================================================
echo.
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" web_main.py
) else (
    python web_main.py
)
pause
