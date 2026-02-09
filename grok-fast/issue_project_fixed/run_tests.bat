@echo off
REM Test runner script for Contract Approval System
REM Runs pytest with various options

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
echo ========================================
echo NOTE: Security vulnerability tests are
echo EXPECTED TO FAIL - this demonstrates
echo the intentional security issue.
echo ========================================
echo.

REM Run all tests with verbose output
python -m pytest -v --tb=short

echo.
echo ========================================
echo Test run completed
echo ========================================
echo.
echo Test breakdown:
echo   - Functional tests (test_approval_workflow.py): Should PASS
echo   - Security tests (test_security_issue.py): Should FAIL (demonstrates vulnerability)
echo.
echo For more details, see KNOWN_ISSUE.md
echo.
pause
