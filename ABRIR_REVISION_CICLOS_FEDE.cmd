@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\ABRIR_REVISION_CICLOS_FEDE.cmd" %*
exit /b %ERRORLEVEL%
