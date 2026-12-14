@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\ABRIR_TRIAGE_VARIANTES_FEDE.cmd" %*
exit /b %ERRORLEVEL%
