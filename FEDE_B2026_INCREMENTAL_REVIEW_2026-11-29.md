# Fede B-2026: validacion incremental de adjudicaciones

Fecha: 2026-11-29

## Objetivo

Permitir que la revision manual de los siete casos avance por etapas, sin debilitar el validador de cohorte completa ni convertir una adjudicacion parcial en un backtest.

## Nuevo flujo

- `fede_b2026_incremental_review.py` acepta un subconjunto de los siete eventos y valida cada fila final contra el mismo esquema, las mismas reglas fail-closed y el mismo motor de candidatos usados por `fede_b2026_review_validation.py`.
- Una adjudicacion `adjudicated_invalid` con `opportunity_model=no_trade` necesita motivo, timestamp de fuente, confianza y notas; no exige rellenar los campos de un setup ejecutable.
- Una adjudicacion `adjudicated_valid` sigue exigiendo la evidencia comun, la secuencia del modelo y los datos de gestion definidos en el schema v3.
- Si dos candidatos comparten fecha/ventana, ninguno puede pasar la puerta incremental mientras el otro no tenga adjudicacion final. Si ambos se marcan validos, los dos quedan bloqueados por la regla de una operacion por ventana.
- El modelo pullback permanece bloqueado porque su definicion mecanica primaria sigue incompleta.
- El validador original de siete casos no se modifica y sigue siendo la unica puerta de cohorte completa.

## Ejecucion

Abrir `VALIDAR_REVISION_FEDE_B2026_INCREMENTAL.cmd` y seleccionar el CSV exportado desde `ABRIR_REVISION_FEDE_B2026.cmd`. El resultado se guarda en `reports/fede_b2026_incremental_review_status.json`.

Tambien se puede ejecutar:

```powershell
py -3 fede_b2026_incremental_review.py --csv reports\fede_b2026_manual_adjudication_completed.csv
```

## Estado actual

No se encontro un CSV de adjudicacion exportado. Por tanto, el reporte actual conserva 0/7 adjudicaciones, 7 pendientes y cero candidatos con elegibilidad incremental. No se han rellenado campos ni simulado respuestas del revisor.

## Puertas que permanecen cerradas

- La elegibilidad incremental es QA documental por candidato, no un replay ni una señal.
- El backtest de cohorte completa sigue bloqueado hasta que los siete casos tengan estado final y la validacion completa pase.
- Incluso despues de una revision completa, el replay historico necesita una especificacion numerica independiente de stop/target, timing/fill, break-even, presupuesto de riesgo, sizing, comisiones y slippage.
- No se ejecutan ordenes ni se autoriza dinero real.

## Pruebas

Se agregaron pruebas para subconjuntos, no-trade, casos validos unicos, conflicto de candidatos en la misma ventana, bloqueo del tercer modelo, IDs duplicados/desconocidos, anotaciones invalidas pendientes y no mutacion de los datos. La suite completa del repositorio debe volver a ejecutarse despues de esta mejora.

Verificacion final: 12/12 pruebas enfocadas aprobadas y 461/461 pruebas de todo el repositorio aprobadas. El conteo verifica software, no rentabilidad ni edge.
