@echo off
setlocal
cd /d "%~dp0"
py -3 -m unittest -q test_fede_b2026_chart_review_v2.py test_fede_b2026_manual_review_gallery.py test_fede_b2026_manual_adjudication_packet.py test_fede_b2026_priority_event_time_context.py
if errorlevel 1 (
  echo.
  echo Fallaron las pruebas de integridad. No se abrira el paquete.
  pause
  exit /b 1
)
py -3 fede_b2026_chart_review_v2.py
if errorlevel 1 (
  echo.
  echo No se pudo regenerar la cronologia visual de Fede.
  pause
  exit /b 1
)
py -3 fede_b2026_priority_event_time_context.py
if errorlevel 1 (
  echo.
  echo No se pudo regenerar el contexto HTF causal al IFVG.
  pause
  exit /b 1
)
py -3 fede_b2026_manual_review_gallery.py
if errorlevel 1 (
  echo.
  echo No se pudo verificar la galeria de seis eventos.
  pause
  exit /b 1
)
start "" "%~dp0reports\fede_b2026_manual_review_6_unique\index.html"
