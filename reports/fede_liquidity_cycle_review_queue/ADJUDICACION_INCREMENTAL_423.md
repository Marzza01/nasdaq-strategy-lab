# Adjudicaci?n incremental Fede B-2026 ? 423 eventos

## Preparaci?n

1. Ejecutar ABRIR_ADJUDICACION_FEDE_423.cmd. Se regenera la plantilla fuente y se crea una copia de trabajo si todav?a no existe.
2. Editar la copia de trabajo en Excel: reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_adjudications_completed.csv.
3. No modificar event_id, queue_event_id, candidate_timestamp, chart_path, chart_rel_path ni los metadatos de prioridad.
4. Completar las 35 dimensiones manuales y establecer review_status como adjudicated_invalid o adjudicated_valid. Los casos no revisados pueden permanecer en blanco/pending.
5. Guardar como CSV UTF-8, conservando todos los encabezados.
6. Ejecutar VALIDAR_ADJUDICACION_FEDE_423.cmd. El resultado se guarda en fede_liquidity_cycle_adjudication_status_423.json.

## Regla cronol?gica aplicada

- Un candidato inicial no espera a que se revisen candidatos posteriores de su misma ventana.
- Un candidato posterior solo puede avanzar cuando todos los candidatos anteriores y todos los empates exactos de su misma ventana est?n adjudicados de forma final.
- Si un candidato anterior queda v?lido, bloquea candidatos posteriores de esa ventana.
- Si dos candidatos empatan exactamente en la primera confirmaci?n, todos los empatados deben revisarse; dos v?lidos en el mismo empate se bloquean entre s?.
- Las variantes 1m/5m/15m del mismo sweep son alternativas de un evento, no trades separados.

## Qu? significa PASS

La elegibilidad incremental es QA documental para investigaci?n; no es una operaci?n, un backtest ni una afirmaci?n de rentabilidad. Aunque un caso pase, el replay sigue bloqueado hasta completar la especificaci?n num?rica de entrada/fill, stop, TP, break-even, sizing, comisiones y slippage. Dinero real sigue deshabilitado.

## Alcance de la plantilla

- 423 sweeps ?nicos y 35 campos manuales en blanco por evento.
- 122 candidatos iniciales/empatados y 301 alternativas posteriores.
- candidate_timestamp es el timestamp de disponibilidad del IFVG con zona horaria.
- El template de 423 filas se usa como referencia completa para que los candidatos posteriores no ignoren eventos anteriores no incluidos en la shortlist.


Verificaci?n: 18/18 pruebas enfocadas y 515/515 pruebas del repositorio aprobadas. La plantilla y el validador incremental pasan sin errores estructurales.
