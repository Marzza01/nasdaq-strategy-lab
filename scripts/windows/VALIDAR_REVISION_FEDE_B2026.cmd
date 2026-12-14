@echo off
setlocal
cd /d "%~dp0..\.."
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0VALIDAR_REVISION_FEDE_B2026.ps1"
exit /b %ERRORLEVEL%
