@echo off
cd /d "%~dp0..\.."
py -3 local_results_dashboard.py
if errorlevel 1 (echo ERROR: panel no actualizado.& pause & exit /b 1)
start "" "%~dp0..\..\local_replay_runs\dashboard.html"
