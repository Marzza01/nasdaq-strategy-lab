@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\SIMULAR_CARTERA_EXCLUSIVA.cmd" %*
exit /b %ERRORLEVEL%
