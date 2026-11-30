# Fede B-2026 - especificación numérica de ejecución v1

Fecha: 2026-11-29

## Propósito
Convertir adjudicaciones humanas en planes numéricos auditables por evento. El módulo no inventa etiquetas, precios, fills, disparadores de break-even ni rentabilidad.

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
Generar hoja complementaria: py -3 fede_b2026_execution_spec.py
Validar hoja completada: py -3 fede_b2026_execution_spec.py --validate reports/fede_b2026_execution_template_423.csv

La hoja conserva evidencia de adjudicación y deja vacíos todos los precios y costes no proporcionados.

