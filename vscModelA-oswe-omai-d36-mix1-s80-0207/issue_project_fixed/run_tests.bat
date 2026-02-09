@echo off
REM Test runner script for Contract Approval System (Fixed Project)

echo ========================================
echo Contract Approval System - Test Runner
echo ========================================
echo.

REM Check if pytest is installed
python -m pytest --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: pytest is not installed
    echo Please run setup.bat first
    pause
    exit /b 1
)
echo Running all tests...
echo.

REM Run all tests with verbose output
python -m pytest -v --tb=short

echo.
echo ========================================
echo Test run completed
echo ========================================
echo.
echo All tests should PASS (functional and security).
echo.
pause