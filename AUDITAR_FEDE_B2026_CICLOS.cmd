@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\AUDITAR_FEDE_B2026_CICLOS.cmd" %*
exit /b %ERRORLEVEL%
