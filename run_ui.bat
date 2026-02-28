@echo off
REM XMusic UI Startup Script for Windows

echo.
echo ====================================
echo   XMusic - Dance to Music Generator
echo ====================================
echo.

REM Check if virtual environment exists
if not exist "virt\Scripts\activate.bat" (
    echo Error: Virtual environment not found!
    echo Please ensure virt\ folder exists
    pause
    exit /b 1
)

REM Activate virtual environment
call virt\Scripts\activate.bat
if errorlevel 1 (
    echo Error: Failed to activate virtual environment
    pause
    exit /b 1
)

echo.
echo Checking Flask installation...
pip show Flask >nul 2>&1
if errorlevel 1 (
    echo Flask not found. Installing dependencies...
    pip install -r requirements_ui.txt
    if errorlevel 1 (
        echo Error: Failed to install dependencies
        pause
        exit /b 1
    )
)

echo.
echo Starting XMusic UI Server...
echo.
echo ====================================
echo   Server running at:
echo   http://localhost:5000
echo ====================================
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py

pause
