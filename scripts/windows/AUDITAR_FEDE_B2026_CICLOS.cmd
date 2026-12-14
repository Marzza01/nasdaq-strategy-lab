@echo off
setlocal
cd /d "%~dp0..\.."
py -3 fede_b2026_priority_reclaim_latency_audit.py || exit /b %ERRORLEVEL%
py -3 fede_liquidity_event_cycle_audit.py
exit /b %ERRORLEVEL%
