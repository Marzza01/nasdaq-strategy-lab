@echo off
setlocal
cd /d "%~dp0"
py -3 fede_b2026_manual_review_gallery.py
if errorlevel 1 (
  echo.
  echo No se pudo validar o generar la galeria de 6 eventos Fede B-2026.
  pause
  exit /b 1
)
start "" "%~dp0reports\fede_b2026_manual_review_6_unique\index.html"
