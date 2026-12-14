@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\ABRIR_PAQUETE_FEDE_6_EVENTOS.cmd" %*
exit /b %ERRORLEVEL%
