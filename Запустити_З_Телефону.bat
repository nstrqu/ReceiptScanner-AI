@echo off
chcp 65001 > nul
title Мобільний сканер чеків (Wi-Fi)
cd /d "%~dp0"

echo ==========================================================
echo    Запуск мобільного сервера для підключення з телефону
echo ==========================================================
echo.
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" web_main.py
) else (
    python web_main.py
)
pause
