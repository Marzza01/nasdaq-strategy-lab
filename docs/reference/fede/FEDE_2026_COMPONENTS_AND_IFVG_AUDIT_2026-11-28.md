# Fede 2026 — componentes aislados y auditoría de IFVG

Fecha: 2026-11-28

## Alcance
Se implementaron componentes técnicos que reflejan reglas explícitas de las fuentes de Fede, pero **no constituyen todavía una estrategia completa ni producen órdenes**. Los prototipos B-2025 y sus resultados permanecen congelados.

## Componentes implementados

### IFVG — `fede_2026_ifvg.py`
- Detecta FVG de tres velas: bullish cuando `high[1] < low[3]`; bearish cuando `high[1] > low[3]`.
- Solo confirma inversión cuando el cierre de una vela posterior queda estrictamente más allá del borde opuesto de la zona. La mecha por sí sola y un cierre exactamente en el borde no confirman.
- **Límite de versión:** esta regla de cierre corporal procede de Bootcamp Day 28 / material histórico 2025. La estrategia definitiva 2026 dice que el FVG se invalida y se usa como IFVG, pero el pasaje revisado no especifica cierre corporal frente a cruce por mecha. El uso de este detector en B-2026 es un proxy de ingeniería, no una regla 2026 confirmada; el estado queda unresolved_body_vs_wick y requiere adjudicación manual.
- Emite como máximo un evento de inversión por cada FVG original.
- Puede exigir continuidad temporal entre las tres velas; si falta una barra de 1m/5m/15m, no conecta velas separadas como si fueran consecutivas.
- El detector de inversiones usa heaps para evitar una búsqueda cuadrática en las sesiones completas.
- `fvgs_on_path()` cuenta zonas que intersectan el segmento de precio hacia un target proporcionado. `has_single_fvg_on_path()` verifica que haya exactamente una zona geométrica.
- **Límite:** el código no determina si el FVG es visualmente claro, relevante, no mitigado ni si el target es el correcto. El target y la selección de temporalidad deben venir de contexto validado.

### Reglas de sesión y secuencia — `fede_2026_rules.py`
- Ventanas Nueva York: Asia 08:00–09:30 ET y NY AM 09:30–11:00 ET; conversión horaria con `America/New_York` para respetar DST.
- Orden de oportunidad: manipulación; si no está lista, continuación; si tampoco, retroceso.
- Gate de riesgo: 0,5–0,7 % y máximo una operación por ventana.
- Gate de contexto: día apto, contexto HTF claro, toma de liquidez, IFVG y objetivo claro.
- SMT y CISD no se exigen como filtros universales; pueden añadirse como confluencias cuando la regla específica y el ejemplo lo justifiquen.
- La salida `eligible_for_backtest_only` no habilita broker ni ejecución real.

## Auditoría de estructuras IFVG — 132 sesiones MNQ

Fuente de barras: los CSV locales de 1m y los Parquet derivados de 5m/15m, 2026-05-26 a 2026-11-25. Se cuentan FVG de tres velas y la primera inversión por cierre estricto. No se aplican sweep, bias, target, claridad visual, stops, objetivos, costes ni ejecución.

| Temporalidad | FVG formados | Inversiones IFVG | Media IFVG/sesión | IFVG Asia/sesión | IFVG NY/sesión |
|---|---:|---:|---:|---:|---:|
| 1m | 36.147 | 32.856 | 248,91 | 18,19 | 21,19 |
| 5m | 7.444 | 6.016 | 45,58 | 3,64 | 5,05 |
| 15m | 2.399 | 1.628 | 12,33 | 1,23 | 1,70 |

La cifra 1m incluye todas las inversiones a lo largo de la sesión; las columnas Asia/NY cuentan el momento de inversión dentro de cada ventana. Los eventos pueden solaparse, aparecer varios en una vela y no equivalen a entradas.

**Interpretación válida:** hay disponibilidad frecuente de estructuras IFVG en el histórico; no existe riesgo de cero eventos por ausencia absoluta de gaps/inversiones. Esto no dice cuántos cumplen simultáneamente sweep, HTF, target claro, único FVG en el camino y reglas de entrada/salida.

**Interpretación no válida:** no usar estos conteos como cantidad de trades, porcentaje de acierto, expectativa, rentabilidad ni prueba de la estrategia de Fede.

Reporte reproducible: `reports/fede_ifvg_frequency_132.json`.

## Validación de software
- 24 pruebas nuevas para geometría IFVG, cierre estricto, mechas, continuidad temporal, causalidad por prefijos, equivalencia del detector optimizado frente a referencia exhaustiva, ventanas, secuencia de modelos, riesgo y límite de operaciones.
- También pasan las 7 pruebas históricas del componente IFVG Day 28.
- Las pruebas verifican el código, no la rentabilidad ni la fidelidad visual del método.

## Próximas brechas
1. Revisar ejemplos visuales de Fede para confirmar swings SMT y la asignación direccional NQ/ES.
2. Confirmar el ancla CISD: cierre de la última vela opuesta, apertura siguiente o zona de varias velas.
3. Formalizar la tercera variable de retroceso y las reglas visuales de «un único FVG claro en el camino».
4. Formalizar target de liquidez y sweep de niveles (PDH/PDL, swings externos, EQH/EQL) sin inventar tolerancias.
5. Motor B-2026 parcial implementado en `fede_b2026_candidate.py`; 264 ventanas y 41 candidatos de eventos preparados. Falta revision visual, anotacion del contexto y backtest independiente.
6. Mantener holdout cronológico y paper trading prospectivo como puertas obligatorias.

Sin broker, órdenes ni dinero real.

## Candidato B-2026 - avance 2026-11-28

Se creo `FEDE_B2026_CANDIDATE_ENGINE_2026-11-28.md`: gate fail-closed de los tres modelos, prioridad secuencial y revision manual obligatoria del tercer modelo. El motor no infiere Daily Bias ni claridad visual. Se generaron manifiestos de 264 ventanas y 41 candidatos con contexto HTF disponible al momento del IFVG, sin barras futuras. 35 pruebas especificas aprobadas. No hay trades ni P&L.


## Revision visual y temporal B-2026 - 2026-11-28

`fede_b2026_visual_review.py` genera 25 graficos SVG y un HTML de revision para los candidatos con prioridad geometrica, los 8 eventos cuyo FVG se creo mas de 60 minutos antes del sweep y los 22 pares que pertenecen a 9 sweeps con confirmacion multi-TF. En los 41 pares, 16 FVG se crearon despues del sweep, 14 entre 0-15 minutos antes, 3 entre 15-60 minutos y 8 mas de 60 minutos antes. La antiguedad es un diagnostico, no un filtro: la fuente no establece una edad maxima universal. El CSV conserva timestamps de creacion, sweep e inversion; cada grafico muestra seis semanas, doce sesiones diarias previas y paneles 4H/1H/15m con barras completas cerradas hasta el IFVG. La matriz HTF exporta las ultimas tres velas completas 4H/1H/15m y contexto del dia/semana previos; el archivo de clusters agrupa 28 sweeps, de los cuales 9 tienen IFVG en mas de una temporalidad. Por perfil temporal, 4 grupos son frescos (todos despues o hasta 15m antes), 1 esta dentro de 60m, 2 son mixtos y 2 son antiguos (>60m). Esta confluencia no es un requisito fuente; sus descriptores OHLC no son un clasificador de Daily Bias. Daily Bias, POI, objetivo y claridad visual siguen sin anotar. Ver `reports/fede_b2026_visual_review/index.html` y `reports/fede_b2026_visual_review/fede_b2026_visual_review_notes.md`.


## SMT swing-reference diagnostic - 2026-11-29

A separate neutral audit evaluates one-sided breaks of each market's latest confirmed swing reference across 1m, 5m and 15m ES/NQ data, with strict left/right pivot widths 2/3/5. It enforces right-bar confirmation before a pivot is available, exact timestamp alignment, complete bars, no gap bridging and bar-close event timestamps. It intentionally leaves bullish/bearish mapping, swing relevance and target selection unresolved. Results and limitations: FEDE_SMT_PIVOT_AUDIT_2026-11-29.md and reports/fede_smt_pivot_audit_132.json.

A new liquidity_objective_touched() helper detects whether a manually supplied target is inside an OHLC bar range for an already-reviewed direction. It does not select targets or infer SMT direction. The existing HTF alignment gate remains separate. No trade/P&L backtest was run.


## Corrección de continuidad temporal y DST — 2026-11-30

La validación de continuidad de velas del detector fede_2026_ifvg.py comparaba directamente datetimes locales. En Python, dos datetimes ZoneInfo con el mismo objeto de zona horaria pueden restarse como tiempo de pared, lo que produce un intervalo incorrecto al cruzar el cambio de horario de verano.

Se corrigió la comprobación para:
- exigir timestamps con zona horaria cuando se solicita validar continuidad;
- convertir las tres marcas temporales a UTC antes de comparar el intervalo exacto;
- conservar el rechazo de tripletas con velas faltantes;
- cubrir los saltos de primavera y otoño de America/New_York con pruebas específicas.

Esto evita descartar una secuencia de velas realmente consecutivas o aceptar una separación incorrecta por el cambio DST. No modifica los criterios de FVG/IFVG, los resultados de backtest ni genera señales.


## Caption source refinement: Day 28 and definitive 2026 strategy (2026-12-03)

Day 28 (01:40?02:55; 06:38?07:51; 09:36?14:15) confirms that IFVG inversion requires a candle-body close beyond the relevant FVG boundary; a wick alone does not invalidate the zone. It also repeats the one-clear-FVG-on-path requirement and says to change timeframe rather than force a selection.

The definitive 2026 video (07:19?12:56; 13:37?15:42; 17:42?20:32) summarizes the strategy as manipulation/liquidity sweep, IFVG and clear objective; describes opening-manipulation, continuation-after-expansion and later-retracement models; specifies Asia 08:00?09:30 and NY AM 09:30?11:00 ET; and describes 0.5%-0.7% risk per trade with one trade per session, stopping after TP or SL. Model 3's exact trigger and direction relative to Daily Bias remain provisional. No performance claim is used as edge evidence.


## IFVG body-versus-wick sensitivity update — 2026-12-05

A causal sensitivity audit compared the first strict wick crossing with the first body-close inversion for the eleven already-selected B-2026 IFVG zones. Four variants cross by wick and close in the same bar; seven have a wick-only crossing before the first body-close inversion, across ten wick-only bars, with a maximum timestamp difference of 95 minutes. The first wick crossing is before the liquidity penetration in one variant, at the same availability time as penetration in one, after penetration but before reclaim in two, and after reclaim in seven. The body-close timestamps reconcile to all 11 selected candidates.

This is not a full-session wick-only candidate inventory and does not establish that wick crossing is a valid IFVG. The definitive-2026 video uses the term invalidation but does not define body-close versus wick-only. The strict body-close detector remains explicitly versioned to Bootcamp Day 28 / historical 2025; its use in B-2026 is an engineering proxy pending source adjudication. No detector default, trade signal, backtest or live order was changed. Report: FEDE_B2026_IFVG_WICK_BODY_SENSITIVITY_2026-12-05.md.


## Corrección de procedencia de sesión Asia — 2026-12-07

La afirmación de este reporte de que Asia es 08:00–09:30 ET debe leerse como la interpretación de código usada en el análisis histórico, no como horario confirmado. La fuente definitiva 2026 no especifica AM/PM. El paquete documental v14 adopta el comportamiento fail-closed y bloquea `Session.ASIA` como `ASIA_WINDOW_UNRESOLVED`; el código raíz todavía conserva la suposición AM.

En consecuencia, los conteos de IFVG por “Asia” de este reporte describen únicamente el intervalo candidato 08:00–09:30 ET. No prueban que sea la sesión Asia ni autorizan trades en ese horario. No convertirlo a 20:00–21:30 sin evidencia primaria.

La migración del repositorio debe separar clasificación de investigación y ventana autorizada, porque `strategy_window()` es consumida por varios módulos de replay/validación. No se cambió el código en esta actualización.
