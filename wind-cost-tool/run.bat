@echo off
cd /d "%~dp0"
echo Starting Wind Cost Estimator...
echo.

REM Activate virtual environment if it exists
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
)

echo Starting FastAPI backend...
start "FastAPI Backend" cmd /k "uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"

REM Wait a few seconds for the backend to start
timeout /t 3 /nobreak > nul

echo Starting Streamlit frontend...
start "Streamlit Frontend" cmd /k "streamlit run frontend/app.py --server.port 8501"

echo.
echo Both services are starting.
echo  - Backend API:  http://localhost:8000/docs
echo  - Frontend UI:  http://localhost:8501
echo.
echo Close both command windows to stop the services.
