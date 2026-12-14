@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\REGENERAR_REVISION_CICLOS_FEDE.cmd" %*
exit /b %ERRORLEVEL%
