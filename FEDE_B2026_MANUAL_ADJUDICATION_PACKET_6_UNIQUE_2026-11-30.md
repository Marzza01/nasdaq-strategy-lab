# B-2026 — paquete de adjudicación manual deduplicado

Fecha: 2026-11-30

## Resultado

- Filas fuente: 7
- Eventos únicos: 6
- Grupos con temporalidades alternativas: 1
- Campos de decisión manual: 35
- Campos de decisión ya completados: 0

## Orden de revisión

| Prioridad | Fecha | Penetración ET | Clase cronológica | TF principal / alternativas | Contexto causal |
|---:|---|---|---|---|---|
| 1 | 2026-06-03 | 09:50 | same_window_same_bar_reclaim | 1m / 1 | causal_context_and_level_mapping_complete |
| 1 | 2026-10-07 | 10:26 | same_window_same_bar_reclaim | 1m / 1 | causal_context_and_level_mapping_complete |
| 1 | 2026-10-14 | 08:36 | same_window_same_bar_reclaim | 1m / 1 | causal_context_and_level_mapping_complete |
| 2 | 2026-07-31 | 10:07 | same_window_delayed_reclaim | 5m / 5 | causal_context_and_level_mapping_complete |
| 3 | 2026-08-07 | 08:31 | cross_window_or_outside_penetration | 5m / 5 | causal_context_and_level_mapping_complete |
| 3 | 2026-09-25 | 01:32 | cross_window_or_outside_penetration | 5m / 5;15 | causal_context_and_level_mapping_complete |

## Regla de deduplicación

Los candidatos 5m y 15m del 25 de septiembre comparten el mismo barrido, nivel y recuperación. Se conservan en un único caso de revisión, con ambas temporalidades documentadas. No se cuentan como dos operaciones.

## Instrucciones de adjudicación

1. Abrir el gráfico asociado y contrastarlo con la estrategia definitiva 2026 y las lecciones fuente.
2. Registrar Daily Bias desde estructura y contexto, no desde color de vela o PDCC aislado.
3. Verificar liquidez externa, POI y reacción, modelo de oportunidad e IFVG con cierre de cuerpo.
4. Identificar objetivo real y confirmar entrada, stop, regla BE y TP con timestamps disponibles en ese momento.
5. Si un elemento no está claro o no existe evidencia suficiente, marcar no-trade/pendiente; no rellenar por inferencia.

El paquete conserva todos los campos de decisión vacíos. La creación del paquete no constituye adjudicación, señal ni backtest.

## Archivos

- reports\fede_b2026_manual_adjudication_packet_6_unique_2026-11-30.csv
- reports\fede_b2026_manual_adjudication_packet_summary_2026-11-30.json
- fede_b2026_manual_adjudication_packet.py
- test_fede_b2026_manual_adjudication_packet.py


## Integridad del paquete (2026-12-01)

El generador ahora falla de forma cerrada si las filas de temporalidades alternativas difieren en fecha, ventana candidata, dirección, nivel/precio de liquidez o timestamp de recuperación. También exige que el `event_id` del contexto temporal coincida con el evento primario elegido para el gráfico y la plantilla manual. Dos pruebas de regresión verifican las discrepancias de dirección y de gráfico/contexto. Esta es una protección de ingeniería, no una regla adicional atribuida a Fede.


## Cobertura HTF verificada (2026-12-03)

Consultar FEDE_B2026_HTF_CONTEXT_COVERAGE_2026-12-03.md y el CSV asociado antes de completar Daily Bias. El caso del 03-jun tiene una sola semana previa completa (W22, cuatro sesiones); no se puede revisar una secuencia de swings semanales con esa muestra. Los otros cinco tienen seis semanas previas. Ning?n campo de adjudicaci?n se rellena autom?ticamente.


## Engineering audit - single FVG and liquidity target (2026-12-03)

Source wording retained: the model seeks one clear FVG on the path to the liquidity objective; if several appear, change timeframe to find a clear reading. The source does not define a numeric algorithm for visual clarity, nor does it define untouched versus partially mitigated as an exact equivalent. Do not convert geometric counts into automatic source-rule passes.

The existing engineering target proxy chooses the nearest favorable previous-day/week high for longs, or low for shorts. This is a reproducible candidate generator, not the full source rule for selecting relevant liquidity; external swings and visual relevance still require review. Always check whether a proposed target was already reached before the IFVG became available. If it was, mark for manual reassessment; do not silently replace it.

The 2026-07-31 candidate's previous-day-high proxy (28410.00) had already been reached at 18:03 ET on the electronic session beginning 2026-07-30. The next same-side prior-week-high candidate (29363.50) was untouched, but the path contained 2-5 untouched geometric FVG zones depending on timeframe 1/2/3/5/15m. No automatic target switch or rejection is authorized. Across six unique primary sweeps, all six selected timeframes have exactly one untouched geometric FVG under the current engineering definition. The 2026-09-25 later 15m variant has one geometric FVG, touched but not fully filled. All remain visual-review-only; September 25's two timeframes are one sweep event.

Reproducible outputs: FEDE_B2026_TARGET_FVG_PATH_AUDIT_2026-12-03.md; fede_b2026_target_fvg_path_audit.py; test_fede_b2026_target_fvg_path_audit.py; reports/fede_b2026_target_inventory_2026-12-03.csv; reports/fede_b2026_target_fvg_path_audit_2026-12-03.csv; reports/fede_b2026_target_fvg_path_audit_2026-12-03.json.


## Structure/POI evidence packet (2026-12-03)

The initial 15m/1h/4h-only inventory contained 254 confirmed pivot records and 114 range pairs across the six primary events. The review has now been extended to completed 1D and 1W context bars, preserving causal confirmation at the close of the right-hand confirmation candle. After deduplicating daily/weekly context once per event and snapshot, the final inventory contains 324 pivot candidates and 137 candidate range pairs across 1W/1D/4H/1H/15m (70 daily/weekly pivot records and 23 daily/weekly range pairs). These are candidate-generation sensitivities, not source-defined external ranges or protected swings. No range, structure label, Daily Bias or protected swing has been selected.

The conservative FVG-only POI evidence screen yields three candidates for manual inspection:
- 2026-07-31: 5m zone 28108.00-28109.00, formed 2026-07-30 13:00 ET, first contact 2026-07-31 10:11 ET, directional exit 10:12 ET
- 2026-09-25: 4h zone 30870.75-30997.50, formed 2026-09-23 14:00 ET, first contact 2026-09-25 02:07 ET, directional exit 02:08 ET
- 2026-10-07: 5m zone 31269.00-31298.50, formed 2026-10-07 07:10 ET, first contact 10:26 ET, directional exit 10:27 ET, with 38 prior touch minutes but no prior far-edge reach or timeframe-body close beyond

This conservative screen is engineering evidence only. It does not establish a valid Fede POI; order blocks, breakers and other POI types are not covered. The 2026-06-03, 2026-08-07 and 2026-10-14 events have no candidate under this FVG-only screen, which is not proof that no other POI exists.

The 2026-06-03 case has only one prior completed weekly candle (W22, four sessions), so no weekly swing sequence can be adjudicated. The 2026-09-25 1m candidate at 09:31 ET and 2026-10-07 1m/2m/3m candidates at 09:38-09:39 ET must be reviewed before accepting later priority variants. Seven formal Fede source-review questions remain pending; ten storyboard preview sheets are indexed at 320x180, but exact labels and full audio are not verified.

Reproducible files: FEDE_B2026_STRUCTURE_POI_ADJUDICATION_2026-12-03.md; fede_b2026_structure_poi_adjudication_packet.py; test_fede_b2026_structure_poi_adjudication_packet.py; reports/fede_b2026_structure_pivot_candidates_2026-12-03.csv; reports/fede_b2026_structure_range_candidates_2026-12-03.csv; reports/fede_b2026_fvg_poi_candidates_2026-12-03.csv; reports/fede_b2026_structure_poi_case_summary_2026-12-03.csv; reports/fede_b2026_structure_poi_adjudication_2026-12-03.json.


## Structure/POI evidence packet (2026-12-03) - final deduplicated counts

A quality-control pass found that the first 1D/1W expansion repeated the same completed context pivots for each intraday timeframe/width record. Those preliminary counts (674 pivots / 252 range pairs) are superseded and must not be used. The final packet deduplicates 1D/1W context once per event and snapshot: **324 confirmed pivot candidates and 137 candidate range pairs** across 1W/1D/4H/1H/15m. Of these, 70 are daily/weekly pivot records and 23 are daily/weekly range pairs. The original 15m/1H/4H inventory remains 254 pivots and 114 range pairs.

The six-event visual gallery now embeds the candidate pivot table, all candidate range pairs (collapsed by default), the three conservative FVG-POI evidence candidates, and links to the CSV inventories. It verifies six unique events, seven source chart IDs, and 210 manual decision fields still blank. The gallery is evidence-only; no Daily Bias, external range, protected swing, POI, model or trade is selected.

Visual review gallery: reports/fede_b2026_manual_review_6_unique/index.html (six unique events, seven causal chart IDs, candidate HTF pivots/ranges and FVG-POI evidence embedded).


## Visual chronology triage ? 2026-12-04

The seven at-IFVG chart rows were visually reviewed and deduplicated to six events. One event (2026-07-31) has distinct in-window penetration/reclaim before IFVG; three are same-bar ambiguous; two have penetration outside the candidate window. The 2026-09-25 5m/15m alternatives are one event. No source-specific decision fields were filled. See `FEDE_B2026_SIX_EVENT_VISUAL_CHRONOLOGY_TRIAGE_2026-12-04.md`.
