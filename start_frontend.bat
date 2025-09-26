@echo off
echo Starting AI-Powered Study Group Finder Frontend...
cd /d "%~dp0"
.\.venv\Scripts\streamlit.exe run frontend/app.py --server.port 8501
pause
