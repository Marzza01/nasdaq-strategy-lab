@echo off
setlocal
cd /d "%~dp0..\.."
py -3 fede_b2026_scenario_replay.py %*
set "rc=%errorlevel%"
if not "%rc%"=="0" (
  echo Scenario replay check returned exit code %rc%.
)
pause
exit /b %rc%
