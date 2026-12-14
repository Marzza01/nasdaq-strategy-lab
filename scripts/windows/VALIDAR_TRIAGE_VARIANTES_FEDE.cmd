@echo off
setlocal
cd /d "%~dp0..\.."
py -3 fede_liquidity_cycle_variant_triage.py --validate-only
if errorlevel 1 pause
