# Fede ? matriz maestra vigente de metodolog?a y herramientas (v45)

**Corte:** 9 de diciembre de 2026. **Alcance:** Fede exclusivamente; Fabio y Mixta pausados.

**Estado global:** PARTIAL_RESEARCH / INTEGRATION_PENDING / B2026_BLOCKED. Esta matriz es la lectura vigente; v44 y sus addenda quedan como historial, no se reescriben. No se eleva el estado global por tests ni por n?mero de detectores. VERIFIED exige fuente primaria revisada, especificaci?n reproducible, implementaci?n inspeccionada y pruebas.

## Estados

SOURCE_CLOCK_VERIFIED: confirmaci?n visual del horario, sin autorizaci?n de ejecuci?n. MANUAL_REVIEW_IMPLEMENTED: herramienta de revisi?n funcional, no decisi?n fuente automatizada. PARTIAL: evidencia o software parcial. DOCUMENTED_ONLY: fuente documentada, integraci?n no demostrada. BLOCKED_SOURCE / BLOCKED_INTEGRATION: bloqueo expl?cito.

## Matriz de trabajo

| Componente | Estado | Evidencia/alcance | Herramientas | Bloqueo o criterio pendiente |
|---|---|---|---|---|
| Horario NY AM y Asia PM | SOURCE_CLOCK_VERIFIED | 108 ? 09:30?11:00 y 20:00?21:30 NY; prep 15 min. Solo clasificaci?n de reloj. | fede_2026_source_schedule.py; fede_2026_session_migration_audit.py | Migraci?n de identificadores y calendario de futuros; Asia AM hist?rica no autorizada. |
| Geometr?a FVG / IFVG | PARTIAL | 101, 123, 127?129 ? FVG estricto de tres velas; inversi?n hist?rica por cierre. | fede_2026_ifvg.py | Cuerpo/mecha y primera se?al elegible 2026 no adjudicados. |
| Liquidez externa/interna y sweeps | PARTIAL | 104, 110, 114, 117 ? Inventarios de niveles y recuperaci?n causal; contexto de 2573 inversiones. | fede_liquidity_events.py; fede_2026_asia_pm_unfiltered_context.py | Selecci?n relevante, criterio de barrido/recuperaci?n por TF y protected swing. |
| Swings, BOS/MSS/CHoCH | PARTIAL | 105, 118 ? Confirmaci?n, mecha/cierre y estructura geom?trica. | fede_causal_swing_break_audit.py; fede_2026_asia_pm_structure_context.py; fede_protected_swing_source_protocol.py | Swing protegido y selecci?n estructural del creador. |
| HTF y Daily Bias | PARTIAL | 104, 114, 119 ? Bias hist?rico separado; contexto 15m/1H/4H y sensibilidad. | fede_daily_bias_2025.py; fede_2026_htf_alignment.py; fede_2026_asia_pm_multisession_htf.py | Causalidad y jerarqu?a discrecional 2026; no veto universal. |
| SMT NQ/ES | PARTIAL | 111?112 ? Comparaci?n causal de niveles/pivotes y disponibilidad. | fede_smt_pivot_audit.py; fede_2026_asia_pm_smt_swings.py | Selecci?n de pivotes, expiraci?n y uso por modelo. |
| CISD | PARTIAL | 106, 125?126 ? Anclas alternativas y orden temporal. | fede_cisd_anchor_sensitivity.py; fede_context_rules.py | Ancla exacta y necesidad 2026 no confirmadas. |
| POI FVG, ciclo de vida y reacci?n | PARTIAL | 113?117, 126, 133 ? Cobertura actual 5/15/30/60m, previa 15/30/60/240m y Daily disponible. | fede_2026_asia_pm_poi_targets.py; fede_2026_asia_pm_poi_30m.py | Reacci?n vs contacto y elecci?n de zona; no TF universal. |
| OB, Breaker, Reject Block | PARTIAL | 102?103 ? Anclas y gate de fuente; no detector Breaker certificado. | fede_zone_anchor_review.py; fede_ob_cisd_anchor_separation.py; fede_breaker_source_gate.py | Definici?n visual, invalidaci?n, relaci?n Reject Block y OB. |
| VPR/BPR | BLOCKED_SOURCE | 102 ? Inventario literal de captions. | fede_vpr_bpr_caption_inventory.py | Significado, equivalencia y geometr?a sin resolver. |
| Recorrido y FVG ?nico | PARTIAL | 120?126 ? Recorrido y alternativas causales de origen/mitigaci?n; gate manual. | fede_ifvg_path_gate.py; fede_2026_asia_pm_preinversion_path.py; fede_2026_asia_pm_local_leg_path.py | Leg y FVG seleccionado, claridad visual; no escoger por frecuencia. |
| Objetivo final/intermedio | PARTIAL | 127?129, 134 ? 2571/2573 con alg?n precio no alcanzado en inventario fusionado; pares de referencias. | fede_2026_asia_pm_1m_target_references.py; fede_2026_asia_pm_expanded_target_path.py | Jerarqu?a, calidad y selecci?n final; no inferir BE. |
| M1 manipulaci?n | PARTIAL | 128, 132 ? Ejemplo 17 ago: POI 30m/objetivo 1m compatibles. | fede_2026_m1_poi_target_crosscheck.py | Dos IFVG simult?neos; m?ximos y primer disparador sin adjudicar. |
| M2 continuaci?n | PARTIAL | 127, 132 ? Ejemplo 19 ago: POI 5m, IFVG 1m, nivel intermedio 1m y objetivo 5m. | fede_2026_m2_poi_target_crosscheck.py | Liquidez seleccionada, recorrido y presupuesto de sesi?n; posible M1 previo. |
| M3 retroceso | PARTIAL | 129?132 ? Ejemplo 20 ago: POI 5m, disparador mostrado 30s. | fede_2026_m3_poi_target_crosscheck.py; fede_2026_subminute_coverage.py | Datos originales subminuto ausentes; no sustituir por 1m; fallback. |
| Precedencia y abstenci?n | MANUAL_REVIEW_IMPLEMENTED | 101, 131?132 ? Evidencias fechadas, presupuesto, d?a, oportunidades anteriores y datos; 2573 pendientes. | fede_2026_scenario_precedence.py; fede_2026_model_review_contract.py | Adjudicaci?n real por sesi?n, empate/missed, automatizaci?n; no autorizaci?n. |
| SL y TP | MANUAL_REVIEW_IMPLEMENTED | 107, 136 ? Geometr?a manual swing/IFVG/POI, buffer expl?cito y R:R. | fede_day17_19_execution_review.py | Buffer/stop/target fuente y umbral de calidad sin confirmar. |
| Sizing y costes MNQ | MANUAL_REVIEW_IMPLEMENTED | 107, 135?136 ? Presupuesto exacto, contratos enteros, costes y BE te?rico. | fede_b2026_execution_spec.py; fede_management_cost_review.py | Base monetaria, especificaci?n de contrato/broker y fills. |
| Market/limit y parciales | MANUAL_REVIEW_IMPLEMENTED | 136 ? Una entrada completa suministrada; parciales de salida y comisiones. | fede_day17_19_execution_review.py | Entrada parcial, ciclo de ?rdenes, sizing Forex y sincronizaci?n de stop. |
| BE y modificaci?n de stop | MANUAL_REVIEW_IMPLEMENTED | 135 ? Touch, decisi?n, solicitud, confirmaci?n, salida diferenciadas. | fede_2026_management_event_review.py | Destino y disparador fuente; m?ltiples cambios/rechazos; no broker. |
| Datos subminuto | PARTIAL | 130 ? 173207 velas 30s agregadas de 10s; 942 prefijos Asia reconciliados. | fede_2026_subminute_coverage.py | Original M3 no cubierto; autenticaci?n de proveedor y resoluci?n. |
| Riesgo de sesi?n y guardrails | PARTIAL | 107, 108, 131 ? Guardrails de referencia y presupuesto por sesi?n; no ?rdenes. | Fede/Research_Package_v14/Docs Modelo de Fede/fede_2026_risk_guard.py; Fede/Research_Package_v14/Docs Modelo de Fede/fede_2026_strategy_guard.py | Migraci?n Asia PM y esquema de ra?z/v14, riesgo agregado. |
| Motor B-2026 | BLOCKED_INTEGRATION | 108, 131, 136 ? Plantilla manual, simulaci?n de bracket y guardas existentes. | fede_b2026_execution_spec.py; fede_b2026_bracket_replay.py; fede_b2026_scenario_replay.py | IFVG definitivo, adjudicaci?n, horario y reconciliaci?n de esquemas; sin backtest aprobado. |
| Validaci?n de rendimiento | BLOCKED_INTEGRATION | 36, 41 (lecciones); 131?136 ? Herramientas de revisi?n y simulaci?n, no rendimiento confirmado. | fede_b2026_bracket_replay.py; fede_integrated_case_review.py | Muestra ciega, costes, holdout, verificaci?n independiente y evitar lookahead. |
| Variantes hist?ricas 2024/2025 | PARTIAL | 78?102, 107 ? Reglas y planes versionados; Turtle Soup, Rebalance, Unicorn y Forex SMC/ICT documentados. | fede_2025_bootcamp_bias_guard.py; fede_ifvg_path_gate.py | Geometr?a exacta, pruebas independientes y no trasplantar a 2026. |
| Equilibrium, quarter theory, Midnight Open | PARTIAL | Day 20/30/4 ? Contexto OHLC y TF, fuentes hist?ricas documentadas. | fede_context_features.py; fede_additional_timeframes.py | Config. exacta e indicadores propietarios; no equivalencia autom?tica. |
| Noticias, disciplina, journal y plan | DOCUMENTED_ONLY | Day 24/27/29/31/33/37 ? Fuente hist?rica: Forex Factory y Notion; abstenci?n y proceso. | No verificaci?n de integraci?n | Filtro 2026, calendario, plantilla y reproducci?n de rutina no certificada. |
| Software hist?rico y copia de cuentas | DOCUMENTED_ONLY | Day 4/19/40; 107, 136 ? TradingView, FX Replay, Notion, MetaTrader, Investing.com, NinjaTrader y Apex Copier nombrados en fuentes. | No verificaci?n de integraci?n | No instalaci?n/replicaci?n; versiones, preset, conexi?n Tradovate/Rithmic, identidad Position Sizer y condiciones vigentes pendientes. |

## Fuentes, herramientas y criterios de cierre

Ver Fede_Source_Coverage_Matrix_v41_2026-12-09.md para el ?ndice de las 50 lecciones; 27/27 revisiones ASR de playlist y 50/50 informes individuales, no auditor?a audiovisual integral. Las fuentes hist?ricas no son defaults 2026. Conservar cada variante y su evidencia en v44 y MASTER_AUDIT, no reducir las metodolog?as a estas filas agregadas.

Las 28 filas son categor?as de cobertura, no un denominador de avance porcentual. La lista de m?dulos es evidencia representativa, no equivalencia con todos los programas de terceros. Los seis campos de ejemplo pendientes en secci?n 132 y los otros 17 con bloqueos deben permanecer abiertos. Confirmar datos subminuto original o declarar no reproducible; resolver IFVG/path y adjudicaci?n antes de migrar el motor.

## Validaci?n

Regresi?n del c?digo en 54d686953c8d5adc3cd85dfd832e7b61f20be043: 1650 pruebas ra?z (253 m?dulos) y 151 pruebas v14 (4 m?dulos), 1801 ?nicas aprobadas, 0 fallos, 0 errores, 0 omitidas. Un lote agot? 150 s; los 15 m?dulos se repitieron individualmente y aprobaron. Sin doble conteo. Entorno .venv existente; no nueva restauraci?n independiente. Se excluyen copias hist?ricas y duplicadas, no m?dulos activos. Reporte: reports/fede_full_regression_2026-12-09.json.

Sin nuevas operaciones, se?ales, backtests o claims de rentabilidad. No se ha modificado el motor ni el c?digo de Fabio.

## Addendum ? IFVG source chronology (section 138)

M2 IFVG annotation chronology correction: 10 newly inspected samples, IFVG label visible 17:43, first sampled short tool 17:50/51 while body remains above edge, later visible body beyond 17:52. Supersedes inference tool followed body close; neither wick acceptance nor universal body-close confirmed. 23 focused tests passed; gates unchanged. See Fede_2026_M2_IFVG_Annotation_Sequence_v1_2026-12-09.md.

## Addendum ? historical IFVG visual support (section 139)

Day28 original 1080p video recovered; 16 inspected samples. Written historical close-beyond definition visible at 02:44/49; March12 15m wick beyond far edge with body inside marked zone (6 readings, one event). Caption referent/audio unresolved; no universal tolerance or rule transfer to 2026. Historical full human-verification and 2026 gate unchanged. 20 focused existing tests passed. See Fede_Day28_IFVG_Primary_Visual_Reconciliation_v2_2026-12-09.md.

## Addendum ? source path distinction (section 140)

Day28 primary path review: 17 sampled frames, March13 short example one marked gap before upper sweep; March12 3m rejection with two zones before lower sweep, retained rectangles in 5m not proof of native gaps or accepted alternative. Supports prior-leg vs post-entry path distinction already identified section 121. Exact origin, one-or-two caption/audio, lifecycle and selection pending. 20 existing focused tests passed; no source promotion. See Fede_Day28_Pre_Sweep_Path_Primary_Visual_Review_v1_2026-12-09.md.

## Addendum ? manual approach review (section 141)

Historical Day28 pre-sweep structural review contract: manually selected origin, swept level, exact trigger, full pre-sweep triplets, separate sweep-bar/post-sweep formations, separate target roles, causal cutoff and clarity. Eight new tests, 28 focused tests passed. Both original source case assertions remain null. Conservative engineering conventions only; no B-2026 integration. See Fede_Day28_Pre_Sweep_Structural_Review_Contract_v1_2026-12-09.md.

## Addendum ? M1 swing identity boundaries (section 142)

M1 swing identity review: 4 new frames and 6 rechecked. 09:27 cursor vicinity supports candidate not explicit selection; 09:10 first breach 09:25, 09:27 first breach 09:30, 09:30 extreme first breach 09:31 without confirmed high pivot. Historical 09:26/31 gap formations before/after/on candidate first breaches; strict pre-sweep-only convention cannot be transferred as source rule. 16 focused tests passed (2 new). See Fede_2026_M1_Swing_Identity_and_Approach_Boundaries_v1_2026-12-09.md.

## Addendum ? Day13 liquidity selection (section 143)

Day13 primary visual reconciliation: recovered original 1080p video; 14 inspected samples (12 usable, 2 transitions). Written wick definition and broader caption discussion distinguished; marked 4h MSS wick before body break, Feb20-21 15m body beyond and 1h wick beyond, inducement/POI relational evidence. Exact timeframe mapping and audio unresolved; existing reclaim proxy not universal. 26 existing focused tests passed. No detector changes or 2026 promotion. See Fede_Day13_Liquidity_Sweep_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## Addendum ? Day09 structural scope (section 144)

Day09 primary visual reconciliation: 13 samples; written close criterion and conflicting BOS terminology distinguished from continuation/MSS drawing. February 4H wick-before-close MSS visually compatible with Day13 (not independent). Creator-low role supported by ASR, internal/external schematic and unusual-displacement exception documented; exact selection and thresholds unresolved. 30 existing focused tests passed. No detector change or 2026 promotion. See Fede_Day09_Structure_Breaks_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## Addendum ? integrated historical structural review (section 145)

Historical Day09/13/28 integrated structural review: selected creator/extreme geometry, frozen external range, internal reference, strict penetration/close, manual displacement, existing pre-sweep IFVG review and comparison of availability clocks. Nine new tests; 58 focused tests passed. Source labels/actual case assertions null, no internal promotion or verified common feed; B-2026 unchanged. See Fede_Day09_13_28_Integrated_Structural_Review_v1_2026-12-09.md.

## Addendum ? Day26 SMT lifecycle (section 146)

Day26 primary visual reconciliation: original 1080p recovered, 17 inspected samples (16 usable). MNQ/MES micro families visible; Feb21 MNQ 3m protected-high context, two SMT endpoints, local break, second POI and target crossed. Feb21 MNQ vs March7 MES at 17:15/20 explicitly unsynchronized viewport/TF. Objective expiry supported by ASR plus visible target crossing; protected-swing lifecycle, exact endpoint and pairing still unresolved. 53 focused tests passed; no detector change or 2026 promotion. See Fede_Day26_SMT_Protected_High_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## Addendum ? historical SMT lifecycle review (section 147)

Historical Day26 SMT lifecycle contract: aligned selected cross-index references; prior penetration guard; separate first/second penetration, objective-touch candidate, protected reference penetration/close and comparison objective. Same-clock ordering unresolved. Nine new tests; 48 focused tests passed. Original source case and protected lifecycle remain unadjudicated; no execution integration. See Fede_Day26_SMT_Lifecycle_Review_Contract_v1_2026-12-09.md.

## Addendum ? July checklist variant and TradePath (section 148)

July checklist protected-low visual reconciliation: 21 nominal samples, positive July3 1m sweep and 5m marked POI; negative July11 hypothetical buy rejection during short context, not independent long trade. Four written checklist items vs five with DOL in July11; SMT management context. TradePath journal UI directly visible, DOCUMENTED_ONLY, exact integration unverified. Protection timing/symmetry/lifecycle unresolved; H264 seek warnings/no exact PTS. 39 existing focused tests passed. See Fede_2025_Checklist_Protected_Low_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## Addendum ? local journal coverage and checklist variant (section 149)

Historical journal/TradePath coverage: eight observed functions audited; local MNQ day/trade record validation, no-trade reason, separate ideal trade, exact supplied fill accounting and final net R only for fully closed position with supplied risk. Versioned protected-low/DOL addendum preserves six pending cases. Seven new tests; 35 focused tests passed. Persistence/UI/vendor integration and other instruments pending; no source promotion. See Fede_Historical_Journal_and_Checklist_Review_v1_2026-12-09.md.

## Addendum ? local journal persistence (section 150)

SQLite local journal persistence v1: validated inputs and review snapshots, append-only revisions, explicit reasons, optimistic conflict checks, reserved trade IDs, atomic rollback, history and integrity checks. Nine new tests; 29 focused tests passed. Two initial test cleanup errors corrected via explicit closure of auxiliary connections. No actual journal DB created; default path ignored. UI, account namespaces, migration, encryption/backup and source fidelity pending; no B-2026 promotion. See Fede_Local_Journal_Persistence_v1_2026-12-09.md.

## Addendum ? offline journal interface (section 151)

Offline Tk journal UI v1: four tabs, day/context form, technical JSON supplied MNQ trades, preview, explicit save, correction reason/history and listing. Six new tests; 35 focused passed; separate native Windows Tk9 smoke passed on temporary synthetic data, hidden root. Fixed initial syntax and absent-vs-null roundtrip. No actual DB created, visual layout not human-reviewed; guided fill form, backup, source fidelity pending. See Fede_Local_Journal_Offline_Interface_v1_2026-12-09.md.

## Addendum ? Day33 journal property coverage (section 152)

Day33 original Notion journal recovered at 720p after 1080p HTTP403, 12 sampled frames. 17 visible properties mapped (6 covered/11 partial), calendar pending. March10 no-trade A+/RRR and March12 loss A+/RRR prove separation from realized R; March13 IFVG tag conflicts with correction mentioning absent IFVG/CISD, trigger unresolved. 35 existing focused tests passed. No schema change or source promotion. See Fede_Day33_Journal_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## Addendum ? independent opportunity review (section 153)

Day33 independent opportunity review: source/simulation/personal origin, reported disposition, field evidence clocks, grade, reported vs planned RRR, risk percent, time, typed chart refs and ideal/trigger review. No actual fill or P&L inference. Four documentary source summaries remain unadjudicated. Nine new tests; 44 focused passed. SQLite/UI v1 unchanged; persistence pending. See Fede_Day33_Independent_Opportunity_Review_v1_2026-12-09.md.

## Addendum ? Day32 contextual/local objectives (section 154)

Day32 DOL review: 14 sampled frames supplement earlier 20-frame review. Original written daily IRL/ERL and intraday subset, local Jan14 nearby target drawing, Feb daily expectation even without full high reach; nine-item historical A+ overlay visually corroborated. Daily/context and local targets separate; exact selection, ranking, audio and OHLC mapping unresolved. 24 existing focused tests passed. No 2026 promotion. See Fede_Day32_DOL_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## Addendum ? manual contextual and local objective review (section 155)

Contextual objective review: separate manual DOL point/zone, intermediate and final point roles, identities, formation/availability/selection clocks, late-evidence flags, directional thresholds vs OHLC overlap, completeness and local geometry. Ten new tests; 34 focused tests passed. No target rank or mandatory DOL, five source-case assertions null, no 2026 execution promotion. See Fede_Contextual_Objective_Review_Contract_v1_2026-12-09.md.

## Addendum ? Day22 replay reference identity (section 156)

Day22 PDCC/DOL replay review: 20 additional samples supplement 26 prior. Feb10 21415 and Feb4 21240.75 levels retained before advance; Feb12 penetrates Feb11 21669.50, not earlier lows; Feb11 annotation first observed after advance/rewind. Exact ex-ante target unresolved. March optional PDH sweep example visually supported; PDCC component not full bias. 57 existing focused tests passed. No detector changes or 2026 promotion. See Fede_Day22_PDCC_DOL_Replay_Identity_Reconciliation_v1_2026-12-09.md.

## Addendum ? 2026 target drawing roles (section 157)

Definitive 2026 target drawing reconciliation: 12 reused samples, seven drawing states. M1 target changes from beyond to before marked low; M2 distances revised and separate intermediate visible; M3 native 30s drawing revised relative to upper line, narration aims at unreached POI/FVG. Local touch availability 09:39 M1, 09:49 intermediate/09:50 final M2, 09:56 M3 upper. No exact decision selections, daily DOL, orders or fills inferred. Four new tests; 27 focused passed. See Fede_2026_Target_Drawing_Role_Reconciliation_v1_2026-12-09.md.

## Addendum ? M3 destination POI review (section 158)

M3 destination POI review: 955-minute session and nested 115-minute morning prefixes, NQ 16/MNQ 14 unreached-ahead TF identities vs 3 each in morning. Unique containing candidate bearish 3m available 09:51 at 09:48 local high in both, source identity null. Separate manual reaction/destination roles and completed reach/overlap clocks. Seven new tests; 28 focused passed. No 30s synthesis, raw prices, ranking or 2026 promotion. See Fede_2026_M3_Destination_POI_Review_v1_2026-12-09.md.

## Addendum ? M3 destination visual reconciliation (section 159)

M3 destination visual reconciliation: 18 new cached-video samples reveal actual 30s?3m?1m?30s transition, 3m line moved near candidate lower edge (MNQ estimated +0.137pt, max fit residual 0.95px). 09:48 minute high equals candidate lower edge in both local Nasdaq datasets; first overlap known 09:56, far edge not observed through 10:05. Retrospective annotation, no ex-ante selection or mandatory 3m rule. Three new tests; 26 focused passed. See Fede_2026_M3_Destination_Visual_Reconciliation_v1_2026-12-09.md.
