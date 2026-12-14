# Offline Fede B-2026 manual review console - schema v3
Fecha: 2026-11-29

## Purpose and scope

The local console reviews the seven priority structural candidates. It is an annotation tool, not a classifier. No discretionary label is generated or prefilled. The original v2 template is preserved; the active template is now:

    reports/fede_b2026_manual_adjudication_template_7_v3.csv

The v3 template contains 35 blank manual fields plus the exact source candidate_timestamp (ifvg_available_at) for each event. The timestamp is copied from the structural event manifest, is timezone-aware, and is checked against the date and strategy window embedded in the event ID.

## What changed

The former 24-field form did not explicitly cover all 17 evidence dimensions consumed by B2026Evidence / REVIEW_FIELDS. The new schema maps every engine evidence dimension:
- Daily Bias and trade direction.
- Day suitability, HTF clarity and liquidity context.
- IFVG body-close confirmation, clear liquidity target and one visually clear FVG on the path.
- Manipulation: opportunity present, sweep confirmed and POI reaction confirmed.
- Continuation: explicit absence of manipulation, opening expansion and pullback to POI.
- Third model: explicit absence of manipulation and continuation, meaningful pullback zone and model confirmation.
- Risk percent, entry trigger/timestamp, stop, break-even, take-profit and source traceability.

The schema is centralized in fede_b2026_review_schema.py so the template builder, console and validator share the same field definitions and allowed values.

## Open

Double-click ABRIR_REVISION_FEDE_B2026.cmd. It regenerates and opens:

    reports/fede_b2026_review_console/index.html

The page works locally without internet, a server, API access or credentials. Keep the reports folder structure intact so relative SVG paths continue to work.

## Review workflow

1. Review each SVG against Fede's definitive 2026 strategy video dated 2026-08-27. The 2025 material is secondary.
2. Use the displayed IFVG availability timestamp as the event-data timestamp; do not confuse it with the source-video timestamp field.
3. Complete only fields supported by evidence. Use unclear when evidence is insufficient. Do not guess.
4. For continuation, explicitly mark manipulation as absent before continuation can be considered.
5. For pullback, explicitly mark manipulation and continuation absent. The third model remains source-underdefined and cannot pass the backtest gate yet.
6. Record the primary source video timestamp, reviewer confidence and notes for every final adjudication.
7. A draft is saved in browser local storage when available. Download the JSON backup periodically.
8. Export the CSV to reports/fede_b2026_manual_adjudication_completed.csv.

## Validation

Double-click VALIDAR_REVISION_FEDE_B2026.cmd, or run:

    py -3 fede_b2026_review_validation.py reports/fede_b2026_manual_adjudication_completed.csv

The validator now:
- Checks all 35 categorical fields against the shared schema, including pending rows.
- Requires timezone-aware candidate timestamps to match the immutable source manifest, event date and strategy window.
- Maps the 17 engine evidence dimensions into B2026Evidence and executes the fail-closed candidate gate for accepted manipulation/continuation candidates.
- Requires all common context, direction, entry, stop, break-even, take-profit and risk evidence for adjudicated_valid.
- Requires the model-specific sequence and explicit absence of all higher-priority opportunities before continuation/pullback. Daily Bias alignment is enforced conservatively for manipulation/continuation; pullback direction remains manual and cannot pass the backtest gate.
- Rejects more than one adjudicated_valid candidate for the same trading date and strategy window.
- Requires no_trade to be adjudicated_invalid with a reason.
- Keeps the pullback model blocked even when fully documented, because the source does not yet mechanically define it.
- Rejects duplicate/missing/extra events, changed/missing chart references, unresolved statuses and final adjudications without source traceability.

A complete review does not demonstrate profitability or authorize live trading. A backtest_gate=pass means only that the reviewed manipulation/continuation cases meet the evidence gate; causal fills, costs, target/stop realism and a future chronological holdout remain separate gates.

## Methodological safety

The seven cases remain unadjudicated. The seven SVGs and 35 fields are still blank. The console does not alter strategy parameters, does not create trades, does not run a backtest and does not enable broker access or live money.


## Verification

- Active template: 7 events, 35 manual fields per event, 7 exact source timestamps.
- All 35 manual fields remain blank for all seven events.
- All 17 candidate-engine review dimensions are represented in the form and covered by a schema test.
- 31 focused tests pass across template generation, console generation and validation.
- Full repository suite: 363/363 tests pass.
- The blank-template gate correctly reports 0 adjudicated, 7 pending, incomplete and blocked.


The 2026 primary video also says to leave the session after the first TP or SL; a second variable is not a second trade opportunity in the same session. The validator's one-valid-candidate-per-window rule is consistent with this. The source's trend-alignment recommendation explicitly mentions Models 1 and 2; Model 3 direction remains unresolved and manual.


## Revision v3: causal top-down context integrated

The review console now embeds the matching full-context visual chart for each of the seven priority events. These are the exact seven corresponding charts from reports/fede_b2026_visual_review/charts, not a nearest-date substitute. Each chart includes weekly, daily, 4H, 1H and 15m context.

A read-only context panel is included under each local execution chart:
- Previous completed day and week OHLC, with completeness state.
- The last completed 4H, 1H and 15m OHLC bar, close timestamp, raw candle direction and close position.
- Exact context-as-of timestamp, matched to the candidate's IFVG availability timestamp.
- A separate review-priority note explaining the geometric/multi-timeframe reason the event was selected.

Causal controls now run before the console is generated:
- Each of the seven context rows must match the exact event ID and IFVG timestamp.
- All 4H, 1H and 15m completed-bar close timestamps must be at or before the candidate timestamp. A future bar or mismatched snapshot blocks generation.
- The seven selected cases have complete previous-day and previous-week context.
- The seven events each have three completed bars available in 4H, 1H and 15m: 63/63 checked bar closes are no later than the event timestamp.
- The full-context chart paths must exist; missing context or chart assets fail closed.

Interpretation limits:
- OHLC candle direction is descriptive only; it is not a Daily Bias label or an entry rule.
- The IFVG multi-timeframe match count is a review-priority descriptor, not a Fede rule and not HTF trend confirmation.
- The execution panel shows some post-event bars for retrospective inspection. Those bars must not be used as evidence available before entry. The higher-timeframe panels use completed bars available by the event time.
- No Daily Bias, POI, model or trade outcome is auto-classified. All 35 fields for all seven cases remain blank.

The UI schema is now fede-b2026-review-console/v3; local draft storage uses a new v3 key so stale v2 drafts are not silently mixed with the expanded review interface.

Verification after this change:
- 12 focused console tests pass, including exact timestamp mapping, all seven full-context charts, future-HTF-bar rejection and snapshot-mismatch rejection.
- 367/367 full repository tests pass.
- Blank-template gate remains 0 adjudicated / 7 pending / incomplete / blocked.


## Revision acelerada: ficha objetiva de evidencia por candidato - 2026-11-29

La consola ahora carga y cruza por event_id tres archivos fuente:
- event_review_candidates_132.csv: barrido, timestamp de disponibilidad IFVG, temporalidad, zona FVG, precio de inversion, target PD/semana y conteos de FVG.
- post_event_path_diagnostics_132.csv: MFE/MAE y toque del target PD/semana.
- full_session_target_research_132.csv: pivote de sesion alternativo, distancia y toque durante la ventana.

Los tres joins requieren IDs unicos, coincidencia exacta de timestamp IFVG y reconciliacion del precio de inversion. Cualquier fuente ausente, evento duplicado o timestamp discrepante bloquea la consola.

Resultado descriptivo de los siete candidatos:
- Objetivo PDH/PDL/PWH/PWL tocado: 0/7.
- Pivote de sesion alternativo tocado: 4/7.
- El pivote alternativo no esta confirmado como objetivo de Fede y no es una se?al.
- Dos candidatos del 25/09 son del mismo barrido/ventana, en 5m y 15m; no se pueden contar como dos operaciones independientes.

La ficha se muestra en cada caso y se exporta como reports/FEDE_B2026_SEVEN_CASE_EVIDENCE_BRIEF_2026-11-29.md. Ningun campo subjetivo se autocompleta. Se conserva el estado 0 adjudicados / 7 pendientes.


Verificacion final de la revision acelerada: 15/15 pruebas enfocadas y 439/439 pruebas de todo el repositorio aprobadas. El launcher ABRIR_REVISION_FEDE_B2026.cmd regenera la consola y abre reports/fede_b2026_review_console/index.html. La adjudicacion manual sigue en 0/7 hasta que se revisen los graficos.


## Mejora de revisión guiada — 2026-11-30

La consola v3 incorpora accesos directos a 12 segmentos del video primario de Fede (27-08-2026): resumen de estrategia, prioridad de modelos, modelo 3/no-trade, contexto top-down, sweep, FVG/IFVG, ejemplos de manipulación y continuación, gestión break-even, límite de una operación por ventana y riesgo.

Estos timestamps son referencias de reglas generales. No son timestamps del mercado ni prueban que el video muestre alguno de los siete candidatos. El campo source_video_timestamp permanece vacío y requiere verificación visual del revisor. Se advierte que los subtítulos son automáticos.

La consola también marca en ambas fichas el conflicto de dos candidatos del 25-09-2026 dentro de la misma ventana NY AM, mostrando sus temporalidades y timestamps. No selecciona automáticamente cuál tiene prioridad ni permite interpretar ambos como operaciones independientes; la regla de una operación por ventana sigue vigente.

La mejora no cambia el motor, no genera señales y no rellena ninguno de los 35 campos manuales.
