# Backtest readiness — 2026-11-28

Progreso de ingenieria: **6/10 hitos tecnicos completos a nivel de prototipo (60 % por conteo)**. El motor candidato B-2026 ya existe con gates y manifiestos de revision, pero aun no tiene etiquetas visuales validadas ni backtest; el porcentaje no representa rentabilidad ni probabilidad de exito.

## Cobertura exploratoria de los modelos
**3/3 modelos (100 %) ya tienen una primera evaluación sobre la muestra común de 132 sesiones.** Esto solo mide cobertura del primer pase OHLCV; no significa que las reglas auténticas de Fabio/Fede estén reconstruidas ni que las estrategias estén validadas.

| Hito | Estado | Evidencia / puerta pendiente |
|---|---|---|
| Ingesta histórica e integridad básica | Completo en muestra | MNQ 10s y ES/NQ/MNQ 1m; auditoría de 132 sesiones con timestamps, OHLCV y tick grid. |
| Prototipo A (AMT/OHLCV proxy, no reproducci?n de Fabio) | Completo, experimental | 132 sesiones: migraci?n -$4.526 (PF 0,788); rechazo -$2.929 (PF 0,834). Son resultados de hip?tesis OHLCV, no del m?todo real de Fabio. |
| Pipeline A-2026 de order flow Fabio | Parcial, un d?a | NQZ6 2026-11-09: 710.815 registros/766.017 contratos, bid+ask reconcilia; features delta y perfil POC/VAL/VAH en 130 velas 3m y 78 velas 5m. Sin MBO/BBO, sin NASDAQ Effort propietario, sin reglas completas ni backtest. Ver `FABIO_2026_ORDERFLOW_RESEARCH_2026-11-28.md`. |
| Prototipo independiente B (Fede) | Baseline 2025 congelado; B-2026 candidato parcial | Motor fail-closed de tres modelos; 264 ventanas de contexto y 41 candidatos estructurales con HTF al momento del evento. Siete graficos prioritarios generados; heuristicas de target 2x2 y 1x1 evaluadas solo como proxies. Falta revision visual humana, Daily Bias, POI/target confirmado y backtest. Ver `FEDE_B2026_CANDIDATE_ENGINE_2026-11-28.md`. |
| Prototipo C (hibrido de proxies A/B) | Completo, experimental | 132 sesiones: migracion+B 61 trades, PF 0,704, -$485,50; rechazo+B 21 trades, PF 1,036, +$18. Resultado fragil y no fuera de muestra. C1 consenso queda congelado; C2 router por regimen/C3 portafolio se evaluaran solo despues de validar A-2026 y B-2026. Ver `HYBRID_MODEL_DESIGN_2026-11-28.md`. |
| Replay cronológico y costes estimados | Completo en muestra | Replay OHLCV 132 sesiones y replay de ticks de una sesión; falta ejecución quote-aware. |
| Riesgo y estrés virtual | Completo como prototipo | Límites, persistencia y stress de operaciones cerradas; falta stress intradía multisesión con feed real. |
| Cobertura historica sincronizada | Parcial, ampliada a sesion completa | CSV 1m ES/NQ/MNQ: 132 trading dates; 129 sesiones de 1.380 min y 3 observadas de 1.140 min; 181.432 timestamps comunes. Barras 5m/15m/1h/4h/diario derivadas. Hay minutos faltantes/desalineados identificados y no interpolados. Contratos fechados/rollover siguen sin documentarse. |
| Holdout cronológico intacto | Abierto | Muestra actual es exploratoria y compartida por los modelos; congelar reglas y conseguir un tramo futuro no usado. |
| Sensibilidad de ejecución basada en cotizaciones | Abierto | OHLCV de 1m; falta BBO/TBBO, latencia, fills y cola. |
| Continuidad de riesgo en múltiples sesiones | Parcial | Persistencia implementada; falta validar huecos, reconexiones, reinicios, sesión y rollover en un feed prospectivo. |

## Evidencia de B — 132 sesiones
1 MNQ, $2/punto, comisión $1,50 round-trip, deslizamiento 0,25 puntos por lado, stop 20 puntos y objetivo 30 puntos. Filtro SMT: lookback 10, ventana de confirmación 5. Reglas congeladas; no se optimizaron.

| Variante | Operaciones | Win rate | PF | Neto simulado |
|---|---:|---:|---:|---:|
| Base B | 1.383 | 38,03 % | 0,833 | -$5.905,50 |
| Base B + SMT original | 349 | 36,96 % | 0,792 | -$1.872,50 |
| Barrido + inversión + retesteo | 518 | 32,82 % | 0,639 | -$5.145,50 |
| Refinada + SMT original | 92 | 31,52 % | 0,603 | -$1.003,50 |

El filtro SMT original reduce frecuencia y pérdida agregada, pero el PF de base baja de 0,833 a 0,792. En el diagnóstico evento por evento, las señales aceptadas tampoco mostraron mejor expectativa que las rechazadas; los intervalos de incertidumbre incluyen cero.

## Evidencia de A/C — 132 sesiones OHLCV
La aproximación de perfil asigna todo el volumen de cada vela al precio típico `(H+L+C)/3`, en bins de 2 puntos. No es volumen real por precio ni order flow. Resultados, costes, bootstrap y limitaciones en `RESEARCH_AMT_HYBRID_132_SESSIONS_2026-11-28.md`.

## Fuentes y reglas primarias de Fede
`FEDE_PRIMARY_RULEBOOK_2026-11-28.md` consolida subtitulos automaticos de los Dias 22, 26, 28, 34, 37, 38 y 47, y del video oficial de estrategia definitiva publicado el 2026-08-27. La estrategia 2026 tiene prioridad para horario y riesgo: Asia 08:00-09:30 ET o NY AM 09:30-11:00 ET; 0.5-0.7 % de riesgo y un trade por sesion. La estrategia incluye tres variables (manipulacion, continuacion y retroceso) con sweep, IFVG y objetivo claro. Las reglas 2025 se conservan como historico, no se mezclan automaticamente con las de 2026.

Los subtitulos son automaticos y pueden contener errores. La seleccion exacta del ancla CISD, el pivote/swing de SMT y la mecanica completa de la tercera variable 2026 siguen abiertos. `fede_context_rules.py` contiene solo guardas aisladas, no un sistema de entradas ni una reproduccion completa.

## Componentes de entrada y sesiones B-2026
`fede_b2026_candidate.py` anade un gate independiente para manipulacion, continuacion y retroceso, con evidencia tri-state, prioridad secuencial y revision manual del tercer modelo. Produce 264 ventanas de contexto y 41 eventos sweep/IFVG para inspeccion, adjuntando HTF completo al momento del IFVG sin fuga futura. No genera trades. Ver `FEDE_B2026_CANDIDATE_ENGINE_2026-11-28.md`.
`fede_b2026_alternative_targets.py` explora niveles de pivote confirmados 2x2, micro-pivotes 1x1 y extremos de apertura 5m/15m usando solo barras cerradas antes del IFVG. 2x2: 8/30 toques; 1x1: 18/34, medidos hasta fin de ventana. No son win rates ni reglas atribuidas a Fede; la fuerte sensibilidad demuestra que el target no esta estabilizado. PDH/PDL/PWH/PWL se excluyen de esta investigacion por falta de MNQ 1m completo de Globex. `fede_b2026_target_sensitivity.py` documenta sensibilidad; `fede_b2026_chart_review.py` genera siete SVG con ambas referencias. Detalle: `FEDE_B2026_TARGET_RESEARCH_2026-11-28.md`.
`fede_2026_ifvg.py` implementa FVG de tres velas e inversion por cierre estricto del cuerpo. El detector de sweep actual solo cubre candidatos PDH/PDL/PWH/PWL; el target es un proxy, no el mapa completo de liquidez. La claridad visual del FVG y el ancla CISD siguen manuales. B-2026 aun no tiene backtest. Ver `FEDE_2026_COMPONENTS_AND_IFVG_AUDIT_2026-11-28.md`.
`fede_b2026_visual_review.py` resuelve timestamps de creacion/inversion para 41 pares y prepara 25 graficos SVG con seis semanas, doce sesiones diarias previas y paneles 4H/1H/15m causales; una galeria HTML, una matriz con las ultimas tres velas completas 4H/1H/15m y 28 clusters de sweep. Edad IFVG al sweep: 16 creados despues, 14 entre 0-15m antes, 3 entre 15-60m y 8 mas de 60m antes. Hay 9 sweeps con confirmacion en varias temporalidades (22 pares IFVG): 4 con todos los IFVG creados despues o hasta 15m antes, 1 con todos dentro de 60m, 2 mixtos y 2 con todos mas antiguos de 60m. Esta confluencia solo prioriza revision, no es un requisito de Fede. No se aplica edad maxima ni se descartan eventos; la fuente no la define. La matriz aporta OHLC descriptivo, no clasifica Daily Bias. Ver `reports/fede_b2026_visual_review/index.html`.

## Auditoria causal Fede: sweep -> IFVG -> target candidato
`fede_liquidity_events.py` y `fede_sweep_ifvg_confluence_audit.py` registran penetracion/reclaim de PDH/PDL/PWH/PWL, emparejan IFVG direccional solo si cierra estrictamente despues del sweep, evitan reutilizar un IFVG dentro de cada timeframe y separan solapamientos del mismo cierre como ambiguos. Se anadieron targets candidatos del nivel opuesto mas cercano y sensibilidad geometrica de FVG en el camino (total/no tocado/no totalmente llenado). Hubo matches estrictamente posteriores en 24 sesiones unicas al combinar timeframes; los matches 5m/15m son subconjuntos de las sesiones 1m. Resultados, candidatos y limitaciones: `FEDE_SWEEP_IFVG_TARGET_AUDIT_2026-11-28.md`. No son trades ni P&L.

## Insumos causales Fede 2026
`fede_context_features.py` genera 132 filas de contexto diario, 264 snapshots HTF a las 08:00/09:30 ET, 23.760 barras MNQ para las dos ventanas y 181.432 pares NQ/ES sincronizados. Los snapshots solo incluyen barras 4H/1H/15M completas que ya cerraron al momento de consulta. No se etiqueta Daily Bias ni se generan senales todavia. Ver `FEDE_CONTEXT_FEATURES_2026-11-28.md`.

## Datos y limitaciones
- CSV bruto 1m MultiAlphas: ES 181.433 filas; NQ 181.439; MNQ 181.440. 132 trading dates (2026-05-26 a 2026-11-25), sesion CME 18:00-17:00 ET con pausa 17:00-18:00.
- 129 sesiones de 1.380 minutos y 3 sesiones observadas de 1.140 minutos (2026-06-19, 2026-07-03 y 2026-09-07). El 2026-07-03 NQ tiene un minuto adicional faltante.
- Cero timestamps duplicados, nulos, OHLC invalido, volumen negativo o precios fuera del tick 0,25.
- 181.432 timestamps comunes ES/NQ/MNQ; 7 minutos NQ/MNQ sin ES y 1 minuto ES sin NQ/MNQ. No se interpola ni se hace forward-fill.
- 15 Parquet derivados localmente: ES/NQ/MNQ en 5m, 15m, 1h, 4h y diario. 4H anclado a 18:00 ET; la ultima barra de sesion completa es de 3h. Comparar el anclaje con la plataforma antes de congelar reglas.
- La pagina publica declara UTC/bar-start y especificaciones de contrato, pero no identifica los contratos fechados ni documenta el metodo de rollover/ajuste.
- OHLCV no proporciona lado agresor, BBO ni profundidad; no valida absorcion pasiva.
- Las operaciones simuladas se infieren de barras de 1 minuto; stop-first si stop y objetivo aparecen en la misma barra.
- El tramo septiembre-noviembre ya se habia examinado con un proxy MNQ; la muestra completa sigue siendo exploratoria, no holdout ni forward test.
- Auditoria y comandos: `FULL_SESSION_DATA_AUDIT_2026-11-28.md`, `fede_full_session_data.py`.

## Siguiente trabajo
1. Adjudicar manualmente los siete graficos prioritarios desde reports/fede_b2026_review_console/index.html (35 campos por evento; exportar JSON de respaldo y CSV final; validar con fede_b2026_review_validation.py) y revisar los 25 graficos de contexto y los 25 graficos de contexto ya existentes: prioridad geometrica, IFVG >60m y todos los eventos de los 9 sweeps con confirmacion multi-TF. Confirmar sweep, POI, IFVG, target y FVG claro con ejemplos oficiales.
2. Anotar Daily Bias, calidad del dia, claridad HTF y mapa de liquidez; no inferirlos desde PDCC ni usar PDH/PDL/PWH/PWL como mapa completo.
3. Resolver con la fuente la mecanica de la tercera variable 2026 y las ambiguedades CISD/SMT; mantener los modelos no definidos en revision manual.
4. Construir el backtest B-2026 solo despues de cerrar las etiquetas; costes quote-aware y holdout intacto siguen siendo puertas obligatorias.
5. Para Fabio, conseguir datos con lado agresor y, si se investigara absorcion pasiva, BBO/profundidad; OHLCV no es suficiente.
6. Verificar rollover/procedencia y hacer paper trading prospectivo antes de considerar dinero real.
## Estado operativo
- Suite completa: 412/436 pruebas tecnicas aprobadas tras incorporar el motor B-2026, los proxies de objetivos, sensibilidad y el paquete grafico; incluye controles de causalidad y barras HTF futuras. El numero de pruebas no mide rentabilidad.
- Sin feed en vivo, sin broker, sin órdenes y sin dinero real.
- No contratar datos ni servicios sin autorización expresa.

## Objetivos B-2026 con sesi?n completa ? 2026-11-28

`fede_b2026_full_session_targets.py` supera la limitaci?n de la primera prueba por ventanas: usa las 181.440 barras MNQ 1m de las 132 sesiones auditadas para verificar PDH/PDL/PWH/PWL y pivotes no barridos antes del IFVG. Los objetivos se siguen solo hasta el cierre de la ventana operativa. 2x2: 16/41 toques (39,0 %); 1x1: 24/41 (58,5 %). Son toques, no win rate ni PnL; los proxies siguen sin ser reglas verificadas de Fede. Cuatro pruebas nuevas cubren causalidad y niveles previos. Detalle: `FEDE_B2026_FULL_SESSION_TARGETS_2026-11-28.md`.

## Alcance temporal de objetivos B-2026 ? 2026-11-28

Se gener? un diagn?stico de 638 niveles candidatos en 41 eventos a horizontes de 5/15/30 minutos y cierre de ventana. Los PDH/PDL/PWH/PWL direccionales no se tocaron en esta muestra; al menos un pivote intrasesi?n bajo se toc? en 10/21 eventos y uno alto en 6/20. Son toques de niveles geom?tricos, no operaciones ni rentabilidad. Los pivotes intrasesi?n a?n deben verificarse como liquidez externa/relevante en los siete gr?ficos. Ver `FEDE_B2026_TARGET_HORIZON_DIAGNOSTICS_2026-11-28.md`.


## Adjudicaci?n visual pendiente

Se cre? una plantilla de revisi?n manual para los siete SVG prioritarios: `reports/fede_b2026_manual_adjudication_template_7.csv`. Los campos de Daily Bias, d?a apto, HTF, POI, modelo de oportunidad, IFVG, objetivo, entrada y gesti?n quedan vac?os deliberadamente hasta validar los gr?ficos y los ejemplos de las fuentes oficiales. Ver `FEDE_B2026_MANUAL_REVIEW_WORKFLOW_2026-11-28.md`.


## Auditor?a de integridad ticks/velas para Fabio

Se reconstruyeron 1.380 velas 1m desde 710.815 trades NQ y 1.481.669 trades ES. OHLC, volumen y trade_count coinciden exactamente con las barras distribuidas para ambos mercados; sin minutos ausentes/adicionales. Ver `tick_bar_reconciliation.py` y `reports/tick_bar_reconciliation_2026-11-09.json`. Es consistencia interna de la muestra de un d?a, no validaci?n del proveedor ni backtest.


## Paquete visual v2 y precisi?n temporal - 2026-11-28

`fede_b2026_chart_review_v2.py` crea siete gr?ficos con zoom local; los objetivos fuera de escala se etiquetan con distancia al cierre IFVG y no alteran el eje de precio. Galer?a: `reports/fede_b2026_chart_review_v2/index.html`. No se rellenan etiquetas discrecionales. Los diagn?sticos de objetivos ahora conservan el intervalo de la primera barra de 1m que toca el nivel (`[lower, upper)`), porque OHLC no revela el instante intrabar. Los totales de toques no cambian.


## Estudio descriptivo de Fabio - 2026-11-28

`fabio_effort_forward_study.py` compara la respuesta posterior de MNQ a 208 velas de Order Flow 3m/5m en cinco horizontes. La muestra es un solo d?a y los eventos se solapan; la divergencia 3m/5m no permite afirmar edge. No genera se?ales ni simula fills. Detalle: `FABIO_EFFORT_FORWARD_STUDY_2026-11-28.md`.

## Auditoria de estabilidad del hibrido C ? 2026-11-29

`hybrid_c_stability_audit.py` audita los ledgers congelados de las dos variantes C, reconcilia los resultados mensuales con el reporte fuente, calcula exclusion de un mes, sensibilidad a costes adicionales, win rate de equilibrio, rachas perdedoras y drawdown por secuencia. Reporte: `HYBRID_C_STABILITY_AUDIT_2026-11-29.md`; JSON: `reports/hybrid_c_stability_audit.json`; CSV mensual: `reports/hybrid_c_monthly_stability.csv` y `reports/hybrid_c_monthly_direction.csv`.

- C rechazo: 21 operaciones, +$18, PF 1,036; win rate 42,86 % frente a 42,00 % de equilibrio (margen de 0,86 puntos porcentuales), racha m?xima de 7 p?rdidas y drawdown por secuencia de $294. El beneficio bruto de los meses positivos se concentra 91,92 % en junio y agosto; al excluir junio el neto es -$156 y al excluir agosto -$172. Coste adicional tolerable antes de neto cero: $0,857 por operaci?n.
- C migraci?n: 61 operaciones, -$485,50, PF 0,704, racha m?xima de 9 p?rdidas. Sus dos meses positivos aportan el 100 % del beneficio mensual positivo bruto; el resultado total sigue negativo al excluir cualquier mes.
- Los 132 d?as son la misma muestra exploratoria usada para desarrollo. La exclusi?n mensual es una prueba de sensibilidad, no holdout. C1 queda congelado; C2 router y C3 portafolio siguen pendientes de validaci?n de A/B y de un tramo cronol?gico intacto.

Las pruebas automatizadas verifican el c?digo y la auditor?a, no la rentabilidad. Sin feed en vivo, broker, ?rdenes ni dinero real.

- Diagnostico direccional C rechazo: shorts 16 trades / +$128 (PF 1,381); longs 5 trades / -$110 (PF 0,345). Es una asimetria exploratoria con n pequeno, no una regla de direccion validada.

- Sensibilidad short del C rechazo: los dos meses short positivos mas rentables son junio (+$116) y agosto (+$232); al excluirlos juntos, el resultado short restante es -$220. La asimetria direccional depende de esos meses y no debe convertirse en regla short-only.


## Consola offline de adjudicacion humana B-2026 ? 2026-11-29

fede_b2026_review_console.py genera reports/fede_b2026_review_console/index.html, una interfaz local sin dependencias externas con los siete SVG prioritarios y los 24 campos de adjudicacion manual. Incluye borrador local del navegador cuando el almacenamiento esta disponible, exportacion CSV/JSON, importacion de respaldo y progreso por caso. Se puede abrir con ABRIR_REVISION_FEDE_B2026.cmd y validar con VALIDAR_REVISION_FEDE_B2026.cmd. Los campos permanecen sin decidir; no se infieren Daily Bias, POI, modelo, entrada, stop ni target.

fede_b2026_review_validation.py valida el CSV exportado contra los siete IDs y sus rutas de grafico originales. Exige fuente primaria, confianza y notas en cada adjudicacion final; para un setup aceptado exige modelo, entrada, stop y take-profit; si el modelo es no_trade exige motivo. Cualquier caso pendiente, inconcluso o que requiera fuente bloquea el pase.

La consola solo resuelve el flujo de captura y control de calidad de etiquetas. No adjudica eventos, no crea trades y no cambia el estado del backtest. Guia: FEDE_B2026_REVIEW_CONSOLE_2026-11-29.md.


## Inventario de cobertura de datos Fabio - 2026-11-29

El inventario FABIO_DATA_COVERAGE_INVENTORY_2026-11-29.md confirma que el repositorio solo tiene un dia de ticks NQZ6/ESZ6 con clasificacion de volumen ejecutado bid/ask. El ZIP MarketParquet cubre cinco dias de abril, pero solo OHLCV de futuros continuos ratio-ajustados; no contiene bid/ask ejecutado, BBO, profundidad ni MBO y no puede ampliar el estudio de delta/effort. No se compraran datos ni servicios sin autorizacion expresa.


## Estudio descriptivo de confluencia ES/NQ para Fabio - 2026-11-29

fabio_cross_market_study.py extiende el estudio de un dia con ticks NQZ6 y ESZ6, alinea velas completas de 3m/5m y mide la respuesta posterior del NQ a 1/3/5/10/15m. Se obtuvieron 130 eventos comunes de 3m y 78 de 5m; delta con el mismo signo en 87/130 y 48/78, respectivamente. Ambos mercados rechazaron agresion en solo 10 eventos de 3m y 6 de 5m. Las respuestas posteriores son mixtas y las observaciones se solapan; no se promueve filtro ni regla. Informe: FABIO_CROSS_MARKET_STUDY_2026-11-29.md; eventos y resumenes en reports/fabio_cross_market_*_2026-11-09.*.

La extension no cambia la cobertura de A-2026: sigue siendo un solo dia de datos de ticks. El siguiente paso para una conclusion es disponer de multiples contratos/dias y datos de cotizacion.


## Auditoria del sample externo de abril - 2026-11-29

april_independent.py ahora verifica la zona horaria IANA America/New_York, cobertura exacta de 120 barras MNQ por sesion, causalidad de todos los prefijos, entrada en la siguiente barra y ausencia de operaciones solapadas. Se auditaron las cinco sesiones 2026-04-06 a 2026-04-10 del sample MarketParquet.

Importante: el sample solo contiene OHLCV de MNQ continuo ratio-ajustado. La primera variante es una proxy de invalidacion de FVG y la segunda una proxy de sweep + inversion/retest; ninguna reproduce la estrategia completa B-2026 de Fede. El componente de order flow A queda en cero y no se evalua; tampoco se prueba el hibrido C.

Resultados bajo supuestos heredados: baseline B-proxy 44 trades, +USD 185.52, PF 1.1998, DD cerrado USD 210.32; sweep/inversion B-proxy 17 trades, +USD 160.38, PF 1.4773, DD USD 126.00. Al estresar el deslizamiento a 1.5 puntos por lado, los resultados se vuelven -USD 12.42 y -USD 75.14. El stress es hipotetico, no una estimacion del slippage real.

El proxy sweep/inversion es la misma funcion mnq_multiday.refined que B_refined_baseline: abril produjo +USD 160.38 en 17 trades, frente a -USD 5,145.50 en 518 trades de las 132 sesiones posteriores. Abril solo tiene cinco dias, es anterior al periodo de desarrollo y procede de otro archivo continuo; la diferencia es una advertencia de regimen/proveedor, no validacion. Los contratos fechados no estan identificados y OHLC no permite reconstruir fills intrabar. El sample ya fue inspeccionado y se considera consumido: no puede reservarse como holdout intacto. Detalle y artefactos: APRIL_B_PROXY_EXTERNAL_AUDIT_2026-11-29.md, reports/april_independent_daily_metrics.csv, reports/april_independent_sensitivity.csv y reports/april_independent_audit.json.


## Auditoria de estabilidad direccional A/B - 2026-11-29

ab_stability_audit.py reconcilia los ledgers congelados de A_migration_breakout, A_value_rejection y B_refined_baseline contra el resumen mensual original y calcula metricas acumuladas, mensuales, long/short, rachas, drawdown cerrado, exclusion de un mes y sensibilidad a costes adicionales. No genera nuevas senales ni cambia parametros.

Hallazgos:
- A_migration_breakout: 827 trades, PF 0.7879, -USD 4,526; todos los siete meses negativos. Long -USD 1,879.50 y short -USD 2,646.50.
- A_value_rejection: 699 trades, PF 0.8337, -USD 2,929; solo octubre fue positivo (+USD 50), los otros seis meses fueron negativos. Long -USD 2,348 y short -USD 581.
- B_refined_baseline: 518 trades, PF 0.6385, -USD 5,145.50; los siete meses negativos. Long -USD 2,979 y short -USD 2,166.50.

No hay respaldo para promover una variante long-only o short-only. A sigue siendo un proxy de perfil OHLCV, no el order flow propietario de Fabio; B_refined_baseline es un proxy mecanico IFVG/invalidation, no la estrategia completa B-2026 de Fede. Los 132 dias ya fueron usados durante desarrollo y no son holdout. Informe: AB_STABILITY_AUDIT_2026-11-29.md; tablas: reports/ab_stability_monthly.csv, reports/ab_stability_direction.csv, reports/ab_stability_monthly_direction.csv, reports/ab_stability_leave_one_month_out.csv y reports/ab_stability_cost_stress.csv.


## Revision manual Fede B-2026 schema v2 - 2026-11-29

Se detecto que el formulario anterior de 24 campos no cubria todas las 17 dimensiones REVIEW_FIELDS del motor. La plantilla activa v3 ahora contiene 35 campos manuales, el timestamp IFVG original con zona horaria y la secuencia completa de manipulacion, continuacion y retroceso. El esquema compartido esta en fede_b2026_review_schema.py; los siete eventos conservan sus SVG y todas las etiquetas permanecen en blanco.

El validador convierte las etiquetas a B2026Evidence, ejecuta el gate fail-closed para manipulacion/continuacion y exige: direccion alineada con Daily Bias para modelos 1/2; modelo 3 permanece manual, dia apto, HTF claro, contexto de liquidez, IFVG confirmado por cuerpo, FVG visual unico, objetivo, entrada, stop, break-even, TP y riesgo 0,5%-0,7%. Tambien verifica que continuacion requiera ausencia explicita de manipulacion, que pullback requiera ausencia de los dos modelos anteriores, y que no haya mas de una oportunidad valida por fecha/ventana. El tercer modelo permanece bloqueado para backtest por falta de definicion mecanica primaria.

Abrir con ABRIR_REVISION_FEDE_B2026.cmd; exportar CSV y validar con VALIDAR_REVISION_FEDE_B2026.cmd. No se han adjudicado los siete casos, no se ha creado un backtest B-2026 y no se han habilitado operaciones reales.


## Video primario Fede 2026: reconciliacion final - 2026-11-29

Se recuperaron 721 segmentos de subtitulos automaticos del video oficial del 27-08-2026 y se extrajeron timestamps sobre ventanas, secuencia, sweep, FVG/IFVG, gestion y riesgo. El transcript completo no se conserva; el hash y metadatos quedan en data/source_transcripts/fede_ultimate_2026_es_auto_metadata.json y la auditoria timestamped en FEDE_PRIMARY_VIDEO_RULE_AUDIT_2026-11-29.md.

Se confirma un trade por ventana y salida de la sesion despues de TP o SL; en un ejemplo, POI FVG de 5m y IFVG de entrada de 1m; break-even como practica condicional, no regla universal. El video recomienda direccion a favor de tendencia para modelos 1/2, pero no define igual el modelo 3. El motor mantiene alineacion conservadora en modelos 1/2 y modelo 3 en manual_review_required, sin backtest.


## Consola manual B-2026 v3 con contexto top-down causal - 2026-11-29

La consola integra los siete graficos top-down correspondientes a los casos prioritarios, con paneles semanal, diario, 4H, 1H y 15m, ademas de un resumen OHLC de dia/semana previos y la ultima vela completa de 4H/1H/15m. La generacion valida el event_id, el timestamp exacto de disponibilidad IFVG y que todas las velas HTF hayan cerrado no despues del evento. Los siete snapshots tienen dia y semana previos completos; se verificaron 63 cierres HTF sin fuga temporal.

La direccion OHLC es descriptiva, no una etiqueta Daily Bias. La coincidencia del barrido entre temporalidades IFVG es un metadato de seleccion para revision, no una regla de Fede. Las velas posteriores en el panel de ejecucion son retrospectivas y no se usan como evidencia preentrada. Los siete casos siguen sin adjudicar y no existe backtest B-2026.

La consola ahora usa schema v3. Suite completa: 398/398 pruebas aprobadas. El numero de pruebas de software no mide rentabilidad.


## Auditoria causal de swings SMT NQ/ES - 2026-11-29

Se agrego un escaner neutral de pivotes confirmados en 1m/5m/15m para NQ y ES. Utiliza solo timestamps comunes, barras completas, separa gaps, espera el cierre de las barras derechas para confirmar cada swing y etiqueta el evento al cierre de la barra de sweep. Se probaron anchuras L/R 2, 3 y 5 como sensibilidades, sin seleccionar una como regla. Los conteos varian ampliamente: 3.194 eventos 1m L2/R2, 598 eventos 5m L2/R2 y 199 eventos 15m L2/R2 dentro de las dos ventanas; no son trades ni expectativa de frecuencia.

La comparabilidad temporal de pivotes tambien empeora en marcos mas altos: la separacion entre pivotes de referencia supera 60 minutos en 27,0% de eventos 5m L5/R5 y 37,7% de eventos 15m L5/R5. El mapping NQ/ES a direccion, la definicion oficial de swing protegido y el target siguen pendientes de verificacion visual. No se ha corrido P&L ni se ha modificado el motor B-2026. Ver FEDE_SMT_PIVOT_AUDIT_2026-11-29.md.

Se agrego liquidity_objective_touched() para detectar el toque de un target manualmente seleccionado y una direccion ya revisada; no selecciona objetivo ni infiere direccion SMT.


## Atribucion causal de contexto A/B/C - 2026-11-29

Se asociaron 2.126 operaciones de los cinco ledgers congelados a cuatro descriptores ex ante: direccion de la vela diaria anterior, posicion de su cierre en tercios, rango de ayer contra las 20 sesiones completadas anteriores a ayer y direccion OHLC de las ultimas velas completas 4H/1H/15m al abrir la ventana. Los snapshots se validan contra el timestamp de se?al: 0 violaciones temporales. Los cinco modelos reconcilian exactamente cantidad y neto contra los ledgers congelados.

C rechazo muestra +USD 132 en cuatro trades cuyo cierre previo quedo en el tercio medio y +USD 48 en seis trades con las tres velas HTF en la misma direccion; ambos grupos son pequenos y se solapan. No son evidencia para activar filtros. A migracion tiene +USD 251 en 321 trades del tercio superior, pero sigue perdiendo USD 4.526 globalmente. B permanece negativo en todas las categorias revisadas. No se ha creado C2 ni cambiado ninguna se?al. La muestra ya fue utilizada para desarrollo y no es holdout. Informe: HYBRID_REGIME_ATTRIBUTION_2026-11-29.md.
## Fabio: auditoria de dependencia y outlier intradia - 2026-11-29

fabio_event_dependence_audit.py compara los estudios de un dia con ventanas futuras no solapadas por grupo, medianas, medias recortadas al 10%, sensibilidad leave-one-30m-block-out y exclusion de ventanas que contienen un minuto extremo (robust z >= 8). No calcula p-values ni intervalos de confianza a partir de una sola sesion.

El 2026-11-09 a las 14:38 ET hubo un impulso de alta volatilidad sincronizado: NQ +87,75 puntos de cierre a cierre y ES +16,75. Sus volumenes fueron 24,90x y 59,93x la mediana de sesion. Los dos minutos coinciden exactamente con los ticks originales (5.895 NQ y 20.102 ES prints). Se conservan en el estudio; la exclusion se usa solo como sensibilidad.

En 23/80 celdas resumen al menos un horizonte cruza el minuto extremo. Para ES/NQ 5m both_rejected, horizonte 15m, la media cae de +34,25 a +16,15 puntos al excluir el evento afectado (n=6 a n=5). NQ 3m rejected_aggression a 15m cambia de mediana -1,75 (29 eventos) a +11,50 en el subconjunto no solapado (15 eventos). La dependencia temporal y un solo impulso hacen que los resultados no soporten una regla de trading.

No se han modificado A/B/C, parametros, entradas, salidas ni P&L. Fabio sigue sin disponer de varias semanas de prints fechados ni BBO/MBP. Informe: FABIO_EVENT_DEPENDENCE_AUDIT_2026-11-29.md.

Suite completa actual: 436/436 pruebas aprobadas. El conteo verifica software, no rentabilidad ni edge.
## Fabio: puerta de ingesta de ticks multi-dia - 2026-11-29

Se construyo fabio_multiday_intake.py para auditar archivos NQ/ES de prints fechados por contrato antes de admitirlos en un estudio multi-dia. Valida timestamp de origen timezone-aware, orden monotono, contrato/symbol, tick size, volumen no negativo, bid_sz + ask_sz = volume, fecha local RTH y emparejamiento NQ/ES por expiry. Reporta cobertura de minutos con prints sin asumir que un minuto sin ejecuciones sea un gap de datos.

La ejecucion sobre la muestra actual valida 2 archivos y un solo par NQZ6/ESZ6 del 2026-11-09. NQ RTH: 488.749 prints, 526.348 contratos y delta -1.302; ES RTH: 1.141.432 prints, 1.444.967 contratos y delta -15.579. Ambos tienen 390/390 minutos RTH con prints. La puerta sigue en one_session_only_descriptive y multiweek_orderflow_research_ready=false. Los 132 dias OHLCV no cuentan como dias de delta ejecutado.

No se compro ni se solicito data. No se modificaron estrategias, se?ales ni P&L. Ocho pruebas enfocadas pasan. Informe: FABIO_MULTIDAY_DATA_INTAKE_2026-11-29.md. Suite completa del repositorio: 436/436 pruebas aprobadas; esto verifica software, no rentabilidad.

## Fede B-2026: base de replay numerico - 2026-11-29

Se corrigio la serializacion JSON del validador con candidatos validos. Se incorporo fede_b2026_bracket_replay.py: bracket fijo de un MNQ, entrada en apertura posterior a confirmacion, costes explicitos, gaps conservadores, stop-first en velas ambiguas y cierre de ventana como supuesto de investigacion. Requiere ruta completa y no infiere break-even ni sizing. La CLI solo comprueba readiness: blocked_missing_review, 7 casos esperados, historical_replay_executed=false. Los resultados historicos se mantienen intactos. 28 pruebas enfocadas y 436/436 globales aprobadas. Ver FEDE_B2026_BRACKET_REPLAY_2026-11-29.md.


## Diagnostico cronologico 80/20 de los cinco proxies - 2026-11-29

Se dividieron cronologicamente las 132 sesiones congeladas en 105 sesiones iniciales (hasta 2026-10-19) y 27 finales (2026-10-20 a 2026-11-25), sin optimizar parametros. En el tramo final Fabio migracion perdio USD 816.50 (PF 0.846), Fabio rechazo USD 952.50 (PF 0.761) y Fede IFVG proxy USD 1,104.50 (PF 0.663). Hibrido migracion quedo +USD 12 (PF 1.036), pero cae a -USD 2 con solo USD 1 adicional por trade. Hibrido rechazo paso de +USD 228 en el tramo inicial a -USD 210 en el tramo final; su PF final es 0.0.

El resultado +USD 18 acumulado del hibrido rechazo esconde inestabilidad temporal. Ninguna variante demuestra rentabilidad consistente. El tramo final no es un holdout intacto porque los datos ya fueron inspeccionados; es un diagnostico de estabilidad cronologica, no una validacion fuera de muestra independiente. Los resultados se integraron al panel local. Informe y CSV/JSON: reports/CHRONOLOGICAL_TAIL_DIAGNOSTIC_2026-11-29.md.

No se modificaron parametros, entradas, salidas ni P&L historico. Suite global confirmada: 436/436 pruebas aprobadas.


El acceso VALIDAR_REVISION_FEDE_B2026.cmd ahora abre un selector de archivo para elegir el CSV exportado desde la consola. Si se cancela, no se altera ningun archivo; si se elige una revision incompleta o invalida, el validador informa sus bloqueos. No se ha creado ni simulado una adjudicacion.


## Fede B-2026: ficha objetiva integrada en la revision manual - 2026-11-29

La consola de siete candidatos ahora cruza por event_id tres fuentes independientes del pipeline: candidatos estructurales, diagnosticos de recorrido post-evento y objetivos de sesion completa. Exige igualdad exacta del timestamp IFVG y reconciliacion del precio de inversion. La ficha presenta el objetivo diario/semanal provisional y el pivote de sesion alternativo en campos separados, junto a MFE/MAE y conteos FVG. No completa Daily Bias, modelo, POI, entrada, stop, break-even ni TP.

En estos siete casos, el objetivo PDH/PDL/PWH/PWL no fue tocado en ninguno (0/7); un pivote de sesion alternativo fue tocado en cuatro (4/7). Esto no prueba que Fede use ese pivote ni que hubiera una operacion rentable. Dos candidatos del 25/09 pertenecen a la misma ventana y deben competir por prioridad bajo la regla de una operacion por ventana. Informe: reports/FEDE_B2026_SEVEN_CASE_EVIDENCE_BRIEF_2026-11-29.md.

Se agregaron tres pruebas para joins de evidencia, timestamps y separacion de familias de objetivos. Consola: 15/15 pruebas enfocadas aprobadas. Suite completa del repositorio: 449/449 aprobadas. Las 35 anotaciones manuales siguen vacias; la revision humana continua siendo un gate real.


## Auditoria de compatibilidad de cartera A/B/C - 2026-11-29

Se agrego cross_model_portfolio_audit.py para evaluar si las cinco variantes OHLCV ya congeladas se compensan entre si, sin buscar pesos optimos. Se compararon dos esquemas predefinidos y normalizados a una unidad de exposicion equivalente MNQ: 20% por variante y 1/3 por familia A/B/C (A y C divididas entre sus dos variantes).

Resultados sobre las mismas 132 sesiones ya utilizadas durante desarrollo:
- Cartera igualitaria de cinco variantes: -USD 2,613.60; factor de beneficio por sesiones 0.291; 37 sesiones positivas; drawdown diario acumulado USD 2,613.60.
- Peso igual por familia A/B/C: -USD 3,035.58; factor de beneficio por sesiones 0.280; 41 sesiones positivas; drawdown diario acumulado USD 3,037.58.
- La variante C_rejection_context aporta +USD 18 en 21 trades; la muestra es demasiado pequena para inferir edge y no compensa las perdidas de las demas.
- Sensibilidad de coste adicional de USD 1/trade: la cartera igualitaria cae a -USD 3,038.80 y la de familias a -USD 3,476.25.

La matriz de correlacion diaria, el P&L mensual y la serie diaria quedan en CROSS_MODEL_PORTFOLIO_AUDIT_2026-11-29.md, reports/cross_model_portfolio_audit_2026-11-29.json y reports/cross_model_portfolio_daily_2026-11-29.csv.

Interpretacion: la combinacion fija no vuelve rentables a los proxies. Es un overlay de P&L diario, no un simulador de posiciones simultaneas ni drawdown intradia; las ponderaciones fraccionarias MNQ son analiticas y no ejecutables en contratos enteros. Los 132 dias estan consumidos como muestra de desarrollo, no son holdout. No se optimizaron pesos ni se modificaron se?ales o P&L fuente.


## Revision incremental Fede B-2026 - 2026-11-29

Se agrego `fede_b2026_incremental_review.py` y el launcher `VALIDAR_REVISION_FEDE_B2026_INCREMENTAL.cmd`. La herramienta permite validar un subconjunto de los siete casos con el mismo schema v3, el validador fail-closed y el motor de candidatos. Un caso validado individualmente no habilita replay: los candidatos de la misma fecha/ventana deben tener adjudicacion final y no puede haber mas de uno valido. La puerta original de cohorte completa permanece intacta.

Una adjudicacion no-trade documentada solo necesita `opportunity_model=no_trade`, motivo, timestamp de fuente, confianza, notas y estado final; no requiere inventar los campos de una operacion. Los candidatos aceptados siguen necesitando la evidencia comun y secuencia completa. El modelo pullback sigue bloqueado por definicion primaria incompleta.

Estado al generar el reporte: 0/7 adjudicaciones exportadas, 7 pendientes. Ninguna etiqueta se autocompleto. Incluso con la revision completa, el replay numerico sigue bloqueado hasta definir stop/target, timing/fill, break-even, presupuesto/sizing, comisiones y slippage. No se ejecuta dinero real.

Suite global verificada tras la revision incremental: 461/461 pruebas aprobadas. El conteo verifica software, no rentabilidad ni edge.


## Simulacion de cartera exclusiva a nivel trade - 2026-11-29

Se construyo exclusive_portfolio_replay.py para contrastar los cinco ledgers congelados con una sola posicion MNQ activa. Se usa el timestamp de entrada ejecutable; las salidas ocupan toda la vela de 1 minuto en la que se registra el cierre. Si varios modelos comparten exactamente la entrada, la politica neutral descarta todos; las entradas que llegan mientras otra posicion sigue activa tambien se descartan. Se verifican el hash del ledger, los supuestos congelados de costes, la cronologia minuto a minuto y que cada libro individual no tenga solapamientos.

Resultados sobre 132 sesiones ya consumidas como muestra de desarrollo:
- 2.126 candidatos; 1.734 seleccionados; 392 descartados (225 por posicion abierta y 167 por 73 grupos de entrada simultanea).
- Una sola posicion MNQ: neto -USD 10.796, PF 0,7620, win rate 36,56 %, drawdown cerrado maximo USD 11.109,50 y racha maxima de 16 perdidas.
- 39 sesiones positivas, 93 negativas y 0 planas; los siete meses tienen resultado negativo.
- Los 120 ordenes de prioridad fija entre los cinco modelos fueron negativos: rango neto -USD 11.453,50 a -USD 11.020. No se eligio el mejor orden.
- Bajo la politica neutral se seleccionaron 771 operaciones A migracion, 586 A rechazo, 376 B refinado, 1 C migracion y 0 C rechazo. Los modelos C compiten por las mismas ventanas y no deben interpretarse como estrategias independientes en esta politica.

Este resultado descarta que la mezcla o el orden de prioridad de estos proxies resuelva su expectativa negativa en esta muestra. No demuestra que las estrategias completas de Fabio/Fede sean deficitarias: A y B siguen siendo proxies incompletos y C deriva de ellas. No optimizar mas prioridades con estos mismos datos. El siguiente avance de valor es adjudicar con evidencia primaria los siete casos Fede B-2026 y obtener mas sesiones licenciadas de order flow fechado para Fabio.

El replay no reconstruye fills: conserva el P&L del ledger fuente, derivado de OHLC 1m, y extiende la ocupacion hasta el final de la barra de salida. No es holdout, forward test ni evidencia de edge. Sin broker, feed en vivo ni dinero real. 16 pruebas enfocadas nuevas aprobadas.


## Auditoria de ciclos de liquidez Fede B-2026 - 2026-11-29

Se verificaron a nivel de vela original los siete casos prioritarios:
- 7/7 cierres de inversion IFVG coinciden con la vela fuente y quedan despues de la recuperacion.
- Son seis eventos unicos; los candidatos 5m y 15m del 25-Sep son el mismo PDH reclaim y no dos operaciones.
- Tres eventos tienen penetracion y cierre de recuperacion en la misma vela. Los otros tres eventos unicos tienen demoras de 14, 87 y 478 minutos. No se impone un maximo inventado; se marcan para revision con el video fuente.
- La edad FVG se calcula ahora tanto desde el inicio de la tercera vela (etiqueta visual previa) como desde su cierre/availability (momento causal en que el FVG se conoce). Las tres zonas con mas de 60 minutos de antiguedad causal tienen 78, 450 y 470 minutos; las cifras exactas estan en el CSV. No se aplica una edad maxima no definida por la fuente.
- Seis de siete casos tienen exactamente una zona geometricamente intacta en el camino; esto no equivale a un juicio visual de claridad ni a confirmar POI.

Se encontro una limitacion de la deteccion original: fede_liquidity_events.py mantiene penetrated y reclaimed como banderas unicas por nivel y sesion, por lo que no vuelve a abrir un ciclo despues de una recuperacion. Se creo fede_liquidity_event_cycle_audit.py como sensibilidad independiente, sin modificar ni reemplazar el baseline:
- 132 sesiones de fuente.
- 31 reclaim events del baseline, todos preservados (0 perdidos).
- 649 ciclos de penetracion/recuperacion en las dos ventanas, en 81 sesiones; 618 adicionales frente al detector de primer ciclo.
- 657 pares sweep/IFVG entre 1m/5m/15m, que se reducen a 423 eventos unicos al colapsar confirmaciones multi-TF.
- 114 ventanas con candidato IFVG.
- Con una politica neutral de una operacion candidata por ventana (primera confirmacion IFVG; duplicados TF colapsados; empates exactos rechazados), quedan 106 candidatos en 75 sesiones, frente a 24 ventanas con el baseline: 82 candidatos adicionales para revision.
- Ocho ventanas con dos eventos distintos que confirman IFVG en el mismo instante se rechazan completamente para no inventar prioridad.
- 57 de 132 sesiones no tienen candidato seleccionado.

Estos 106 no son operaciones validadas. El nuevo detector puede exponer oscilaciones repetidas alrededor de un nivel y sobre-generar candidatos; la fuente primaria debe decidir que ciclos son barridos validos. No se calcula P&L ni se optimiza con el resultado. El baseline original sigue intacto.

Archivos:
- fede_b2026_priority_reclaim_latency_audit.py
- fede_liquidity_event_cycle_audit.py
- reports/fede_b2026_priority_reclaim_latency_audit_2026-11-29.csv
- reports/fede_liquidity_cycle_one_trade_per_window_132.csv
- FEDE_B2026_PRIORITY_RECLAIM_LATENCY_AUDIT_2026-11-29.md
- FEDE_LIQUIDITY_EVENT_CYCLE_AUDIT_2026-11-29.md

No hay autorizacion de dinero real. Estos son filtros de descubrimiento y QA; se requiere adjudicacion manual, datos prospectivos y una prueba fuera de muestra.


La optimizacion de matching usa buckets IFVG ordenados por fecha/ventana/direccion y bisect_right para conservar el matching estricto posterior y uno-a-uno sin escanear toda la lista por cada sweep. Se verifico paridad exacta contra el cache de referencia de 657 pares: mismas claves, objetivos y conteos/estados FVG. La auditoria completa mas reciente tardo 51,02 s frente a 70,88 s en la corrida anterior (28,02 % menos en el mismo equipo). Evidencia: reports/fede_liquidity_cycle_matcher_parity_2026-11-29.json.


Verificacion final de esta integracion (2026-11-29): 498/498 pruebas de todo el repositorio aprobadas. Incluye 8 pruebas del audit de siete casos, 13 pruebas de ciclos/matching y el resto de pruebas existentes. Esto verifica el software y la consistencia del replay, no rentabilidad.


## Cola cronologica de revision Fede B-2026 - 2026-11-29

La selecci?n previa de 106 fue corregida en su interpretaci?n: no son 106 trades ni 106 setups validados, sino el candidato estructural con confirmaci?n IFVG m?s temprana y ?nica por ventana. El primer evento bruto puede ser inv?lido, por lo que no se deben descartar los posteriores.

Se gener? una cola con:
- 423 sweeps ?nicos a partir de 657 pares sweep/IFVG agrupados por evento y variantes de timeframe.
- 114 ventanas fecha/sesi?n; 106 candidatos iniciales sin empate; 8 ventanas con empate exacto (16 candidatos empatados); 301 alternativas posteriores conservadas.
- 423 gr?ficos top-down y 423 matrices de contexto HTF. Los cierres 4H/1H/15m fueron comprobados <= al timestamp de disponibilidad IFVG.
- 35 campos de adjudicaci?n manual en blanco para los 423 eventos (14.805 celdas vac?as); no se autoasignan Daily Bias, POI, modelo ni entradas.
- 22/106 candidatos iniciales muestran exactamente una FVG geom?tricamente intacta bajo la m?trica proxy. No equivale a claridad visual confirmada.

Pol?tica de revisi?n: examinar en orden cronol?gico; si un candidato es inv?lido, avanzar al siguiente; despu?s de un trade v?lido y su TP o SL, no contar otra operaci?n en la misma ventana. Las variantes 1m/5m/15m del mismo sweep no son trades independientes. Los empates exactos se conservan, sin prioridad inventada.

Launcher: ABRIR_REVISION_CICLOS_FEDE.cmd. Regeneraci?n desde datos fuente: REGENERAR_REVISION_CICLOS_FEDE.cmd. Salida: reports/fede_liquidity_cycle_review_queue/.

Esta cola no calcula P&L, no confirma setups, no demuestra rentabilidad y no habilita dinero real.


Verificacion final de la cola de ciclos (2026-11-29): 6/6 pruebas enfocadas y 504/504 pruebas del repositorio aprobadas. El validador confirma 423 graficos, 423 filas de contexto, 35 campos vacios por evento y timestamps HTF causales. Evidencia: reports/fede_liquidity_cycle_review_validation_2026-11-29.json.


## Triage geometrico IFVG por timeframe - 2026-11-29

Se incorporo fede_liquidity_cycle_variant_triage.py. De 423 sweeps unicos y 657 variantes IFVG, ordena 55 primeros/empatados con algun proxy geometrico y 72 alternativas posteriores. Hay 9 eventos con una FVG geometrica total en algun timeframe, 101 con una intacta y 47 con una no totalmente mitigada. Los 67 candidatos iniciales sin proxy y los 229 posteriores sin proxy permanecen en la cola completa: no se descartan. Las variantes de timeframe de un sweep son alternativas, no trades. Abrir con ABRIR_TRIAGE_VARIANTES_FEDE.cmd; validar con VALIDAR_TRIAGE_VARIANTES_FEDE.cmd. Ninguna etiqueta visual ni de setup se autogenera.


Verificaci?n final del triage IFVG (2026-11-29): 5/5 pruebas enfocadas y 509/509 pruebas del repositorio aprobadas despu?s de los cambios. Validadores de cola base y triage: PASS. Evidencia: reports/fede_liquidity_cycle_variant_triage_validation_2026-11-29.json.


## Adjudicaci?n incremental cronol?gica de 423 eventos - 2026-11-29

Se gener? una plantilla de 423 sweeps con 35 campos manuales vac?os, timestamp causal, ID compuesto por fecha/ventana/evento y referencias de gr?fico verificadas. El validador incremental ya no obliga a revisar eventos posteriores antes de aprobar la evidencia de un candidato anterior: solo bloquean los candidatos cronol?gicamente anteriores y los empates exactos. Un candidato posterior requiere que todos sus anteriores/empates est?n finalizados; un anterior v?lido bloquea los posteriores. Los empates exactos se resuelven en conjunto.

Abrir la copia editable con ABRIR_ADJUDICACION_FEDE_423.cmd y validar con VALIDAR_ADJUDICACION_FEDE_423.cmd. La plantilla completa sigue siendo referencia para preservar el orden de los 423 eventos. 18 pruebas enfocadas del validador/plantilla aprobadas. QA incremental no es replay ni rentabilidad; la especificaci?n num?rica de ejecuci?n sigue bloqueando el backtest y no se autoriza dinero real.


Verificaci?n completa posterior a la ampliaci?n cronol?gica: 18/18 pruebas enfocadas y 515/515 pruebas del repositorio aprobadas. La plantilla de 423 eventos valida 423/423 IDs, 423/423 gr?ficos, 35 campos vac?os por evento y timestamps con zona horaria. El validador incremental inicia en not_started, con cero errores estructurales. Evidencia: reports/fede_liquidity_cycle_adjudication_validation_2026-11-29.json.


## Revision acelerada de los 122 candidatos iniciales - 2026-11-29

Se creo un libro Excel priorizado con los 106 primeros candidatos unicos y los 16 candidatos de 8 empates exactos (122 filas, 114 ventanas), cada uno con 35 campos manuales vacios, 27 desplegables y 122 enlaces a graficos SVG verificados. Incluye los 67 candidatos iniciales sin proxy geometrico: no se descartan automaticamente. Abrir con ABRIR_PRIORITARIOS_FEDE_122.cmd y validar/exportar con VALIDAR_PRIORITARIOS_FEDE_122.cmd. El exportador importa solo las anotaciones manuales y restaura metadatos inmutables desde la plantilla maestra de 423 eventos. Ver FEDE_B2026_PRIORITY_REVIEW_122_2026-11-29.md.


Verificacion del libro priorizado (2026-11-29): 3/3 pruebas enfocadas aprobadas; 122 filas, 35 campos manuales por fila, 122 hipervinculos a graficos y 27 grupos de desplegables. La exportacion inicial contiene cero anotaciones (correctamente) y el validador incremental devuelve not_started, cero errores estructurales y 423 casos pendientes. Se descubren 518 pruebas en total; la suite completa anterior de 515/515 habia pasado antes de agregar este modulo aislado. No se afirma que la suite de 518 se haya ejecutado completa. Evidencia: reports/fede_liquidity_cycle_priority_workbook_validation_2026-11-29.json.
