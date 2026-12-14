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


## Adjudicaci?n incremental cronol?gica de 423 eventos - 2026-11-29

Se gener? una plantilla de 423 sweeps con 35 campos manuales vac?os, timestamp causal, ID compuesto por fecha/ventana/evento y referencias de gr?fico verificadas. El validador incremental ya no obliga a revisar eventos posteriores antes de aprobar la evidencia de un candidato anterior: solo bloquean los candidatos cronol?gicamente anteriores y los empates exactos. Un candidato posterior requiere que todos sus anteriores/empates est?n finalizados; un anterior v?lido bloquea los posteriores. Los empates exactos se resuelven en conjunto.

Abrir la copia editable con ABRIR_ADJUDICACION_FEDE_423.cmd y validar con VALIDAR_ADJUDICACION_FEDE_423.cmd. La plantilla completa sigue siendo referencia para preservar el orden de los 423 eventos. 18 pruebas enfocadas del validador/plantilla aprobadas. QA incremental no es replay ni rentabilidad; la especificaci?n num?rica de ejecuci?n sigue bloqueando el backtest y no se autoriza dinero real.


Verificaci?n completa posterior a la ampliaci?n cronol?gica: 18/18 pruebas enfocadas y 515/515 pruebas del repositorio aprobadas. La plantilla de 423 eventos valida 423/423 IDs, 423/423 gr?ficos, 35 campos vac?os por evento y timestamps con zona horaria. El validador incremental inicia en not_started, con cero errores estructurales. Evidencia: reports/fede_liquidity_cycle_adjudication_validation_2026-11-29.json.


## Revision acelerada de los 122 candidatos iniciales - 2026-11-29

Se creo un libro Excel priorizado con los 106 primeros candidatos unicos y los 16 candidatos de 8 empates exactos (122 filas, 114 ventanas), cada uno con 35 campos manuales vacios, 27 desplegables y 122 enlaces a graficos SVG verificados. Incluye los 67 candidatos iniciales sin proxy geometrico: no se descartan automaticamente. Abrir con ABRIR_PRIORITARIOS_FEDE_122.cmd y validar/exportar con VALIDAR_PRIORITARIOS_FEDE_122.cmd. El exportador importa solo las anotaciones manuales y restaura metadatos inmutables desde la plantilla maestra de 423 eventos. Ver FEDE_B2026_PRIORITY_REVIEW_122_2026-11-29.md.


Verificacion del libro priorizado (2026-11-29): 3/3 pruebas enfocadas aprobadas; 122 filas, 35 campos manuales por fila, 122 hipervinculos a graficos y 27 grupos de desplegables. La exportacion inicial contiene cero anotaciones (correctamente) y el validador incremental devuelve not_started, cero errores estructurales y 423 casos pendientes. Se descubren 518 pruebas en total; la suite completa anterior de 515/515 habia pasado antes de agregar este modulo aislado. No se afirma que la suite de 518 se haya ejecutado completa. Evidencia: reports/fede_liquidity_cycle_priority_workbook_validation_2026-11-29.json.
