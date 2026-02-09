@echo off
REM Quick test script - runs only functional tests (should pass)

echo Running functional tests only...
echo.

python -m pytest tests/test_approval_workflow.py -v

echo.
pause
