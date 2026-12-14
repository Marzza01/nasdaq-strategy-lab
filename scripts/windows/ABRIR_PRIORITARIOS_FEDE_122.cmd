@echo off
setlocal
cd /d "%~dp0..\.."
py -3 fede_liquidity_cycle_priority_workbook.py --build
if errorlevel 1 exit /b 1
start "" "reports\fede_liquidity_cycle_review_queue\fede_liquidity_cycle_priority_review_122.xlsx"
