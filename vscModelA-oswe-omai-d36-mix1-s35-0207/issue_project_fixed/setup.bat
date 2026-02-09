@echo off
REM Setup script for Contract Approval System
REM Installs all required dependencies

echo ========================================
echo Contract Approval System - Setup (Fixed)
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9 or higher from https://www.python.org/
    pause
    exit /b 1
)

echo Python found:
python --version
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip
echo.

REM Install dependencies
echo Installing dependencies from requirements.txt...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

REM Generate sample PDFs
echo Generating sample PDF contracts...
cd data
python generate_sample_pdfs.py
cd ..
echo.

echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo Next steps:
echo   1. Run tests: run_tests.bat
echo   2. Read documentation: README.md
echo   3. Review security fix details in SOLUTION.md
echo.
pause