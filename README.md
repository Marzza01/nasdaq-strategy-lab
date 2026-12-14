> Current Fede status: see GitHub Issue #1 (latest master checkpoint). Repository reorganization: see GitHub Issue #2 and branch `chore/repository-reorganization`. Historical dated sections below are research snapshots, not the current status.

- Execution acceleration protocol: docs/reference/methodology/METHODOLOGY_EXECUTION_ACCELERATION_2026-12-04.md (Fede -> Fabio -> Mixed; max two active tasks; preserve queued evidence; checkpoint and commit each bounded work block).
- Fabio NASDAQ Effort: docs/reference/fabio/FABIO_NASDAQ_EFFORT_NAME_RECONCILIATION_2026-12-04.md keeps the IQCapital label, vendor Deep-M Effort (NQ) and My Signature Deep Effort separate until an alias/version mapping is verified.
- Fabio Deep Effort: docs/reference/fabio/FABIO_DEEP_EFFORT_SIDE_EFFORT_STUDY_2026-12-04.md adds executed bid/ask reward-asymmetry diagnostics and causal VSA sensitivity; no passive-absorption proof or proprietary Deep Effort reproduction.
# Nasdaq Strategy Lab

## Repository map — reorganization branch

**[Abrir mapa de acceso por modelo y recurso](docs/navigation/README.md)** — código, pruebas, reportes, fuentes y documentación, con enlaces directos a los archivos actuales.

- Current repository organization and migration status: `docs/README.md`, `docs/architecture/` and `docs/architecture/REORGANIZATION_STATUS_2026-12-14.md`.
- Current full tracked-file inventory: `docs/architecture/REPOSITORY_INVENTORY_2026-12-14.csv`.
- Root research notes are now preserved under `docs/reference/`; legacy root paths point to their canonical copies.

- Continuity and operating rules: CONTINUITY.md and AGENTS.md.
- Master Fede progress: GitHub Issue #1.
- Complete migration/source inventory: docs/REPOSITORY_COMPLETENESS_AUDIT_2026-12-07.md.
- Fede active package: Fede/Research_Package_v14/Docs Modelo de Fede/.
- Bootcamp transcript library: Fede/Bootcamp_50_Lessons/BOOTCAMP_50_LECCIONES_TRANSCRIPCIONES_2026-12-07.zip.
- Source archive reconciliation: Fede/Source_Library/.
- Local market-data hashes: docs/LOCAL_DATASET_MANIFEST_2026-12-07.csv.
- Git bundle audit: docs/GIT_BUNDLE_AUDIT_2026-12-07.csv.

The complete Bootcamp ZIP and original v14 ZIP are versioned here. Extracted VTT/TXT folders, raw market datasets, the 118 Git bundle backups and the separate definitive-2026 raw strategy VTT remain local on D: and are documented by hashes/manifests.

## Canonical project architecture — exactly three top-level models

1. **Fede-inspired** — the project-level model based on Fede's methodology (legacy research label: **B**).
2. **Fabio-inspired** — the project-level model based on Fabio's methodology (legacy research label: **A**).
3. **Hybrid (Fede + Fabio)** — the third project-level model, combining only independently validated elements from the first two (legacy research label: **C**).

**Important distinction:** Fede's definitive-2026 M1 (opening manipulation), M2 (expansion/continuation) and M3 (retracement fallback) are setup scenarios inside the Fede methodology. They are not three additional project-level models. Fabio's individual tools and method families are likewise components of the Fabio-inspired model, not separate project-level models.

- Fabio Deep Effort: docs/reference/fabio/FABIO_DEEP_EFFORT_VSA_FEATURE_MODULE_2026-12-04.md adds source-bounded VSA effort/result observations and a POI/bias/retest/timing gate for manual review; thresholds remain caller-supplied and no signals are generated.

- Fede 2026 HTF: docs/reference/fede/FEDE_2026_HTF_TREND_ALIGNMENT_GATE_2026-12-04.md adds a conservative, manually annotated 1H/4H/15m alignment gate for M1/M2; M3 stays manual and historical PDH/PDL is not imported.
- Fabio NQ drift management: docs/reference/fabio/FABIO_NQ_DRIFT_BOX_TRAIL_MANAGEMENT_2026-12-04.md encodes the documented second-box risk-to-zero and subsequent prior-box trail as a manual-input review; box geometry remains unverified.
- Fede 2025 Daily Bias: docs/reference/fede/FEDE_2025_DAILY_BIAS_VERSIONED_CALCULATOR_2026-12-04.md implements the historical completed-Daily-close vs prior-day-high/low rule; it is explicitly excluded from the definitive 2026 model.
- Fabio ORB/IVB: docs/reference/fabio/FABIO_ORB_IVB_PATH_AUDIT_2026-12-04.md separates breakout/acceptance/return events and audits the source-described bullish VAL-to-POC Model 1 reload interval; one NQ session only, no qualified retest or signal.
- Fabio IVB source reconciliation: reports/fabio_orb_ivb_source_reconciliation_2026-12-04.json distinguishes Model 1 VAL-to-POC location, Model 2 orderflow confirmation and in-range mean reversion; proprietary thresholds/formulas remain open.
- Fede structure: docs/reference/fede/FEDE_CAUSAL_SWING_BREAK_AUDIT_2026-12-04.md inventories 151 wick-vs-close observations across six events without selecting causal swings, internal/external scope or BOS/CHoCH labels.
- Fede Protected High/Low: docs/reference/fede/FEDE_PROTECTED_SWING_SOURCE_PROTOCOL_2026-12-04.md separates the Day26 Protected High, 2025 Protected Low and objective-expiring SMT confluence; protected-swing lifecycle remains manual.
- Fede OB/CISD: docs/reference/fede/FEDE_OB_CISD_ANCHOR_SEPARATION_2026-12-04.md separates Day18 Order Block zone geometry from Day34 CISD reference-anchor variants; neither boundary is canonical for definitive 2026.
- Fede Breaker: docs/reference/fede/FEDE_BREAKER_SOURCE_GATE_2026-12-04.md records the partial prior-structure-break/rejection definition; FVG overlap and close-then-overlap geometry alone do not qualify a Breaker.
- Fabio Auction Market Theory: docs/reference/fabio/FABIO_AUCTION_ACCEPTANCE_CAUSAL_GUARD_2026-12-04.md records a causal 77-interval NQ value-area observation; no acceptance or failed-auction classifier is enabled.
- Fabio ES profile extension: docs/reference/fabio/FABIO_ES_AUCTION_PROFILE_OBSERVATION_2026-12-04.md records a separate one-session ES auction/profile observation; it does not validate the Nasdaq drift model or infer acceptance.
- Fede 2026 scenario precedence: docs/reference/fede/FEDE_2026_SCENARIO_PRECEDENCE_GATE_2026-12-04.md encodes the manual M1 ? M2 ? M3 fallback order without generating entries.
- Fabio Candle Profile: docs/reference/fabio/FABIO_CANDLE_PROFILE_SCALP_REVIEW_2026-12-04.md adds a source-bounded NQ-only 1m/5m three-way alignment and conflict audit; candidates remain manual review only.
## Historical verified status - 2026-12-04 (superseded by GitHub Issue #1)

This section supersedes older dated status summaries; historical diagnostics below
are retained as history.

- Repository: branch `master`; no Git remote is configured. Latest local commit
  contains the Fede/Fabio primary-source review; use `git log -1` for its exact hash.
  Preserve the current commit; do not restore an older bundle over it.
- Verified local Git bundle: `../nasdaq_strategy_lab_latest.bundle` (complete history;
  local-only, not a remote backup).
- Full suite: `.\.venv\Scripts\python.exe -m unittest discover -q` — 943 tests,
  OK, 127.449 seconds, exit code 0. Use the project virtual environment; the global
  Python 3.14 installation lacks pandas, pyarrow and tzdata.
- Fede source research: 50/50 official Bootcamp lesson caption tracks recovered
  (65,814 cues); the official playlist has 57 entries (50 lessons + 7 shorts) and
  its first 50 video IDs match the archive. The 2024 strategy, Unicorn/IFVG and SMT
  videos plus 2025 IFVG and SMT sources are separately indexed; the definitive
  2026 video is separately captioned and partially reviewed visually. Fourteen tools/platforms are inventoried. ICT Killzones + Pivots
  [TFO] by tradeforopp is identified from Fede's primary video and the official
  TradingView listing; his exact historical revision, saved session times/timezone,
  pivot body/wick semantics and current 2026 usage remain open.
- Fede methodology: a 2024 primary Unicorn video partially defines Breaker as the
  area where price previously broke structure and often rejects; the full lifecycle
  remains open, so the detector stays disabled. A 2024 SMT source confirms the
  one-sweeps/other-does-not divergence between correlated pairs. 2025 primary IFVG
  videos define continuation and rebalance variants, but they remain version-scoped.
  Daily Bias calculation, CISD anchor/candle-selection question and the distinct-but-undefined VPR/BPR terms remain unresolved.
- Fede CISD: `docs/reference/fede/FEDE_CISD_PRIMARY_SOURCE_REVIEW_2026-12-04.md` cross-checks Bootcamp Day 34 and the July 2025 live backtest. The OB-linked body-close rule and order-flow role are partially confirmed; the exact reference candle for multi-candle opposing series remains unresolved, so automation stays disabled.
- Fede Order Blocks: `docs/reference/fede/FEDE_ORDER_BLOCK_PRIMARY_REVIEW_2026-12-04.md` records Day18's FVG/BOS-MSS/liquidity/unmitigated quality filters and decisional/extreme distinction. Body/wick boundaries and mitigation rules vary within the lesson; definitive-2026 applicability remains open, so the detector stays disabled. Eight focused tests pass.
- Fede structure: `docs/reference/fede/FEDE_STRUCTURE_EXTERNAL_INTERNAL_PRIMARY_REVIEW_2026-12-04.md` documents Day47's Daily/4H/1H/15m hierarchy, causal swing and external/internal liquidity distinction. Exact 2026 swing selection and BOS/CHoCH close-vs-wick rules remain open; structure detectors stay gated.
- Protected swings: `docs/reference/fede/FEDE_PROTECTED_HIGH_LOW_PRIMARY_REVIEW_2026-12-04.md` separates Day26's SMT-based Protected High example from the 2025 checklist's sweep/FVG/IFVG Protected Low example. They are not proven symmetric; invalidation and expiry remain open, so automation stays disabled.
- Daily Bias: `docs/reference/fede/FEDE_DAILY_BIAS_HTF_CONTEXT_REVIEW_2026-12-04.md` keeps the 2024/2025 previous-day-high/low calculation historical. The definitive 2026 captions instead state 1H/4H/15m trend alignment and do not evidence a separate Daily Bias/PDH/PDL rule.
- Definitive 2026 models/POI: `docs/reference/fede/FEDE_DEFINITIVE_2026_MODEL_FRAMEWORK_POI_REVIEW_2026-12-04.md` separates M1 opening manipulation, M2 expansion/continuation and M3 retracement fallback. FVG is the explicit POI example and IFVG the trigger; no ranked FVG/OB/Breaker priority is stated. Six-event validation remains open.
- Event 197: `docs/reference/fede/FEDE_B2026_EVENT_197_CHRONOLOGY_REVIEW_2026-12-04.md` records a visually reviewed 5m chart with distinct 10:07 penetration, 10:21 reclaim and 10:30 IFVG. The 1m chart file/hash is verified but not visually rendered. It is chronology-only, not a manual model pass; HTF context and actual entry/stop/target are still missing.
- B-2026 sub-minute audit: `docs/reference/fede/FEDE_B2026_SUBMINUTE_DATA_AVAILABILITY_AUDIT_2026-12-04.md` confirms no correctly dated tick/sub-minute data exists for the three same-1m-bar ambiguities; the only tick sample is 2026-11-09 and unrelated.
- Fede 2024 IFVG entry research: `docs/reference/fede/FEDE_2024_IFVG_ENTRY_TYPES_AND_A_PLUS_CONFIRMATIONS_PRIMARY_REVIEW_2026-12-04.md` documents three descriptive historical entry patterns and the A+ bias/liquidity/BOS-CHoCH/discount-POI framework. The 2024 rules remain separate from the simplified 2025 checklist and definitive 2026 model; 8 focused tests pass.
- Fede B-2026: six unique event candidates were reviewed for chronology; only one
  has a distinct in-window sweep/reclaim/IFVG sequence. No source-specific event
  adjudication or model pass is complete. Daily Bias, HTF swings, liquidity, POI,
  Breaker/OB, IFVG, entry, stop and target decisions remain unfilled.
- Fabio source research: 43 official tool/method source records, 12 DeepGamma studies
  and 9 official DeepCharts catalogue pages. Full English auto-caption tracks have
  been recovered/reviewed for Deep Frame Engine (2,943 cues) and Deep Trades Reversal
  (2,018 cues). Official calculation manuals, proprietary formulas, original
  audio/chart adjudication and full WCE lesson media remain unavailable.
- Fabio MBO: no suitable NQ/MNQ MBO sample or validated parser yet. The vendor sample
  is awaited for 2026-12-05, or use separately authorized CME data. Keep MBO-based
  Deep Trades validation blocked until real source data are available.
- Integration remains blocked until Fede and Fabio independently meet their
  methodology/evidence gates. No signals, backtest trades or live orders are enabled.
- Safety: live trading and real-money execution remain disabled; historical P&L is
  not authorized as definitive validation.

The NQZ6 2026-11-09 Fabio profile-alignment diagnostic records 204/390 one-minute
bars and 41/78 five-minute bars with strict alignment. These are bar descriptors,
not trades or profitability. The Fabio rulebook was corrected to match the JSON report.

InvestigaciÃ³n de tres hipÃ³tesis independientes: A (Fabio / perfil y flujo), B (Fede / IFVG e invalidaciÃ³n con filtro SMT) y C (hÃ­brido). Los modelos actuales son proxies experimentales, no reproducciones verificadas de las reglas de sus autores.

## Estado al 2026-11-28
- Primera evaluaciÃ³n comÃºn de los tres modelos sobre 132 sesiones ES/NQ/MNQ de 09:30 a 11:30 ET, 120 barras de un minuto por sesiÃ³n.
- A (perfil OHLCV aproximado): migraciÃ³n 827 trades, PF 0,788, -$4.526; rechazo 699 trades, PF 0,834, -$2.929.
- B refinado: 518 trades, PF 0,639, -$5.145,50.
- C migraciÃ³n+B: 61 trades, PF 0,704, -$485,50. C rechazo+B: 21 trades, PF 1,036, +$18; el resultado se vuelve negativo con $1 adicional por operaciÃ³n y no demuestra ventaja.
- La aproximaciÃ³n A asigna el volumen de cada barra al precio tÃ­pico; no hay delta, footprint ni profundidad. No es la estrategia privada de Fabio.
- Fede: subtitulos primarios de Dias 22/26/28/34/37/38/47 y estrategia definitiva 2026 consolidados en `docs/reference/fede/FEDE_PRIMARY_RULEBOOK_2026-11-28.md`.
- Guards aislados para CISD, SMT a favor del HTF y claridad de temporalidades: `fede_context_rules.py`. No son un modelo de entradas completo.
- Revision visual B-2026: `fede_b2026_visual_review.py` y `reports/fede_b2026_visual_review/index.html`; 25 graficos con contexto semanal/diario/4H/1H/15m, edad IFVG auditada en 41 pares, 9 clusters multi-TF (22 pares) con perfil de antiguedad y matriz HTF causal; sin etiquetas automaticas ni backtest.
- Candidato Fede B-2026: `docs/reference/fede/FEDE_B2026_CANDIDATE_ENGINE_2026-11-28.md` (motor secuencial y manifiestos; no backtest).
- Objetivos B-2026: `docs/reference/fede/FEDE_B2026_TARGET_RESEARCH_2026-11-28.md`; proxies 2x2/1x1, sensibilidad y siete graficos SVG; no son trades ni reglas verificadas de Fede.
- Objetivos B-2026 con Globex completo: `docs/reference/fede/FEDE_B2026_FULL_SESSION_TARGETS_2026-11-28.md`; PDH/PDL/PWH/PWL y pivotes con 181.440 barras MNQ 1m; 2x2 16/41 toques y 1x1 24/41 (no win rate).
- Alcance temporal/familias B-2026: `docs/reference/fede/FEDE_B2026_TARGET_HORIZON_DIAGNOSTICS_2026-11-28.md`; 638 niveles en 41 eventos, horizontes 5/15/30m y cierre de ventana; los PDH/PDL/PWH/PWL candidatos no se tocaron en las ventanas de esta muestra (no es backtest).
- Auditoria Fede sweep/IFVG/target: `docs/reference/fede/FEDE_SWEEP_IFVG_TARGET_AUDIT_2026-11-28.md`.
- Fabio: `effort_result()` separa delta alineado, agresion rechazada y no-progreso sin etiquetar absorcion.
- Features causales Fede 2026: `fede_context_features.py` y `docs/reference/fede/FEDE_CONTEXT_FEATURES_2026-11-28.md`; no generan senales.
- Componentes IFVG/sesiones B-2026: `fede_2026_ifvg.py`, `fede_2026_rules.py`, `fede_ifvg_frequency.py`; no son una estrategia completa.
- Features de order flow Fabio desde trades NQ: `fabio_orderflow_features.py`; un d?a de features, no backtest.
- Diseno del hibrido C sin sobre-filtrado: `docs/reference/hybrid/HYBRID_MODEL_DESIGN_2026-11-28.md`; pendiente hasta validar A/B.
- 439 pruebas tecnicas; el numero de pruebas no mide rentabilidad.
- Sin feed en vivo, sin broker, sin Ã³rdenes y sin dinero real.

## Comandos
```powershell
py -3 market_data_audit.py
py -3 fede_smt_full_sample.py
py -3 smt_marginal_value.py
py -3 smt_direction_candidate.py
py -3 amt_ohlcv_multiday.py
py -3 fede_full_session_data.py
py -3 fede_context_features.py
py -3 fede_b2026_candidate.py
py -3 fede_b2026_alternative_targets.py
py -3 fede_b2026_target_sensitivity.py
py -3 fede_b2026_chart_review.py
py -3 fede_b2026_visual_review.py
py -3 fede_b2026_manual_review_template.py
py -3 fede_b2026_review_console.py
py -3 fede_b2026_review_validation.py reports/fede_b2026_manual_adjudication_completed.csv
py -3 fede_ifvg_frequency.py
py -3 fabio_orderflow_features.py
py -3 fabio_cross_market_study.py
py -3 april_independent.py
py -3 ab_stability_audit.py
py -3 -m unittest test_ab_stability_audit.py -v
py -3 -m unittest test_april_independent.py -v
py -3 -m unittest test_fabio_cross_market_study.py -v
py -3 -m unittest test_fede_context_rules.py -v
py -3 -m unittest test_fede_b2026_candidate.py -v
py -3 -m unittest test_fede_b2026_alternative_targets.py -v
py -3 -m unittest test_fede_b2026_visual_review.py -v
py -3 -m unittest discover -q
```

## LÃ­mites
OHLCV no contiene lado agresor, bid/ask ni profundidad. Los fills son aproximados y el proveedor no identifica en la pÃ¡gina pÃºblica los contratos fechados ni el ajuste de rollover del sample. Los resultados no son expectativas de ingresos ni garantÃ­as futuras. No comprar datos ni conectar ejecuciÃ³n real sin autorizaciÃ³n expresa.

- Revision humana Fede B-2026: docs/reference/fede/FEDE_B2026_MANUAL_REVIEW_WORKFLOW_2026-11-28.md; consola offline reports/fede_b2026_review_console/index.html, siete casos, timestamp de evento y 35 campos manuales; mapea toda la evidencia del motor sin autoetiquetar. Exporta CSV/JSON y valida con fede_b2026_review_validation.py.
- Integridad de datos de Fabio: `tick_bar_reconciliation.py` reconstruye velas 1m desde 710.815 ticks NQ y 1.481.669 ticks ES; 1.380 minutos por mercado, seis campos OHLCV/trade_count con coincidencia exacta. Reporte `reports/tick_bar_reconciliation_2026-11-09.json`; no valida completitud del proveedor ni rentabilidad.
- Fede B-2026: galeria visual v2 `reports/fede_b2026_chart_review_v2/index.html` con siete gr?ficos en zoom local y objetivos fuera de escala etiquetados; los campos discrecionales siguen pendientes de revisi?n humana. Los tiempos de toque de objetivos se reportan como intervalos de una vela OHLC de 1m, no como timestamps intrabar exactos.
- Fabio: `docs/reference/fabio/FABIO_EFFORT_FORWARD_STUDY_2026-11-28.md` compara la respuesta posterior a 208 velas Order Flow de 3m/5m en cinco horizontes; estudio de un d?a, no backtest ni se?al.

- Auditoria de estabilidad del hibrido C (2026-11-29): `docs/reference/hybrid/HYBRID_C_STABILITY_AUDIT_2026-11-29.md`, `reports/hybrid_c_stability_audit.json` y `reports/hybrid_c_monthly_stability.csv` y `reports/hybrid_c_monthly_direction.csv`. C rechazo: +$18 en 21 operaciones, pero requiere 42,0 % de acierto para break-even y obtuvo 42,86 %; 91,92 % del beneficio bruto de meses positivos procede de junio/agosto y al excluir cualquiera de esos meses el total queda negativo. No es validacion fuera de muestra.

- Diagnostico direccional del hibrido C rechazo: 16 shorts suman +$128 y 5 longs -$110; muestra demasiado pequena para imponer un filtro direccional. Detalle en `docs/reference/hybrid/HYBRID_C_STABILITY_AUDIT_2026-11-29.md`.

- Sensibilidad de shorts C rechazo: junio (+$116) y agosto (+$232) son sus dos meses short mas rentables; al excluirlos juntos, los shorts restantes suman -$220. No hay evidencia suficiente para activar una regla short-only.

- Consola de adjudicacion manual Fede B-2026 (2026-11-29): ABRIR_REVISION_FEDE_B2026.cmd genera y abre la pagina local con siete SVG, timestamp de evento y 35 campos manuales, sin autoetiquetado; VALIDAR_REVISION_FEDE_B2026.cmd comprueba el CSV exportado. Guia: docs/reference/fede/FEDE_B2026_REVIEW_CONSOLE_2026-11-29.md. La adjudicacion humana sigue pendiente.

- Inventario de cobertura Fabio (2026-11-29): docs/reference/fabio/FABIO_DATA_COVERAGE_INVENTORY_2026-11-29.md confirma que solo hay un dia de ticks NQ/ES; el ZIP MarketParquet aporta cinco dias de OHLCV continuo ratio-ajustado, no order flow multi-dia.

- Fabio ES/NQ cross-market (2026-11-29): fabio_cross_market_study.py compara delta y rechazo entre NQZ6/ESZ6 en 130 velas comunes de 3m y 78 de 5m, con horizontes futuros de 1/3/5/10/15m. Es una extension descriptiva de un solo dia, sin senales ni P&L; informe docs/reference/fabio/FABIO_CROSS_MARKET_STUDY_2026-11-29.md.

- Auditoria externa de abril (2026-11-29): docs/reference/shared/APRIL_B_PROXY_EXTERNAL_AUDIT_2026-11-29.md y reports/april_independent_audit.json. Son dos proxies B de OHLCV, no Fede completo; A/Fabio y C/hibrido no se evaluan. Cinco sesiones ya consumidas y anteriores al periodo de desarrollo, no holdout. El mismo proxy sweep/inversion pasa de +USD 160.38 en abril a -USD 5,145.50 en las 132 sesiones posteriores; la diferencia no prueba edge. Con 1,5 puntos de slippage por lado ambos proxies de abril quedan negativos.

- Auditoria direccional y mensual A/B (2026-11-29): docs/reference/shared/AB_STABILITY_AUDIT_2026-11-29.md y reports/ab_stability_audit.json. Los dos proxies A y el baseline B pierden en el agregado; A migracion y B pierden en los siete meses, A rechazo solo gana octubre (+USD 50); ambos sentidos son negativos. No se promueven filtros direccionales.


- Integracion de revision manual Fede B-2026 v2 (2026-11-29): fede_b2026_review_schema.py centraliza 35 campos y mapea las 17 dimensiones de B2026Evidence; reports/fede_b2026_manual_adjudication_template_7_v3.csv incluye timestamps IFVG exactos del manifiesto. El validador ejecuta el gate fail-closed, exige la secuencia de modelos, alineacion Daily Bias/direccion para modelos 1/2, direccion manual para modelo 3, riesgo 0,5%-0,7% y una oportunidad valida por ventana. Pullback sigue bloqueado por definicion fuente incompleta. Los siete casos siguen en blanco, pendientes de revision humana.


- Auditoria ampliada del video primario Fede 2026 (2026-11-29): docs/reference/fede/FEDE_PRIMARY_VIDEO_RULE_AUDIT_2026-11-29.md registra 721 segmentos de subtitulos auto-generados y hallazgos con timestamps. Se precisa un trade por ventana tras TP/SL, POI 5m con IFVG 1m en un ejemplo de continuacion, BE no universal y alineacion de tendencia recomendada para modelos 1/2, no confirmada para modelo 3. El transcript completo no se retiene; solo metadatos/hash.


- Consola Fede B-2026 v3 (2026-11-29): integra los siete graficos top-down exactos (semanal/diario/4H/1H/15m) con snapshot OHLC de temporalidades superiores. Valida timestamp exacto del IFVG y que los 63 cierres de velas 4H/1H/15m no superen el timestamp del candidato. Direccion OHLC es descriptiva; no se autogenera Daily Bias. 12 pruebas de consola y 386/386 pruebas globales aprobadas; siete casos y 35 campos por caso siguen pendientes de revision humana.


- Auditoria SMT de swings NQ/ES (2026-11-29): escaner causal neutral sobre 132 sesiones, 1m/5m/15m y sensibilidades de pivote L/R 2/3/5. Solo registra breaks unilaterales de swings confirmados, sin asignar long/short. 34 pruebas enfocadas aprobadas y suite global 386/386 aprobada. Informe: docs/reference/fede/FEDE_SMT_PIVOT_AUDIT_2026-11-29.md.


- Atribucion causal de regimenes A/B/C (2026-11-29): 2.126 operaciones de cinco ledgers se cruzan con contexto previo a la se?al (direccion/ubicacion/rango de dia anterior y velas HTF completas). 0 violaciones temporales; las cantidades/netos congelados reconcilian exactamente. Solo diagnostico, no filtro ni validacion OOS. Informe docs/reference/hybrid/HYBRID_REGIME_ATTRIBUTION_2026-11-29.md; CSV y JSON en reports/hybrid_regime_attribution_132.*.
- Fabio dependence/impulse audit (2026-11-29): non-overlap event subsets, robust medians/trimmed means, 30-minute block sensitivity, and exclusion of outcome windows crossing robust extreme minute bars. The 14:38 ET NQ/ES impulse reconciles exactly to source ticks; it is retained in the original sample. Descriptive one-day audit only; no signal or rule changes. See docs/reference/fabio/FABIO_EVENT_DEPENDENCE_AUDIT_2026-11-29.md.
- Fabio multi-day tick intake gate (2026-11-29): offline validator for timezone-aware dated-contract NQ/ES prints, bid/ask-volume reconciliation, tick size, RTH date, minute print coverage and matching expiries. Current inventory remains one NQZ6/ESZ6 session only; multiweek order-flow research gate is closed. No data purchased and no strategy changes. See docs/reference/fabio/FABIO_MULTIDAY_DATA_INTAKE_2026-11-29.md.

- Fede B-2026: replay numerico de bracket fijo MNQ, con costes explicitos, gaps y stop-first conservador. Solo probado con datos sinteticos; no ejecuta los siete casos historicos. Ver docs/reference/fede/FEDE_B2026_BRACKET_REPLAY_2026-11-29.md.

- Lanzador local SIMULAR_MODELOS_A_B_C.cmd: replay offline de los proxies anteriores sobre una sesion conocida de NQ/ES, con libros independientes y resultados separados en local_replay_runs/. Guia docs/reference/shared/SIMULADOR_LOCAL_ABC.md. No es trading en vivo ni B-2026 completo.

- Panel local: ABRIR_PANEL_RESULTADOS.cmd genera dashboard.html y baseline_daily.csv en local_replay_runs/. Reconcilia cinco baselines MNQ sobre 132 sesiones y muestra las ejecuciones locales NQ por separado. No genera senales ni ordenes.


- Auditoria de compatibilidad A/B/C (2026-11-29): cross_model_portfolio_audit.py compara dos carteras de pesos fijos sobre las 132 sesiones OHLCV, con correlaciones diarias, P&L mensual y sensibilidad de costes. No optimiza pesos ni simula ejecucion simultanea. Informe docs/reference/shared/CROSS_MODEL_PORTFOLIO_AUDIT_2026-11-29.md; CSV diario reports/cross_model_portfolio_daily_2026-11-29.csv.

- Revision incremental Fede B-2026: `fede_b2026_incremental_review.py` permite validar adjudicaciones por caso sin debilitar la puerta completa de siete eventos. La regla de una operacion por ventana se conserva. Launcher: `VALIDAR_REVISION_FEDE_B2026_INCREMENTAL.cmd`; guia: `docs/reference/fede/FEDE_B2026_INCREMENTAL_REVIEW_2026-11-29.md`. La elegibilidad incremental no ejecuta replay ni autoriza trading.


- Trade-level exclusive portfolio diagnostic: exclusive_portfolio_replay.py evaluates the five frozen A/B/C proxies with one MNQ position at a time, full 1-minute exit-bar occupancy, overlap/tie rejection, and all 120 fixed priority permutations. Launcher: SIMULAR_CARTERA_EXCLUSIVA.cmd. Report: docs/reference/shared/EXCLUSIVE_PORTFOLIO_REPLAY_2026-11-29.md. Research-only; not out-of-sample or live.


- Fede B-2026 reclaim-latency audit: fede_b2026_priority_reclaim_latency_audit.py checks raw penetration/reclaim bars, IFVG inversion closes, FVG availability timing, and duplicate multi-timeframe events for the seven visual-priority cases. Report: docs/reference/fede/FEDE_B2026_PRIORITY_RECLAIM_LATENCY_AUDIT_2026-11-29.md. No candidate is auto-adjudicated.
- Repeated liquidity-cycle sensitivity: fede_liquidity_event_cycle_audit.py tests every penetration/reclaim cycle after the prior reclaim, then applies an outcome-blind one-trade-per-window selector. It is separate from the first-reclaim baseline and does not establish valid trades or profitability. Its grouped binary-search matcher reproduces the prior 657-row reference output exactly. Report: docs/reference/fede/FEDE_LIQUIDITY_EVENT_CYCLE_AUDIT_2026-11-29.md.


- Fede liquidity-cycle review queue: fede_liquidity_cycle_review_queue.py groups 657 timeframe matches into 423 unique sweep events, preserves exact-time ties and later alternatives, and generates 423 causal top-down charts plus a 35-field blank review template. Open with ABRIR_REVISION_CICLOS_FEDE.cmd; validate assets with VALIDAR_REVISION_CICLOS_FEDE.cmd; rebuild from source with REGENERAR_REVISION_CICLOS_FEDE.cmd. Queue is review-only, not a backtest.


Review-queue verification: 6 focused queue tests and 504/504 full-repository tests passed. Asset validator confirms 423/423 charts, 423/423 context rows, all manual fields blank, and causal HTF timestamps. Evidence: reports/fede_liquidity_cycle_review_validation_2026-11-29.json.


- Fede B-2026 cross-timeframe IFVG triage: fede_liquidity_cycle_variant_triage.py groups 657 timeframe matches across 423 sweeps, surfaces 55 initial/tied candidates and 72 later fallbacks with single-zone geometric proxies, and preserves all remaining candidates in the full queue. Open with ABRIR_TRIAGE_VARIANTES_FEDE.cmd; validate with VALIDAR_TRIAGE_VARIANTES_FEDE.cmd. Review aid only, not a backtest.


La ampliaci?n de triage IFVG pas? 5/5 pruebas enfocadas y la suite completa de 509/509 pruebas; los validadores de la cola y del triage est?n en PASS. Commit local; no hay remoto configurado.


## Adjudicaci?n incremental cronol?gica de 423 eventos - 2026-11-29

Se gener? una plantilla de 423 sweeps con 35 campos manuales vac?os, timestamp causal, ID compuesto por fecha/ventana/evento y referencias de gr?fico verificadas. El validador incremental ya no obliga a revisar eventos posteriores antes de aprobar la evidencia de un candidato anterior: solo bloquean los candidatos cronol?gicamente anteriores y los empates exactos. Un candidato posterior requiere que todos sus anteriores/empates est?n finalizados; un anterior v?lido bloquea los posteriores. Los empates exactos se resuelven en conjunto.

Abrir la copia editable con ABRIR_ADJUDICACION_FEDE_423.cmd y validar con VALIDAR_ADJUDICACION_FEDE_423.cmd. La plantilla completa sigue siendo referencia para preservar el orden de los 423 eventos. 18 pruebas enfocadas del validador/plantilla aprobadas. QA incremental no es replay ni rentabilidad; la especificaci?n num?rica de ejecuci?n sigue bloqueando el backtest y no se autoriza dinero real.


Verificaci?n completa posterior a la ampliaci?n cronol?gica: 18/18 pruebas enfocadas y 515/515 pruebas del repositorio aprobadas. La plantilla de 423 eventos valida 423/423 IDs, 423/423 gr?ficos, 35 campos vac?os por evento y timestamps con zona horaria. El validador incremental inicia en not_started, con cero errores estructurales. Evidencia: reports/fede_liquidity_cycle_adjudication_validation_2026-11-29.json.


## Revision acelerada de los 122 candidatos iniciales - 2026-11-29

Se creo un libro Excel priorizado con los 106 primeros candidatos unicos y los 16 candidatos de 8 empates exactos (122 filas, 114 ventanas), cada uno con 35 campos manuales vacios, 27 desplegables y 122 enlaces a graficos SVG verificados. Incluye los 67 candidatos iniciales sin proxy geometrico: no se descartan automaticamente. Abrir con ABRIR_PRIORITARIOS_FEDE_122.cmd y validar/exportar con VALIDAR_PRIORITARIOS_FEDE_122.cmd. El exportador importa solo las anotaciones manuales y restaura metadatos inmutables desde la plantilla maestra de 423 eventos. Ver docs/reference/fede/FEDE_B2026_PRIORITY_REVIEW_122_2026-11-29.md.


Verificacion del libro priorizado (2026-11-29): 3/3 pruebas enfocadas aprobadas; 122 filas, 35 campos manuales por fila, 122 hipervinculos a graficos y 27 grupos de desplegables. La exportacion inicial contiene cero anotaciones (correctamente) y el validador incremental devuelve not_started, cero errores estructurales y 423 casos pendientes. Se descubren 518 pruebas en total; la suite completa anterior de 515/515 habia pasado antes de agregar este modulo aislado. No se afirma que la suite de 518 se haya ejecutado completa. Evidencia: reports/fede_liquidity_cycle_priority_workbook_validation_2026-11-29.json.

- Fede B-2026 execution specification v2: fede_b2026_execution_spec.py preserves all 71 source-manifest columns, adds 14 execution fields (85 total), and can merge the 35 human adjudication fields from either the 122-priority export or a full 423-event CSV. It rejects unknown/duplicate IDs and altered immutable event metadata. Import with --adjudications; prices and costs remain blank until sourced. See docs/reference/fede/FEDE_B2026_EXECUTION_SPEC_2026-11-29.md.

- Fede B-2026 bracket replay v3: fede_b2026_bracket_replay.py adds explicit manual break-even handling and scales P&L/commission by the risk-sized MNQ contract count. A trigger is confirmed only at the named minute bar close; the entry-price stop activates on the next bar. Original-stop-first, target-on-trigger-bar, gap, adverse slippage and commissions are tested; a nominal BE exit can still be net negative. Synthetic research only; no historical replay. See docs/reference/fede/FEDE_B2026_BRACKET_REPLAY_2026-11-29.md.

- Fede B-2026 offline MNQ scenario replay: fede_b2026_scenario_replay.py bridges only manually marked ready_for_scenario_replay rows to the MNQ 1m history. It validates explicit entry references (prior close for inversion-close, next bar open for the research-only next-bar assumption, boundary-only retests), risk-based contract sizing, complete 90-minute paths, costs, manual BE, and one trade per date/window. Current 423-row template has 0 ready specs, so 0 historical scenarios were run. See docs/reference/fede/FEDE_B2026_SCENARIO_REPLAY_2026-11-29.md.
- Fede B-2026 priority entry boundary audit: fede_b2026_priority_entry_boundary_audit.py cross-checks the seven visual-priority candidates against MNQ 1m bars. All 7 IFVG inversion-close prices match the previous minute close; the two 2026-09-25 NY-AM candidates remain an unresolved same-window priority conflict. This is data alignment only, not adjudication or P&L. See docs/reference/fede/FEDE_B2026_PRIORITY_ENTRY_BOUNDARY_AUDIT_2026-11-29.md.


- Fabio profile framing: fabio_profile_framing.py builds 09:30-16:00 ET cash-session profiles and explicit multi-session composites from actual dated-contract trade prints, using the source-stated 68% value-area target. It emits only causal profile descriptors, never an automatic bias, trade or P&L. Current tick coverage remains one NQ session; multi-day framing is blocked. See docs/reference/fabio/FABIO_SOURCE_RULEBOOK_2026-12-01.md and reports/fabio_profile_framing_2026-12-01.json.


- Fabio regime context: fabio_regime_context_audit.py compares early vs late volatility descriptors on 132 NQ OHLCV sessions, limited to 09:30-11:30 ET. It is descriptive only, not an IVB backtest or strategy filter. See reports/fabio_regime_context_132_2026-12-01.json.
