@echo off
setlocal
cd /d "%~dp0..\.."
py -3 fede_liquidity_cycle_review_queue.py --validate-only
if errorlevel 1 pause
