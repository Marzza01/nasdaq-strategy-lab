@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\ABRIR_PRIORITARIOS_FEDE_122.cmd" %*
exit /b %ERRORLEVEL%
