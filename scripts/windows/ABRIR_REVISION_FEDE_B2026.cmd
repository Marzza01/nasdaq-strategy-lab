@echo off
setlocal
cd /d "%~dp0..\.."
py -3 fede_b2026_review_console.py
if errorlevel 1 (
  echo.
  echo No se pudo generar la consola de revision.
  pause
  exit /b 1
)
start "" "%~dp0..\..\reports\fede_b2026_review_console\index.html"
