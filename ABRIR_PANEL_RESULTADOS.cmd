@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\ABRIR_PANEL_RESULTADOS.cmd" %*
exit /b %ERRORLEVEL%
