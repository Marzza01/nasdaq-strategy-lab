@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\VALIDAR_PRIORITARIOS_FEDE_122.cmd" %*
exit /b %ERRORLEVEL%
