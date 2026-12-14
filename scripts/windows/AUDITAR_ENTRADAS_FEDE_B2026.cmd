@echo off
setlocal
cd /d "%~dp0..\.."
py -3 fede_b2026_priority_entry_boundary_audit.py %*
set "rc=%errorlevel%"
if not "%rc%"=="0" (
  echo Boundary audit returned exit code %rc%.
)
pause
exit /b %rc%
