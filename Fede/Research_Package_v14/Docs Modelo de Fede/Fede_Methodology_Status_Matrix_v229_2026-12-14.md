# Fede — matriz maestra de estado v229 (Section 562)

Fecha: 2026-12-14. Rama work/fede-scenario-precedence-ui-integration.
Base: [v228, Section 554](Fede_Methodology_Status_Matrix_v228_2026-12-14.md). Criterios y clasificaciones generales preservados.

## Avance

Section 561 publicó el check técnico 22 tras recuperar los 13 errores de fixtures históricos. Section 562 añade revisión manual de objetivo y recorrido FVG sobre un prefijo explícito; nueve métodos nuevos, 26/26 pruebas focalizadas, 16/16 comparaciones observadas y 279/279 ejecuciones de regresión seleccionada en 40 módulos (tres IDs repetidos; dos informes históricos largos aprobados en 561, no reejecutados en 562). Ver [contrato local](Fede_Historical_Target_Path_Review_v1_2026-12-14.md). Check técnico 23 de alcance local; no promoción de regla o elegibilidad de fuente. Las Sections 559–560 documentan software y variantes sin cambiar estados generales.

| # | Componente | Estado general | Estado local actualizado | Evidencia de avance | Próximo gate | Acción pendiente |
|---|---|---|---|---|---|
| 01 | Horario NY AM y Asia PM | SOURCE_CLOCK_VERIFIED | INTEGRATION_CLOSED_LOCAL | 530–532, 546–550: ventana NY 09:30–11:00 y Asia 20:00–21:30, preparación 15 min, DST, presupuesto y revisión conjunta. Reloj y guardas locales verificados. | DATA | Cuenta/cobertura y registros independientes; no reetiquetar históricos ni confundir fecha civil NY con trading date. |
| 02 | Geometría FVG / IFVG | PARTIAL | SIN_CAMBIO_V223 | Ver v223; no se añadió evidencia discriminante en 530–550. | SOURCE | HTF historico: cruce contextual por mecha, no entrada certificada. Oct16 2026: cierre de vela contraria explicito; Oct28: ejemplo anticipado 15s sobre 50% respaldado visualmente. Perfil octubre v1 independiente: comparador causal 15/30/60s, punto medio, extremo, mecha, igualdad y direccion de cuerpo; probado con datos sinteticos. Resolver alcance, umbral exacto y excepciones. F02 local consolidation complete; source gate parked pending discriminating evidence; no repeated comparator sweeps. |
| 03 | Liquidez externa/interna y sweeps | PARTIAL | MANUAL_GEOMETRY_INTEGRATED | 541–545: selección temporal de liquidez/POI, reconstrucción causal y persistencia M1/M2/M3. | SOURCE | Selector original y alcance externo/interno por caso. |
| 04 | Swings, BOS/MSS/CHoCH | PARTIAL | MANUAL_GEOMETRY_INTEGRATED | 540–544: referencias protegidas, selección estructural y evidencia de corte; no equivale a BOS/CHoCH certificado. | SOURCE | Ancla, etiqueta e invalidación estructural confirmadas por fuente. |
| 05 | HTF y Daily Bias | PARTIAL | MANUAL_CONTEXT_INTEGRATED | 540: selección SMT junto al contexto HTF y observador, PDCC histórico separado. | SOURCE | Fórmula Daily Bias 2026 y jerarquía HTF. |
| 06 | SMT NQ/ES | PARTIAL | MANUAL_CONTEXT_INTEGRATED | 540: ciclo de vida del par NQ/ES ligado al observador y corte. | SOURCE | Par, swing, timeframe y caducidad originales. |
| 07 | CISD | PARTIAL | SIN_CAMBIO_V223 | Ver v223; no se añadió evidencia discriminante en 530–550. | SOURCE | Resolver referencia exacta y contexto audiovisual Oct28 543-568; no inferir regla universal ni necesidad en agosto. Source gate parked until discriminating evidence, no repeated exposed-case grids. |
| 08 | POI FVG, ciclo de vida y reacción | PARTIAL | MANUAL_GEOMETRY_INTEGRATED | 541–545: comparación causal, selección explícita y vínculo persistente con objetivos/riesgo de los tres modelos. | SOURCE | Selección de zona, reacción y mitigación de Fede. |
| 09 | OB, Breaker, Reject Block | PARTIAL | HISTORICAL_BLOCK_SELECTION_REVIEW_IMPLEMENTED | 554: Day18, Unicorn y Reject ASR originales reabiertos; elección explícita de variantes OB al corte declarado, cronología de contactos/cierres, liquidez/FVG y comparaciones separadas de retorno tras ruptura y mecha. | SOURCE | Selectores MSS/BOS, decisional/extremo, mitigación/refinamiento, límites Breaker y atribución/visual pendientes; no equivalencia ni detector 2026. |
| 10 | VPR/BPR | BLOCKED_SOURCE | SIN_CAMBIO_V223 | Ver v223; no se añadió evidencia discriminante en 530–550. | SOURCE | Independent audio/terminology, exact selected FVG pair/zone and lifecycle remain open. Do not redownload already reviewed interval or infer BPR=VPR. No mandatory 2026 dependency established. |
| 11 | Recorrido y FVG único | PARTIAL | HISTORICAL_TARGET_PATH_REVIEW_IMPLEMENTED | 562: selección explícita de objetivo en corte declarado, ancla fija, geometría 1/2/3/5/15m, destino separado de otras zonas, contacto vs umbral y nuevas zonas después de seleccionar; 16 pares observados, 9 tests nuevos. | SOURCE | Resolver selector original, tramo y gap único, obstáculos, excepción contextual Oct28; no convertir comparador en filtro obligatorio. |
| 12 | Objetivo final/intermedio | PARTIAL | MANUAL_OBJECTIVES_AND_HISTORICAL_PATH_REVIEW | 542–545: objetivos y riesgo ligados a selección POI; M3 separa reacción y destino. 562: revisión histórica local de pivote o borde FVG explícito y trayectoria al corte original. | SOURCE | Selector original, offset, nivel intermedio y relación objetivo/obstáculo; no integración automática con expedientes ni gate 2026. |
| 13 | M1 manipulación | PARTIAL | LOCAL_DOSSIER_INTEGRATED | 540, 542, 545–550: contexto, selección POI, riesgo persistente, panel conjunto y controles nativos. | SOURCE | Disparador, anclas, fuente y validación independiente. |
| 14 | M2 continuación | PARTIAL | LOCAL_DOSSIER_INTEGRATED | 543, 545–550: secuencia propia, POI y economía persistentes, panel conjunto. | SOURCE | Ancla expansión/retroceso, disparador y precedencia original. |
| 15 | M3 retroceso | PARTIAL | LOCAL_DOSSIER_INTEGRATED | 539, 544–549: admisión exacta, roles de reacción/destino, 30s separado, volumen y contrato; fixtures sintéticos. | DATA | Datos nativos 30s del ejemplo original, feed y adjudicación fuente. |
| 16 | Precedencia y abstención | MANUAL_REVIEW_IMPLEMENTED | MANUAL_REVIEW_INTEGRATED | 530–532, 538, 545–550: presupuesto, reloj, coherencia de mercado y posición declarada bloquean selección; no se decide automáticamente. | SOURCE | Regla original para no-entry, simultaneidad y oportunidades perdidas. |
| 17 | SL y TP | MANUAL_REVIEW_IMPLEMENTED | MANUAL_RISK_INTEGRATED | 533–536, 542–544: sizing, economía y referencias explícitas, no stop/target automático. | SOURCE | Selector contextual de SL/TP y buffer. |
| 18 | Sizing y costes MNQ | MANUAL_REVIEW_IMPLEMENTED | MANUAL_RISK_INTEGRATED | 533–536: ticks exactos, aritmética MNQ compartida y conciliación de posición/fills. | DATA | Costes/margen reales y base de cuenta autenticada. |
| 19 | Market/limit y parciales | MANUAL_REVIEW_IMPLEMENTED | MANUAL_POSITION_INTEGRATED | 535–536, 550: economía de fills y parciales, estado de posición y guardia de nueva selección. | SOURCE | Política original de órdenes, parciales y adiciones por versión. |
| 20 | BE y modificación de stop | MANUAL_REVIEW_IMPLEMENTED | MANUAL_MANAGEMENT_INTEGRATED | 535–536, 550: stop reportado, costes, cierre y no liberación del presupuesto tras BE. | SOURCE | Destino exacto de stop/BE, frecuencia y contexto. |
| 21 | Datos subminuto | PARTIAL | LOCAL_INTAKE_INTEGRATED | 539, 546–548: admisión 30s exacta, comparación OHLC/volumen y contrato explícito. | DATA | Cinta original, cobertura, proveedor y autenticación. |
| 22 | Riesgo de sesión y guardrails | MANUAL_REVIEW_IMPLEMENTED | INTEGRATION_CLOSED_LOCAL | 530–536, 538, 550: plan uno diario o uno por sesión, rango 0.5–0.7%, riesgo manual exacto, entrada declarada consume slot incluso si no está en el ledger, cierre no lo libera. | DATA | Captura automática, cuenta/cobertura y evidencia independiente; guardas locales no autorizan órdenes. |
| 23 | Motor B-2026 | BLOCKED_INTEGRATION | SIN_CAMBIO_V223 | Ver v223; no se añadió evidencia discriminante en 530–550. | DEPENDENCY | Dependencia externa: acceso nativo y permiso de uso; no activar prueba aun. Priorizar cierre M1 mientras se resuelve acceso. |
| 24 | Validación de rendimiento | BLOCKED_INTEGRATION | SIN_CAMBIO_V223 | Ver v223; no se añadió evidencia discriminante en 530–550. | DEPENDENCY | Congelar reglas/costes tras adjudicacion y datos originales; admitir archivo independiente antes de evaluar. |
| 25 | Variantes históricas 2024/2025 | PARTIAL | HISTORICAL_VERSION_CROSSWALK_DOCUMENTED | 560: diez contextos de enseñanza, jerarquía junio vs descripción agosto de rebalance, SL de julio. | SOURCE | Resolver equivalencias/excepciones, no transferir automáticamente a M1/M2/M3 de 2026. |
| 26 | Equilibrium, quarter theory, Midnight Open | PARTIAL | HISTORICAL_CONFLUENCE_LOCAL_INTEGRATION_CLOSED | 427/442/426/553: revisión conjunta de tres herramientas existentes, mismo prefijo exacto recibido, selección Equilibrium reproducida al corte declarado, Q2 y 00:00 independientes, no inferencia de sesgo/fase; DST explícitamente separado. | SOURCE | Selección de rango, fase objetiva, ancla mensual, presets/vendor y paridad visual pendientes; no convertir confluencia histórica en filtro obligatorio 2026. |
| 27 | Noticias, disciplina, journal y plan | PARTIAL | HISTORICAL_NEWS_AND_PLAN_REVIEW_INTEGRATED | 551–552: Day24/31/23 ASR originales reabiertos; news review, plan histórico diario exacto sobre journal SQLite, excepciones manuales y disciplina de riesgo; Day33 journal y errores existentes conservados. | SOURCE | RRR/reloj/rutina, visual libreta/vela, criterios de excepción/trigger y paridad fuente pendientes; no transferir el plan 2025 a 2026. |
| 28 | Software histórico y copia de cuentas | DOCUMENTED_ONLY | HISTORICAL_TOOL_CROSSWALK_DOCUMENTED | 559: 14 entradas del inventario clasificadas y corroboración histórica de Apex Copier/NinjaTrader. | SOURCE | Configuración, revisión, permisos y uso vigente sin verificar; no contratar servicios. |

## Conteo

| Estado general | v228 | v229 |
|---|---:|---:|
| SOURCE_CLOCK_VERIFIED | 1 | 1 |
| MANUAL_REVIEW_IMPLEMENTED | 6 | 6 |
| PARTIAL | 17 | 17 |
| BLOCKED_INTEGRATION | 2 | 2 |
| BLOCKED_SOURCE | 1 | 1 |
| DOCUMENTED_ONLY | 1 | 1 |
| Total | 28 | 28 |

Se cierra un subcheck técnico de recorrido/objetivo histórico, no las categorías 11/12. Fede exclusivo; sin autorización de ejecución, backtest, cambios a main/project-main ni promoción de reglas históricas a 2026.
