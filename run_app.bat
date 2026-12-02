@echo off
chcp 65001 > nul
title Receipt Scanner Desktop
cd /d "%~dp0"

echo Launching Receipt Scanner Desktop (YOLO + PySide6)...
if exist ".venv\Scripts\pythonw.exe" (
    start "" ".venv\Scripts\pythonw.exe" main.py
) else if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" main.py
) else (
    python main.py
)
