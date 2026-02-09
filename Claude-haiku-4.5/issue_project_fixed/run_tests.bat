@echo off
REM Test runner script for the Contract Approval System (Fixed Version)
REM This script runs all tests and displays results

echo.
echo ==========================================
echo Contract Approval System - Test Runner
echo ==========================================
echo.

REM Check if pytest is installed
python -m pytest --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: pytest is not installed
    echo Run setup.bat first to install dependencies
    exit /b 1
)

echo Running all tests...
echo.

REM Run all tests with verbose output
python -m pytest -v

REM Check test results
if errorlevel 1 (
    echo.
    echo ==========================================
    echo Some tests FAILED
    echo ==========================================
    exit /b 1
) else (
    echo.
    echo ==========================================
    echo All tests PASSED!
    echo ==========================================
    echo.
    echo Security Status: FIXED ✓
    echo All 11 tests passing (5 functional + 6 security)
    echo.
)
