@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\REPRODUCIR_ESCENARIOS_FEDE_B2026.cmd" %*
exit /b %ERRORLEVEL%
