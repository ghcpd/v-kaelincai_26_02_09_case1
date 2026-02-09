@echo off
REM Setup script for the Contract Approval System (Fixed Version)
REM This script installs all required dependencies

echo.
echo ==========================================
echo Contract Approval System - Setup
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9+ and add it to your PATH
    exit /b 1
)

echo [1/3] Checking Python version...
python --version

echo.
echo [2/3] Upgrading pip...
python -m pip install --upgrade pip

echo.
echo [3/3] Installing dependencies from requirements.txt...
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install dependencies
    exit /b 1
)

echo.
echo ==========================================
echo Setup completed successfully!
echo ==========================================
echo.
echo Next steps:
echo   - Run tests: run_tests.bat
echo   - Or manually: pytest -v
echo.
