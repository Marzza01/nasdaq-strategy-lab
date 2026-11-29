@echo off
setlocal
cd /d "%~dp0"
py -3 fede_b2026_review_validation.py reports\fede_b2026_manual_adjudication_completed.csv
set RESULT=%ERRORLEVEL%
echo.
if not "%RESULT%"=="0" (
  echo La adjudicacion aun no pasa la puerta de validacion.
) else (
  echo Las siete adjudicaciones pasan la validacion de evidencia y reglas del motor.
)
pause
exit /b %RESULT%
