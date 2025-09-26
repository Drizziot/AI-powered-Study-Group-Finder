@echo off
echo Starting AI-Powered Study Group Finder...
echo.
echo This will start both the backend and frontend.
echo Backend will run on http://127.0.0.1:8000
echo Frontend will run on http://localhost:8501
echo.
echo Press any key to continue...
pause >nul

echo Starting backend...
start "Backend" cmd /k "cd /d "%~dp0" && .\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000"

echo Waiting 3 seconds for backend to start...
timeout /t 3 /nobreak >nul

echo Starting frontend...
start "Frontend" cmd /k "cd /d "%~dp0" && .\.venv\Scripts\streamlit.exe run frontend/app.py --server.port 8501"

echo.
echo Both services are starting...
echo Backend: http://127.0.0.1:8000
echo Frontend: http://localhost:8501
echo.
echo Press any key to exit...
pause >nul
