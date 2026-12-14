@echo off
setlocal
cd /d "%~dp0..\.."
py -3 fede_liquidity_cycle_priority_workbook.py --export
if errorlevel 1 (
  pause
  exit /b 1
)
py -3 fede_b2026_incremental_review.py --csv reports\fede_liquidity_cycle_review_queue\fede_liquidity_cycle_priority_adjudications_122.csv --template reports\fede_liquidity_cycle_review_queue\fede_liquidity_cycle_adjudication_template_423.csv --output reports\fede_liquidity_cycle_review_queue\fede_liquidity_cycle_priority_adjudication_status_122.json
if errorlevel 1 pause
