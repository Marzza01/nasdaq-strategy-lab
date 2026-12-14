@echo off
setlocal
cd /d "%~dp0..\.."
py -3 "%~dp0..\..\exclusive_portfolio_replay.py"
exit /b %ERRORLEVEL%
