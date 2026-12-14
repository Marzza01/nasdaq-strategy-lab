@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\VALIDAR_REVISION_FEDE_B2026_INCREMENTAL.cmd" %*
exit /b %ERRORLEVEL%
