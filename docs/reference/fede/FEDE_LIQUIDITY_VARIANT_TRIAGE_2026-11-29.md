# Fede B-2026 ? triage geom?trico por variantes IFVG

Fecha: 2026-11-29

## Resultado

- 423 sweeps ?nicos analizados desde 657 coincidencias IFVG de 1m/5m/15m.
- 122 candidatos iniciales o empatados; 301 alternativas posteriores.
- 55 de los 122 iniciales/empatados tienen al menos un timeframe que cumple uno de tres proxies geom?tricos de FVG.
- 72 alternativas posteriores tienen al menos un proxy; solo se revisan si los candidatos previos de su ventana se adjudican inv?lidos.
- 9 eventos tienen exactamente una FVG geom?trica total en al menos un timeframe.
- 101 eventos tienen exactamente una FVG intacta en al menos un timeframe.
- 47 eventos tienen exactamente una FVG no totalmente mitigada en al menos un timeframe.
- 67 candidatos iniciales/empatados sin proxy y 229 posteriores sin proxy permanecen en la cola completa; no son rechazados.

## Prioridad

1. Tier 1: 6 primeros/empatados con exactamente una FVG geom?trica total en alg?n timeframe.
2. Tier 2: 40 primeros/empatados con exactamente una FVG intacta, excluidos los ya clasificados en Tier 1.
3. Tier 3: 9 primeros/empatados con exactamente una FVG no totalmente mitigada, excluidos los ya clasificados en Tier 1 o 2.
4. Otros primeros candidatos/empates sin proxy: 67, siguen pendientes en la cola completa.
5. Alternativas posteriores con un proxy: 72, solo despu?s de adjudicar inv?lidos los candidatos anteriores de la misma ventana.
6. Otras alternativas posteriores: 229, siguen en la cola completa.

Los indicadores geom?tricos globales se solapan: 9 eventos cumplen el proxy de una FVG total, 101 el de una intacta y 47 el de una no totalmente mitigada. Los tiers son mutuamente excluyentes: cada evento recibe solo la primera categor?a aplicable. La clasificaci?n es para ordenar la revisi?n, no para aprobar ni rechazar setups.

## C?mo abrir

- Ejecutar ABRIR_TRIAGE_VARIANTES_FEDE.cmd para ver la lista priorizada.
- Ejecutar VALIDAR_TRIAGE_VARIANTES_FEDE.cmd para comprobar los artefactos.
- La cola completa sigue disponible en reports/fede_liquidity_cycle_review_queue/index.html.

## L?mites

Los tres conteos son proxies geom?tricos de ingenier?a. No equivalen a claridad visual confirmada, Daily Bias, POI, liquidez externa, validez del modelo, ni aprobaci?n de una operaci?n. Las variantes temporales del mismo sweep no son operaciones distintas. No se calculan P&L, comisiones, slippage ni rentabilidad. No se autoriza dinero real.


Verificaci?n: 5/5 pruebas enfocadas y 509/509 pruebas de todo el repositorio aprobadas; validadores de la cola base y del triage en PASS. Evidencia: reports/fede_liquidity_cycle_variant_triage_validation_2026-11-29.json.
