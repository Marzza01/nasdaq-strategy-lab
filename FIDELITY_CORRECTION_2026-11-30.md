# Correccion de fidelidad metodologica - 2026-11-30

Los cinco baselines OHLCV y los diagnosticos de 7/41 candidatos se conservan sin
cambiar sus numeros. No son backtests de las estrategias originales.

## Fede
Fuente: https://www.youtube.com/watch?v=IzV6U0RjU7k
La pagina publica confirma el titulo, no permite inspeccionar el video completo
en esta revision. El rulebook local proviene de subtitulos automaticos.
Pendientes: estructura y Daily Bias, relevancia de liquidez/POI, secuencia de los
tres modelos, objetivo y gestion por caso. No rellenar etiquetas por el resultado.
Ejecucion de fede_b2026_scenario_replay.py: 423 filas, 132 fechas, 264 ventanas
completas, 0 specs listas, 0 escenarios. No existe P&L de la estrategia validada.

## Fabio
Fuentes publicas:
https://www.chartacademy.com/masterclass/complete-order-flow-trading-system
https://worldclassedge.app/student-area/the-complete-order-flow/intro
Los temarios confirman Direction/Location/Aggression, balance/imbalance, footprint,
CVD, profile, VWAP, tape y gestion; el segundo tambien incluye profile framing,
IVB, big trades y NASDAQ Effort. No se han visto las lecciones completas.
Nuevo: footprint por precio, CVD RTH y VWAP de prints ejecutados en 1/3/5m,
NQZ6 y ESZ6. Verificacion de conservacion exacta y delta con enteros con signo.
Pendientes: acceso a ejemplos de las lecciones, definicion IVB y modelos de
entrada, formulas propietarias, BBO/MBO y mas sesiones fechadas. Un dia no
demuestra rentabilidad. No se ha comprado informacion.

## Mixto
No componer las estrategias definitivas sobre senales provisionales.
Mantener los baselines como experimentos congelados.

No modificar reglas para perseguir P&L positivo; verificar ejemplos sin mirar
resultados posteriores, luego ejecutar con costes y un holdout intacto.
Dinero real deshabilitado.

