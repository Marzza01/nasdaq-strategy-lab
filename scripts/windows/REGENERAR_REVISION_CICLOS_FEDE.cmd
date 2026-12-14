@echo off
setlocal
cd /d "%~dp0..\.."
py -3 fede_liquidity_event_cycle_audit.py || exit /b %ERRORLEVEL%
py -3 fede_liquidity_cycle_review_queue.py || exit /b %ERRORLEVEL%
start "" "reports\fede_liquidity_cycle_review_queue\index.html"
