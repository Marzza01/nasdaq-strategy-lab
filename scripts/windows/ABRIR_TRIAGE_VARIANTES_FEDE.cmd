@echo off
setlocal
cd /d "%~dp0..\.."
if not exist "reports\fede_liquidity_cycle_review_queue\variant_triage.html" (
  py -3 fede_liquidity_cycle_variant_triage.py
  if errorlevel 1 exit /b 1
)
start "" "reports\fede_liquidity_cycle_review_queue\variant_triage.html"
