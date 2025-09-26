@echo off
echo Starting AI-Powered Study Group Finder Backend...
cd /d "%~dp0"
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
pause
