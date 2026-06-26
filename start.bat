@echo off
chcp 65001 >nul
echo ========================================
echo   Fund Quant Dashboard
echo   Path: D:\fund-quant-dashboard
echo ========================================
echo.

cd /d D:\fund-quant-dashboard\backend

if not exist venv\Scripts\python.exe (
    echo [1/4] Creating Python venv...
    py -3.11 -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create venv. Install Python 3.11 first.
        pause
        exit /b 1
    )
)

echo [2/4] Installing backend deps...
D:\fund-quant-dashboard\backend\venv\Scripts\pip.exe install -r requirements.txt -q
if errorlevel 1 (
    echo ERROR: pip install failed.
    pause
    exit /b 1
)

echo [3/4] Starting backend on http://127.0.0.1:8000 ...
start "FundQuant-Backend" cmd /k "cd /d D:\fund-quant-dashboard\backend && D:\fund-quant-dashboard\backend\venv\Scripts\python.exe run.py"

cd /d D:\fund-quant-dashboard\frontend

if not exist node_modules (
    echo [4/4] Installing frontend deps...
    call npm install
) else (
    echo [4/4] Frontend deps ready
)

timeout /t 3 /nobreak >nul
echo Starting frontend on http://127.0.0.1:5173 ...
start "FundQuant-Frontend" cmd /k "cd /d D:\fund-quant-dashboard\frontend && npm run dev"

echo.
echo Backend: http://127.0.0.1:8000
echo API Docs: http://127.0.0.1:8000/docs
echo Frontend: http://127.0.0.1:5173
echo.
pause
