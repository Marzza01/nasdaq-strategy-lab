@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\ABRIR_OBJETIVOS_FEDE.cmd" %*
exit /b %ERRORLEVEL%
