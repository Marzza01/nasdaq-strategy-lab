@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\VALIDAR_ADJUDICACION_FEDE_423.cmd" %*
exit /b %ERRORLEVEL%
