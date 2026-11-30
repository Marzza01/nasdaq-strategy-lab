# Fede B-2026 — revisión rápida de los 122 candidatos iniciales

Fecha: 2026-11-29

## Objetivo

Reducir el tiempo de revisión manual empezando por el primer evento estructural de cada ventana, sin saltar directamente a candidatos posteriores ni descartar casos por filtros geométricos.

## Cobertura

- 423 eventos estructurales totales en la plantilla maestra.
- 122 primeros candidatos y empates exactos: 106 candidatos únicos + 16 candidatos empatados.
- 114 grupos fecha/ventana.
- 8 ventanas con empate exacto.
- 35 campos manuales por candidato; todos vacíos al generar el libro.
- 122 gráficos SVG verificados y enlazados.
- 27 campos con listas desplegables.

Los 122 incluyen los 67 primeros/empatados que no pasan ninguno de los proxies geométricos de FVG. No se eliminan por esa razón: la claridad visual y el contexto completo son adjudicaciones humanas.

## Flujo de trabajo

1. Ejecutar ABRIR_PRIORITARIOS_FEDE_122.cmd.
2. Abrir la hoja Prioridad 122 en Excel.
3. Para cada fila, abrir el SVG desde chart_open y revisar la evidencia visual y top-down.
4. Completar los campos de la fila. No inferir Daily Bias, calidad del día, POI, liquidez externa, modelo, entrada, stop, BE o TP si no están respaldados.
5. Registrar timestamp de fuente, confianza y notas para cada decisión final.
6. Usar adjudicated_valid o adjudicated_invalid solo cuando la adjudicación esté completa. needs_source e inconclusive mantienen el caso sin cerrar.
7. Guardar el XLSX y ejecutar VALIDAR_PRIORITARIOS_FEDE_122.cmd.

El exportador conserva los metadatos originales del evento desde la plantilla maestra y solo importa los 35 campos manuales. Si se modifica un timestamp, ID o metadato protegido, el exportador rechaza el libro.

## Prioridad cronológica

- Los primeros candidatos no esperan a los candidatos posteriores.
- Los 16 candidatos de los 8 empates deben revisarse en conjunto.
- Si uno de los empatados queda inválido, el otro puede avanzar si pasa el motor de evidencia.
- Si dos empatados quedan válidos, ambos se bloquean por ambigüedad de prioridad.
- Un candidato inicial válido bloquea candidatos posteriores de esa misma ventana.
- Los 301 candidatos posteriores permanecen en la plantilla maestra de 423 y solo se consideran si los anteriores quedan adjudicados inválidos.

## Resultado de la validación

El comando genera:
- fede_liquidity_cycle_priority_adjudications_122.csv: anotaciones manuales exportadas.
- fede_liquidity_cycle_priority_adjudication_status_122.json: QA incremental contra la plantilla maestra completa de 423 eventos.

Un candidato eligible_for_incremental_research_only solo ha pasado QA de evidencia. No es una operación probada, no confirma rentabilidad y no autoriza dinero real.

## Puertas que siguen cerradas

- El replay histórico completo necesita adjudicaciones reales.
- El modelo de retroceso sigue subdefinido en la fuente 2026 y no se debe convertir en una regla automática.
- El trigger exacto de BE no es universal en el material fuente.
- El target se define por liquidez relevante, no por una distancia fija universal.
- Riesgo fuente 2026: 0,5–0,7 % por operación; máximo un trade por sesión. El valor concreto debe quedar registrado en la adjudicación.
- Fills, comisiones y slippage deben modelarse por separado y con datos de ejecución adecuados.
- Dinero real permanece deshabilitado.
