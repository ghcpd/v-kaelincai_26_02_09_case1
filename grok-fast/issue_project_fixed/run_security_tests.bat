@echo off
REM Security test script - demonstrates the vulnerability (should fail)

echo ========================================
echo Running SECURITY VULNERABILITY tests
echo ========================================
echo.
echo WARNING: These tests are EXPECTED TO FAIL
echo They demonstrate the insecure deserialization vulnerability
echo.

python -m pytest tests/test_security_issue.py -v --tb=long

echo.
echo ========================================
echo Security test results
echo ========================================
echo.
echo If tests FAILED: The vulnerability exists (expected for this demo)
echo If tests PASSED: The vulnerability has been fixed
echo.
echo See KNOWN_ISSUE.md for fix recommendations
echo.
pause
