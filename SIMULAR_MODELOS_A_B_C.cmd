@echo off
setlocal
cd /d "%~dp0"
call "%~dp0scripts\windows\SIMULAR_MODELOS_A_B_C.cmd" %*
exit /b %ERRORLEVEL%
