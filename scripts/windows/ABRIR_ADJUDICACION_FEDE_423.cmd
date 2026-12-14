@echo off
setlocal
cd /d "%~dp0..\.."
py -3 fede_liquidity_cycle_adjudication_template.py
if errorlevel 1 exit /b 1
set "WORK=reports\fede_liquidity_cycle_review_queue\fede_liquidity_cycle_adjudications_completed.csv"
if not exist "%WORK%" copy "reports\fede_liquidity_cycle_review_queue\fede_liquidity_cycle_adjudication_template_423.csv" "%WORK%" >nul
start "" "%WORK%"
