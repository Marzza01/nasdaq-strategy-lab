@echo off
setlocal
cd /d "%~dp0..\.."
if not exist "reports\fede_liquidity_cycle_review_queue\index.html" (
  py -3 fede_liquidity_cycle_review_queue.py
  if errorlevel 1 exit /b %ERRORLEVEL%
)
start "" "reports\fede_liquidity_cycle_review_queue\index.html"
