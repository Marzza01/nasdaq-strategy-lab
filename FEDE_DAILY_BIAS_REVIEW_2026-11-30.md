# Daily Bias — revisión causal y manual (B-2026)

Fecha: 2026-11-30

## Objetivo

Preparar una hoja de revisión de Daily Bias para las 132 fechas disponibles y sus dos ventanas 2026, sin convertir descriptores OHLC en una etiqueta de dirección. El componente sirve para documentar la lectura del operador/revisor y para impedir que una clasificación incompleta pase al candidato B-2026.

## Fuente y jerarquía

- Día 22 — Daily Bias: https://www.youtube.com/watch?v=pF3-VLd0Tgg
  - 01:00–10:00: contexto de temporalidades superiores.
  - 10:00–16:00: PDH, PDL y PDCC.
  - 19:00–25:00: ejecución.
  - 28:00–32:00: estructura y continuación.
- Día 37 — Cuándo NO operar: https://www.youtube.com/watch?v=nc1xNRpbQqk
  - Cinco preguntas, claridad de temporalidades, bias partido y condiciones de no-operación.
- Día 47 — Top-down: https://www.youtube.com/watch?v=IBQs-wdBQ6g
  - Contexto HTF, ejecución y no forzar confirmaciones.
- Estrategia definitiva 2026: https://www.youtube.com/watch?v=IzV6U0RjU7k
  - La estrategia más reciente conserva el requisito de contexto de temporalidades superiores.

La fuente primaria se conserva como referencia con sus timestamps; no se afirma que una fórmula matemática de Daily Bias esté definida en el material revisado.

## Cambios implementados

1. Nuevo módulo `fede_daily_bias_review.py`.
2. Construcción de una fila por fecha/ventana desde los snapshots causales existentes.
3. Se muestran por separado descriptores OHLC de vela previa, semana previa y velas 4H/1H/15m.
4. Se mantienen vacías las anotaciones de estructura, claridad HTF, liquidez, POI, reacción, Order Flow y Daily Bias.
5. Se exige evidencia manual y trazabilidad de la fuente antes de marcar un caso como listo para revisión del candidato.
6. Un desacuerdo semanal se registra como advertencia, no como veto automático, porque el rulebook da mayor peso a diario y 4H cuando existe discrepancia.
7. Ningún estado de este módulo equivale a señal, trade ni elegibilidad de backtest.

## Guardas conservadoras de revisión

Las siguientes son controles de calidad de la adjudicación, no una fórmula de entrada atribuida a Fede:
- No aceptar Daily Bias neutral/unclear como dirección operable.
- Bloquear si 4H/1H no se consideran claros.
- Bloquear conflictos entre dirección anotada, estructura diaria/4H/1H, reacción en POI y Order Flow.
- Exigir nivel de liquidez, POI, razonamiento, timestamp de fuente y confianza del revisor.
- Incluso con revisión completa, el resultado solo queda `ready_for_candidate_review`; nunca habilita señal o backtest por sí solo.

## Archivos

- Código: `fede_daily_bias_review.py`
- Pruebas: `test_fede_daily_bias_review.py`
- Plantilla: `reports/fede_daily_bias_review_264.csv`
- Resumen: `reports/fede_daily_bias_review_summary_2026-11-30.json`

## Comandos

```powershell
py -3 fede_daily_bias_review.py
py -3 -m unittest test_fede_daily_bias_review -v
```

## Límites pendientes

- La etiqueta Daily Bias sigue siendo manual hasta revisar ejemplos visuales de la lección 22 y contrastarlos con el video definitivo 2026.
- OHLCV no contiene el Order Flow completo (aggressor side, BBO y profundidad).
- Los descriptores de vela no detectan swings protegidos, barridos válidos ni la relevancia de un POI.
- La hoja no sustituye la revisión gráfica de los casos ni el holdout cronológico.
