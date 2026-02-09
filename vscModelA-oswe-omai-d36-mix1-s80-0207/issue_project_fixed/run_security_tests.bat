@echo off
REM Security test script - verifies the vulnerability has been fixed

echo ========================================
echo Running SECURITY VULNERABILITY tests
echo ========================================
echo.

echo These tests should PASS if the configuration loader is secure.
echo.

python -m pytest tests/test_security_issue.py -v --tb=long

echo.
echo ========================================
echo Security test results
echo ========================================
echo.
echo If tests PASSED: The vulnerability has been fixed.
echo If tests FAILED: There are remaining security issues.
echo.
echo See README.md for details.
echo.
pause