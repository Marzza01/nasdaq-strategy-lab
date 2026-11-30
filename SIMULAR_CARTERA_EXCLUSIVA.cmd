@echo off
setlocal
cd /d "%~dp0"
py -3 "%~dp0exclusive_portfolio_replay.py"
exit /b %ERRORLEVEL%
