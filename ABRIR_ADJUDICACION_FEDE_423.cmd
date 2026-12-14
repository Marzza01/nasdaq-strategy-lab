@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\ABRIR_ADJUDICACION_FEDE_423.cmd" %*
exit /b %ERRORLEVEL%
