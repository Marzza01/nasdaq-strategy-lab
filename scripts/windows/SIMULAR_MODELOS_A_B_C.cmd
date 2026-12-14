@echo off
cd /d "%~dp0..\.."
echo REPLAY HISTORICO - NO ES TRADING EN VIVO
py -3 local_proxy_replay.py
if errorlevel 1 echo ERROR: replay detenido. No se enviaron ordenes.
pause
