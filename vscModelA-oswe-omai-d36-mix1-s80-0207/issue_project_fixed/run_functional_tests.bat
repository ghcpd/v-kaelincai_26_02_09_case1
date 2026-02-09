@echo off
REM Functional test script

echo ========================================
echo Running FUNCTIONAL tests
echo ========================================
echo.

python -m pytest tests/test_approval_workflow.py -v --tb=short

echo.
echo ========================================
echo Functional test results
echo ========================================
echo.
pause