@echo off
setlocal
cd /d "%~dp0..\.."
py -3 fede_b2026_incremental_review.py --csv reports\fede_liquidity_cycle_review_queue\fede_liquidity_cycle_adjudications_completed.csv --template reports\fede_liquidity_cycle_review_queue\fede_liquidity_cycle_adjudication_template_423.csv --output reports\fede_liquidity_cycle_review_queue\fede_liquidity_cycle_adjudication_status_423.json
if errorlevel 1 pause
