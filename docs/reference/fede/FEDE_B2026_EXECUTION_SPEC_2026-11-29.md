# Fede B-2026 - especificación numérica de ejecución v2

Fecha: 2026-11-29

## Propósito
Convertir adjudicaciones humanas en planes numéricos auditables por evento. El módulo no inventa etiquetas, precios, fills, disparadores de break-even ni rentabilidad.

## Trazabilidad completa
La hoja complementaria conserva las 71 columnas originales del manifiesto de 423 eventos y añade 14 campos de ejecución (85 columnas en total). Los cuatro campos manuales de texto que colisionan con campos numéricos se renombran con prefijo \`source_\`: entrada, stop, break-even y take-profit.

Puede importar anotaciones de la exportación del libro priorizado de 122 candidatos o de una adjudicación completa de 423. Solo copia los 35 campos definidos por \`fede_b2026_review_schema.py\`; la metadata original del evento sigue siendo la autoridad. Rechaza IDs desconocidos/duplicados y discrepancias en timestamp, fecha, ventana o referencias inmutables del gráfico.

## Reglas de fuente y supuestos
- Fuente 2026: riesgo de 0,5-0,7 % y máximo una operación por ventana.
- Stop: extremo de la vela creadora del IFVG o swing relevante.
- Objetivo: liquidez cercana y relevante, no distancia fija universal.
- Entrada descrita: cierre de inversión o retesteo, según el caso.
- Break-even: aparece en ejemplos tras un swing intermedio; no hay trigger universal.
- La apertura de la siguiente vela de 1m es solo un supuesto de investigación, no una regla original.
- Comisión round-trip y slippage por lado se deben suministrar explícitamente; no hay costes predeterminados.

## Sizing MNQ
- Tick: 0,25 puntos; valor: USD 0,50.
- Valor por punto: USD 2,00.
- Presupuesto nominal: equity multiplicado por riesgo porcentual.
- Riesgo estimado por contrato: distancia al stop en ticks por USD 0,50, más slippage ida/vuelta y comisión round-trip.
- Contratos: parte entera inferior del presupuesto dividida entre riesgo estimado por contrato.

No limita pérdidas por gaps y no sustituye la verificación de margen, liquidez ni reglas del broker.

## Puertas
1. Solo procesa casos adjudicated_valid.
2. Pullback permanece bloqueado mientras su definición primaria sea insuficiente.
3. Stop, entrada y target deben tener evidencia por caso y estar alineados al tick.
4. El target numérico debe coincidir con el tipo de liquidez adjudicado.
5. Break-even se registra como desactivado o como escenario manual de swing intermedio.
6. Se aplica máximo una operación por fecha/ventana.
7. Un spec validado no significa que se ejecutó el replay ni que exista rentabilidad.

## Uso
Generar la hoja completa sin anotaciones:
\`py -3 fede_b2026_execution_spec.py\`

Importar el CSV exportado desde el libro priorizado:
\`py -3 fede_b2026_execution_spec.py --adjudications reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_priority_adjudications_122.csv\`

Importar un CSV manual completo de 423 eventos:
\`py -3 fede_b2026_execution_spec.py --adjudications reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_adjudications_completed.csv\`

Validar especificaciones completadas:
\`py -3 fede_b2026_execution_spec.py --validate reports/fede_b2026_execution_template_423.csv\`

La hoja conserva el contexto original, importa solo anotaciones explícitas y deja vacíos todos los precios y costes no proporcionados. La importación no adjudica, no valida rentabilidad y no ejecuta el replay.


## Source update: Model 3 retracement (2026-12-03)

The recovered definitive 2026 strategy captions identify three model families: opening manipulation, continuation after expansion, and a later retracement. The execution validator recognizes the literal model label `retracement` as source-known but keeps it blocked. The definitive video describes it as a fallback when neither an opening-manipulation entry nor an expansion/continuation entry appears; the stated rationale is a possible return to rebalance buyer/seller positioning. One captioned example contains a low sweep, POI reaction and IFVG, points to unfilled FVGs, and describes the global direction as more bearish than bullish. This is compatible with a potentially counter-direction retracement example, but does not establish the exact event eligibility, trade direction or a universal rule relative to Daily Bias. The older generic `pullback` label is not accepted as a substitute. This is a fail-closed source-alignment update; it does not enable a new execution model or populate any event.
