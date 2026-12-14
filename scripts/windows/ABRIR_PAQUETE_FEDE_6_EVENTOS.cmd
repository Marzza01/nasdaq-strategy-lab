@echo off
setlocal
cd /d "%~dp0..\.."
set "review_python=py -3"
if exist ".venv\Scripts\python.exe" set "review_python=.venv\Scripts\python.exe"
%review_python% -m unittest -q test_fede_b2026_chart_review_v2.py test_fede_b2026_manual_review_gallery.py test_fede_b2026_manual_adjudication_packet.py test_fede_b2026_priority_event_time_context.py
if errorlevel 1 (
  echo.
  echo Fallaron las pruebas de integridad. No se abrira el paquete.
  pause
  exit /b 1
)
%review_python% fede_b2026_chart_review_v2.py
if errorlevel 1 (
  echo.
  echo No se pudo regenerar la cronologia visual de Fede.
  pause
  exit /b 1
)
%review_python% fede_b2026_priority_event_time_context.py
if errorlevel 1 (
  echo.
  echo No se pudo regenerar el contexto HTF causal al IFVG.
  pause
  exit /b 1
)
%review_python% -c "from fede_b2026_artifact_reconciliation import build_report; build_report()"
if errorlevel 1 (
  echo La evidencia Fede no coincide con el paquete de revision.
  pause
  exit /b 1
)
%review_python% fede_b2026_manual_review_gallery.py
if errorlevel 1 (
  echo.
  echo No se pudo verificar la galeria de seis eventos.
  pause
  exit /b 1
)
start "" "%~dp0..\..\reports\fede_b2026_manual_review_6_unique\index.html"
