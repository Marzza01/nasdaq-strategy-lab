# Fede — matriz maestra de metodología, herramientas e implementación

**Corte:** 8 de diciembre de 2026
**Version:** 19
**Alcance:** exclusivamente Fede. Fabio y Mixta siguen fuera de alcance.
**Estado global:** PARTIAL_RESEARCH; PARTIAL_CODE_AUDIT; INTEGRATION_PENDING.
**Regla:** VERIFIED exige fuente primaria revisada, especificación reproducible, código real inspeccionado y pruebas relevantes. Los captions disponibles, los tests aislados o un documento de reglas no bastan por sí solos.

## 1. Estado de las fuentes

| Fuente | Disponibilidad | Revisión de contenido | Alcance actual |
|---|---|---|---|
| Bootcamp completo | 50/50 captions automáticos oficiales en español; 65,814 cues; hashes comprobados | La disponibilidad no equivale a revisión de las 50 clases | Biblioteca completa; auditoría metodológica parcial |
| Day 4 — Plataformas & Broker | 2,978 cues; 58:08.24 | ASR_CONTENT_REVIEWED; revisión humana de audio/interfaz pendiente | Inventario parcial de herramientas y firmas de fondeo |
| Day 7 — Qué son las velas | 660 cues; 12:14.399 | ASR_CONTENT_REVIEWED; revisión visual pendiente | Anatomía OHLC y lectura cualitativa; sin umbrales |
| Day 15 — Risk Management | 960 cues | ASR_REVIEW_REQUIRED | Histórico 2025; no importar límites al 2026 sin reconciliación |
| Day 17 — Stop Loss / Take Profit | 1,898 cues | Auditoría ASR preliminar; confirmación visual pendiente | Tres referencias de SL, TP en liquidez, BE y parciales; falta cotejo visual |
| Day 19 — Calculate Risk and Entry Types | 794 cues | ASR_REVIEW_REQUIRED | Position sizing y herramientas; falta reconciliación de valores y ticks |
| Day 22 — Daily Bias | Audio primario y transcripción española en Descript | Revisión parcial documentada | Histórico 2025; PDCC sigue ambiguo |
| Day 28 — IFVG | Caption oficial disponible en biblioteca | Regla histórica de cierre corporal pendiente de revalidación audiovisual | No confirma cuerpo vs mecha para 2026 |
| Day 37 — Cuándo NO hacer Trading | Audio primario; exportación ASR en inglés | Revisión pendiente | Abstención histórica 2025 |
| Day 38, 41, 42, 45 y 47 | Captions disponibles en la biblioteca 50/50 | Revisión específica pendiente | Prioridad alta: estrategia integrada, backtesting, ejecuciones y top-down |

La ausencia de un proyecto en el Drive de Descript se registra por separado de la disponibilidad de captions de YouTube. Ver Fede_Source_Coverage_Matrix_v6_2026-12-07.md.

## 2. Estrategia definitiva 2026 — reglas y estado

| Componente | Regla/fuente actual | Estado de especificación |
|---|---|---|
| M1 — apertura/manipulación | Apertura, toma de liquidez/manipulación, reacción a POI, IFVG y objetivo claro; prioridad cuando existe oportunidad temprana | SOURCE_CONFIRMED; detalles y umbrales parciales |
| M2 — continuación | Solo tras ausencia explícita de oportunidad temprana M1; expansión, retroceso a POI e IFVG de continuación | SOURCE_CONFIRMED; detalles parciales |
| M3 — retroceso | Fallback tras ausencia de M1 y de buena entrada de continuación; requiere expansión y retroceso a área de interés | SOURCE_CONFIRMED; especificación parcial; dirección general no inferida |
| Prioridad | M1 → M2 → M3; evidencia desconocida en un escenario previo bloquea el fallback | Regla de enrutamiento manual documentada |
| HTF | Contexto de 1H, 4H y 15m antes de ejecución en 1m | Fuente confirmada; lectura de tendencia sigue manual |
| Sesión NY AM | 09:30–11:00 ET; preparación 15 minutos antes | SOURCE_CONFIRMED |
| Sesión Asia | La fuente dice 08:00–09:30 pero omite AM/PM | ASIA_WINDOW_UNRESOLVED; no autorizar ni 08:00 AM ni 08:00 PM |
| Riesgo | 0.5%–0.7% por trade; un trade por día/sesión según la fuente | SOURCE_CONFIRMED; elección dentro del rango no especificada |
| Break-even | Revisar primer swing intermedio distinto del objetivo final | Destino y condición exacta de mover SL no completamente cuantificados |
| Fin de sesión | Tras TP o SL termina la búsqueda de otra oportunidad en esa sesión | SOURCE_CONFIRMED |
| Objetivo | Debe existir un objetivo claro | No hay distancia universal ni fórmula completa |

## 3. IFVG y estructura

- El módulo raíz de FVG/IFVG implementa geometría de tres velas, cierre corporal estricto para la inversión, causalidad y continuidad temporal opcional.
- El cierre corporal está versionado a Day 28 / Bootcamp 2025. El estado para la estrategia definitiva 2026 sigue unresolved_body_vs_wick.
- No se debe convertir una mecha, un FVG o un IFVG en señal sin contexto, POI, liquidez, temporalidad y evidencia de la fuente.
- Los criterios de swing, quiebre por mecha/cierre, OB, breaker, CISD, SMT, target y path requieren mantener sus auditorías y estados independientes.

## 4. Herramientas y software identificados

| Herramienta | Uso atribuido | Estado |
|---|---|---|
| TradingView | Análisis, gráficos, alertas, replay, Paper Trading, dibujos y ejecución de futuros vía conexión | Uso de Fede descrito en Day 4; detalles de plan/datos actuales no verificados |
| Forex Factory | Calendario de noticias e impacto | Uso descrito; abstención pre-noticia histórica sin umbral 2026 |
| FX Replay | Backtesting por sesión y fechas | Preferencia declarada en Day 4; configuración exacta pendiente |
| Notion | Journal, trading plan y reglas | Uso descrito; plantilla pendiente |
| MetaTrader | Operativa histórica de Forex y herramienta móvil/web | Versión exacta no resuelta; Day 19 amplía Position Sizer |
| Investing.com | Noticias/calendario alternativo | Fede prefiere Forex Factory |
| NinjaTrader | Replicación de cuentas Apex | Uso descrito; copier/configuración no identificados |
| Tradovate / Rithmic | Conexiones de futuros, identificadas con ASR imperfecto | Nombres probables; cotejo visual pendiente |
| Midnight Open | Indicador que Fede dice usar en Day 4 | Configuración y función exacta pendientes |
| Position Sizer Calculator | Herramienta para cálculo de lotaje en MetaTrader, mencionada en Day 19 | Requiere revisar marca, versión, fórmula y parámetros |

Firmas de fondeo históricas mencionadas: FTMO, Funding Pips, Apex Trader Funding, My Funded Futures, Topstep y probablemente The5ers. Sus precios, objetivos, límites y pagos del video de 2025 no se tratan como términos vigentes. La cobertura de brokers de capital propio en Day 4 queda incompleta.

## 5. Estado del código inspeccionado

| Módulo | Qué hace realmente | Estado |
|---|---|---|
| fede_2026_rules.py | Clasifica ventanas de investigación y gate simple de backtest | Asia ahora falla cerrado en autorización; NY AM es la única ventana autorizada en este gate |
| fede_2026_ifvg.py | Detector geométrico FVG/IFVG y controles de causalidad | Código probado; regla corporal histórica, no confirmada para 2026 |
| fede_2026_htf_alignment.py | Evalúa etiquetas manuales 1H/4H/15m | Herramienta manual; no detecta tendencias desde OHLC |
| fede_2026_scenario_precedence.py | Prioridad manual M1/M2/M3 | Herramienta de enrutamiento, no señal |
| fede_2026_model_adjudication.py | Valida registros humanos con evidencia, timecodes y secuencia causal | Validador manual; no clasifica gráficos |
| fede_2026_risk_guard.py | Riesgo Decimal 0.005–0.007, presupuesto por sesión SQLite, TP/SL y concurrencia | Implementación de referencia probada |
| fede_2026_strategy_guard.py | NY AM 09:30–11:00, Asia bloqueada, adjudicación y contexto manual | Implementación de referencia probada |

**Brecha crítica de integración:** los guardrails y el adjudicador v14 no están conectados directamente al pipeline raíz B-2026. Existen esquemas de revisión/gates paralelos que deben reconciliarse antes de integrar. El estado de los módulos anteriores no convierte el modelo completo en VERIFIED.

## 6. Pruebas y límites de validación

- 195/195 pruebas raíz Fede PASS con -W error, en 12 módulos que cubren reglas, IFVG, HTF, precedencia, candidato, ejecución, replay, bracket, sensibilidad, validación y SMT.
- 116/116 pruebas v14 PASS en risk guard, strategy guard y model adjudication.
- py_compile PASS para el gate raíz modificado y sus tests.
- git diff --check PASS.
- No se ejecutó backtest nuevo, no se calculó win rate/P&L, no se generaron señales ni se enviaron órdenes.

Los tests verifican comportamiento de software cubierto; no demuestran rentabilidad, completitud metodológica ni calidad de ejecución real.

## 7. Próximas prioridades

1. Auditar el pipeline raíz B-2026 de extremo a extremo y mapearlo con el esquema manual v14.
2. Revisar Day 8 (tendencias) y Day 9 (quiebre de estructura) para separar lectura de velas, swings y confirmación.
3. Cotejar visualmente Day 17 y revisar ASR de Day 15 y Day 19.
4. Revisar Day 36, Day 38, Day 41, Day 42, Day 45 y Day 47; no limitar el análisis a las lecciones P0 ya estudiadas.
5. Completar inventario de software, replicador, position sizing, costes y brokers con fuentes primarias.
6. Resolver IFVG cuerpo/mecha para 2026 sin importar automáticamente Day 28 histórico.

**Criterio de cierre:** no declarar Fede terminado hasta que cada metodología, variante, herramienta, temporalidad, condición de entrada/salida/invalidación/abstención y regla de riesgo tenga fuente, especificación, implementación y pruebas o una razón explícita para permanecer manual/no implementable.


## 8. Addendum de cierre de gates — 7-dic-2026

El pipeline raíz B-2026 ahora falla cerrado en dos dimensiones:
1. Asia 08:00–09:30 ET: bloqueada como ASIA_WINDOW_UNRESOLVED; se conservan 132 filas del manifiesto y 167 filas de plantilla como investigación pendiente.
2. IFVG cuerpo/mecha: la constante fuente sigue False y unresolved_body_vs_wick. El motor de candidatos y la especificación de ejecución bloquean cualquier fila final NY AM hasta resolver la fuente primaria 2026.

La sensibilidad de 11 variantes muestra 7 casos en los que la mecha precede al cuerpo y retrasos de hasta 95 minutos; 0 señales y 0 trades. El detector Day 28/2025 permanece como proxy histórico y no como regla 2026.

El backtest gate B-2026 está BLOCKED; no habilitar replay hasta resolver IFVG y mantener Asia bloqueada mientras AM/PM no esté aclarado. Ver Fede_B2026_Pipeline_Gate_Audit_v1_2026-12-07.md.


### Corrección de procedencia de artefactos B-2026

Se corrigió source_specification en 387 filas de cuatro CSV generados para indicar que Day 28 es un proxy histórico y que IFVG cuerpo/mecha sigue sin resolver para 2026. Solo cambió la metadata de procedencia; no se modificaron timestamps, event_id, datos, métricas ni estados. Ver Fede_B2026_Pipeline_Gate_Audit_v1_2026-12-07.md.


## 9. Estado de adjudicación IFVG — fuente primaria 2026

La composición primaria disponible de la estrategia definitiva es audio-only. En 14:50–15:00 define IFVG como un FVG invalidado, pero no especifica cuerpo o mecha; el pasaje 19:40–19:50 sobre entrar al cierre es un ejemplo, no un umbral universal.

Day 28/2025 sí tiene captions ASR con referencia explícita al cierre del cuerpo (02:44.640–02:49.229; 12:03.639–12:10.230), pero el caption de 13:19.839–13:24.360 es ambiguo y la revisión humana está pendiente.

Estado final: histórico body-close ASR-supported; 2026 body-vs-wick unresolved. No abrir el backtest. Ver Fede_IFVG_2026_Primary_Source_Adjudication_v1_2026-12-07.md.


## 12. Day 8 y Day 9 ? estructura y confirmaci?n ? 7-dic-2026

| Dominio | Evidencia hist?rica | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Tendencia alcista | HH + HL; impulsos y retrocesos (Day 8) | ASR_CONTENT_REVIEWED | Swing selection visual; sin algoritmo |
| Tendencia bajista | LL + LH; impulsos y retrocesos (Day 8) | ASR_CONTENT_REVIEWED | Swing selection visual; sin algoritmo |
| Tendencia lateral | Precio oscila dentro de zona; mechas pueden tomar extremos (Day 8) | ASR_CONTENT_REVIEWED | Sin umbral/rango cuantitativo |
| BOS | Continuaci?n; cierre m?s all? del swing con desplazamiento (Day 9) | ASR_CONTENT_REVIEWED | Swing externo y displacement sin cuantificar |
| Falso quiebre / toma de liquidez | Penetraci?n sin cierre/desplazamiento suficiente no confirma BOS (Day 9) | ASR_CONTENT_REVIEWED | Adjudicaci?n gr?fica pendiente |
| MSS / CHoCH | Cambio de estructura; CHoCH se usa como nombre alternativo (Day 9) | ASR_CONTENT_REVIEWED | No es regla de entrada completa |
| Estructura interna/externa | Movimientos internos pueden crear liquidez; priorizar contexto HTF (Day 9) | ASR_CONTENT_REVIEWED | Regla de swing y excepciones visuales pendientes |

Los informes son captions autom?ticos espa?oles, fuente hist?rica 2025. Revisi?n humana y visual pendiente; ning?n componente se promueve a VERIFIED ni altera la estrategia definitiva 2026.


## 13. Day 11/12 ? POI, oferta/demanda y liquidez ? 7-dic-2026

| Dominio | Evidencia hist?rica | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Supply/Demand zones | ?reas alrededor del origen/base del impulso; operar en contexto de tendencia (Day 11) | ASR_CONTENT_REVIEWED | L?mites exactos/selecci?n de velas visuales |
| Mitigation | Zona que ya fue visitada/utilizada pierde preferencia para nuevas entradas (Day 11) | ASR_CONTENT_REVIEWED | Excepciones y n?mero de retests no cuantificados |
| Order Flow | Cambio de estructura/contexto puede alterar qu? zonas respetar (Day 11) | ASR_CONTENT_REVIEWED | No es detector aut?nomo; visual pendiente |
| Order Block / Breaker / FVG | Mencionados como POI para lecciones posteriores (Day 11) | MENTIONED_NOT_SPECIFIED | No afirmar que Day 11 define su mec?nica |
| EQH/EQL | M?ximos/m?nimos repetidos como pools de liquidez (Day 12) | ASR_CONTENT_REVIEWED | Tolerancia no cuantificada |
| Swing liquidity | Swing highs/lows e inicios de impulsos como referencias (Day 12) | ASR_CONTENT_REVIEWED | Swing selection visual pendiente |
| Trendline/range liquidity | Trendlines y rangos con liquidez a ambos lados (Day 12) | ASR_CONTENT_REVIEWED | Sin algoritmo de trendline ni sweep |
| Liquidez contraria | Contexto que debe estar generado alrededor del escenario (Day 12) | ASR_CONTENT_REVIEWED | No define se?al ni target determinista |

Day 11/12 son captions autom?ticos hist?ricos 2025. La toma de liquidez se desarrolla en Day 13. Audio humano y visual pendiente; no promover a VERIFIED ni modificar reglas definitivas 2026.


## 14. Day 13 ? liquidity sweep e inducement ? 7-dic-2026

| Dominio | Evidencia hist?rica | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Liquidity sweep | Precio alcanza/saca high o low por mecha o cierre (Day 13) | ASR_CONTENT_REVIEWED | Sin tolerancia/umbral |
| Sweep vs BOS | Sweep no equivale autom?ticamente a BOS; BOS requiere cierre/desplazamiento estructural (Day 9/13) | ASR_CONTENT_REVIEWED | Ejemplos gr?ficos pendientes |
| Continuaci?n vs reversi?n | El sweep no implica giro autom?tico; tendencia y estructura mandan | ASR_CONTENT_REVIEWED | No es se?al aut?noma |
| Confirmaci?n multi-timeframe | Sweep en marco superior y b?squeda de confirmaci?n en marcos inferiores | ASR_CONTENT_REVIEWED | Sin combinaci?n fija de timeframes |
| Liquidez contraria | Stop m?s all? del swing relevante y target en pool opuesto en ejemplo | ASR_CONTENT_REVIEWED | No es f?rmula universal de SL/TP |
| Inducement | Liquidez previa generada antes del pool/POI m?s relevante | ASR_CONTENT_REVIEWED | Sin definici?n cuantitativa |

Day 13 es fuente autom?tica hist?rica 2025; audio/visual pendientes. Ninguna regla se promueve a VERIFIED o al contrato 2026.


## 15. Day 16 ? FVG ? 7-dic-2026

| Dominio | Evidencia hist?rica | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Geometr?a FVG | Patr?n de tres velas; mechas de primera y tercera no se solapan (Day 16) | ASR_CONTENT_REVIEWED | L?mites exactos requieren visual |
| FVG alcista/bajista | Definici?n sim?trica de gap/ineficiencia | ASR_CONTENT_REVIEWED | Algoritmo geom?trico no validado |
| Invalidaci?n FVG | Cierre de vela/cuerpo m?s all? del l?mite invalida en los ejemplos | ASR_CONTENT_REVIEWED | No transferir autom?ticamente a IFVG 2026 |
| Tendencia/contexto | No todos los FVG son v?lidos; contra tendencia pierde relevancia | ASR_CONTENT_REVIEWED | Sin umbral de calidad |
| Multi-timeframe | Contexto HTF y refinamiento LTF con estructura/liquidez | ASR_CONTENT_REVIEWED | Sin jerarqu?a fija |
| Retesteo | Ejercicio did?ctico; Fede dice que no integra su modelo actual de entrada | ASR_CONTENT_REVIEWED | No codificar como gatillo universal |

Day 16 es fuente autom?tica hist?rica 2025. La adjudicaci?n primaria IFVG 2026 permanece separada y sin resolver; gate B-2026 sigue cerrado.


## 16. Day 14 ? psicolog?a y disciplina ? 7-dic-2026

| Dominio | Evidencia de la conversaci?n | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Miedo pre/post operaci?n | Riesgo econ?mico y emocional; aprender a gestionar emociones | ASR_CONTENT_REVIEWED | Hablantes no etiquetados |
| Riesgo asumido | Conocer la p?rdida posible antes de entrar | ASR_CONTENT_REVIEWED | Sin porcentajes ni l?mites cuantitativos |
| Aprendizaje tras p?rdida | Reemplazar remordimiento por aprendizaje/correcci?n | ASR_CONTENT_REVIEWED | Consejo educativo, no regla de setup |
| Break-even | Herramienta de protecci?n, no de beneficio | ASR_CONTENT_REVIEWED | Sin trigger ni distancia |
| Rutina pre-trading | Se menciona experiencia personal; no hay rutina formal | ASR_CONTENT_REVIEWED | No crear checklist a partir de esto |
| Sobreconfianza/sobreoperaci?n | Exceso de confianza puede conducir a sobreoperar | ASR_CONTENT_REVIEWED | Sin l?mite de trades |
| Aceptaci?n de p?rdidas | Aceptar p?rdida previamente asumida | ASR_CONTENT_REVIEWED | Sin protocolo de pausa |

Day 14 es una entrevista con Conra Trades; no atribuir cada intervenci?n a Fede. No hay promoci?n a reglas cuantitativas de riesgo 2026.

## 17. Day 18 ? Order Block ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| OB alcista/bajista | ?ltima vela contraria antes del quiebre/cambio estructural | ASR_CONTENT_REVIEWED | Atribuci?n y swing exacto pendientes |
| BOS + MSS | OB debe liderar a BOS que genere MSS (filtro expresado en clase) | ASR_CONTENT_REVIEWED | No cuantifica displacement |
| Liquidez previa | Toma de liquidez antes de llegar al OB | ASR_CONTENT_REVIEWED | Sin tolerancia/algoritmo |
| OB no mitigado | Zona sin uso previo; tras uso pierde condici?n de POI | ASR_CONTENT_REVIEWED | Ejemplos m?ltiples y regla exacta de mitigaci?n por resolver |
| FVG confluente | FVG puede aumentar calidad del OB | ASR_CONTENT_REVIEWED | No es validaci?n estad?stica |
| Inducement | Liquidez generada hacia el POI/OB | ASR_CONTENT_REVIEWED | Sin definici?n cuantitativa |
| Decisional/extremo | Variantes nombradas y comparadas | MENTIONED_NOT_SPECIFIED | L?mites visuales no adjudicados |
| Refinamiento HTF/LTF | Escalar 4H ? 1H ? 30m y marcos menores | ASR_CONTENT_REVIEWED | Sin jerarqu?a universal |
| Continuaci?n vs retroceso | Priorizar OB alineado con tendencia/continuaci?n | ASR_CONTENT_REVIEWED | Interpretaci?n visual pendiente |
| OB como confluencia | No siempre es gatillo obligatorio | ASR_CONTENT_REVIEWED | Secuencia de entrada completa no definida |
| L?mites del bloque | Mecha, cuerpo, ?ltima vela o serie | CONFLICTING_VARIANTS_RECORDED | No automatizar hasta adjudicar |

Day 18 es fuente hist?rica 2025, captions ASR. Speaker attribution y visual adjudication pendientes. No promover a VERIFIED ni modificar el contrato 2026.


## 18. Day 20 ? Equilibrium / Premium & Discount ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Equilibrium | 50% del rango de swing separa Premium/Discount | ASR_CONTENT_REVIEWED | Swing selection visual |
| Premium | Por encima del 50%; contexto preferente de venta | ASR_CONTENT_REVIEWED | No es gate universal |
| Discount | Por debajo del 50%; contexto preferente de compra | ASR_CONTENT_REVIEWED | No es gate universal |
| Rango | ?ltimo swing high y ?ltimo swing low; actualizar tras BOS | ASR_CONTENT_REVIEWED | Sin algoritmo de pivots |
| HTF context | Menciona 4H, 1H, 15m y diario | ASR_CONTENT_REVIEWED | Sin jerarqu?a fija obligatoria |
| Confluencias | FVG, OB, liquidity sweep y BOS con Premium/Discount | ASR_CONTENT_REVIEWED | Sin cuantificaci?n de probabilidad |
| Data High/Low y AMD | Referencias dentro de ejemplos | MENTIONED_NOT_SPECIFIED | Desarrollo en otras clases |

Day 20 es fuente hist?rica ASR. No imponer Premium/Discount como filtro obligatorio ni promover a regla 2026.

## 19. Day 21 ? psicolog?a, ejecuci?n y journaling ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Desapego del resultado | Asumir p?rdida y no reaccionar al P&L de cada trade | ASR_CONTENT_REVIEWED | Principio psicol?gico |
| Procedimiento de gesti?n | Definir stop, BE y salida por escrito y probarlo | ASR_CONTENT_REVIEWED | Trigger depende del modelo |
| Backtesting | Validar modelo antes de operar capital propio/fondeado | ASR_CONTENT_REVIEWED | Sin tama?o de muestra |
| Tendencia/modelo repetible | Priorizar trades a favor de tendencia con el mismo modelo | ASR_CONTENT_REVIEWED | No redefine setups |
| Journal diario | Registrar emoci?n y error al final de sesi?n | ASR_CONTENT_REVIEWED | Sin esquema de datos obligatorio |
| Revisi?n semanal | Revisar cada d?a y detectar FOMO/contra-tendencia | ASR_CONTENT_REVIEWED | Sin score cuantitativo |
| Riesgo 0.5?1% | Menci?n aproximada ?en el d?a? | AMBIGUOUS_NOT_PROMOTED | No es regla 2026 ni riesgo por trade |

Day 21 es fuente hist?rica ASR; los principios de proceso pueden alimentar el journal, pero no se promueven par?metros de riesgo ni triggers a VERIFIED.


## 20. Day 22 ? Daily Bias / multi-timeframe ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Weekly context | Semana anterior y pools de liquidez relevantes | ASR_CONTENT_REVIEWED | Sin algoritmo de tendencia semanal |
| Daily Bias | Direcci?n del d?a y tendencia; PDH/PDL/Previous Day Close | ASR_CONTENT_REVIEWED | Criterio de direcci?n no totalmente cuantificado |
| HTF structure | 4H/1H: BOS, estructura, POI y liquidez | ASR_CONTENT_REVIEWED | Swing selection visual |
| LTF confirmation | 15m/5m (a veces 3m) para Order Flow/ejecuci?n | ASR_CONTENT_REVIEWED | No usar LTF aislado contra HTF |
| PDH/PDL | High/low de la vela diaria anterior | ASR_CONTENT_REVIEWED | Sin probabilidad/target determinista |
| External/internal liquidity | Daily highs/lows externos; FVG diario interno | ASR_CONTENT_REVIEWED | Adjudicar ejemplos visuales |
| Liquidity ? BOS ? FVG | Sweep/POI y quiebre 15m o menor a favor del contexto | ASR_CONTENT_REVIEWED | No es secuencia universal cerrada |
| Previous Day Close / weekly gap | Referencias nombradas en la clase | MENTIONED_NOT_SPECIFIED | Regla completa pendiente |

Day 22 es fuente hist?rica ASR; no sustituye la jerarqu?a ni los gates del contrato 2026.

## 21. Day 24 ? noticias y Data High/Low ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Calendario | Forex Factory; filtro USD para NASDAQ | ASR_CONTENT_REVIEWED | Lista actual de eventos no validada |
| Noticias rojas | Esperar publicaci?n; no operar antes en este enfoque | ASR_CONTENT_REVIEWED | Sin buffer temporal cuantificado |
| Data High | Extremo superior/mecha de expansi?n de noticia | ASR_CONTENT_REVIEWED | L?mite exacto visual pendiente |
| Data Low | Extremo inferior/mecha de expansi?n de noticia | ASR_CONTENT_REVIEWED | L?mite exacto visual pendiente |
| Data levels como liquidez | Posibles imanes/targets, no visita obligatoria | ASR_CONTENT_REVIEWED | Sin target determinista |
| Contexto | Tendencia + estructura + sweep + POI/FVG/OB | ASR_CONTENT_REVIEWED | Sin entrada universal |
| News execution | A veces esperar apertura tras publicaci?n premarket | ASR_CONTENT_REVIEWED | Sin regla horaria universal |
| Riesgo/ejecuci?n | No cuantifica slippage, spread, buffer ni size | NOT_ESTABLISHED | No codificar gate nuevo |

Day 24 es fuente hist?rica ASR; Data High/Low no es se?al aut?noma. No introducir filtros temporales ni cambios de riesgo en 2026.


## 22. Day 23 ? exceso de confianza y riesgo constante ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Exceso de confianza | Tras rachas ganadoras/primeros retiros se relajan reglas y se sobreopera | ASR_CONTENT_REVIEWED | Principio psicol?gico |
| Riesgo constante | Fede declara 0.5% en cada trade | ASR_CONTENT_REVIEWED | Contrastar Day19/25 y fuente 2026 |
| Evaluaci?n estad?stica | Ejemplo de serie de 20 trades del mismo modelo | ASR_CONTENT_REVIEWED | No es muestra m?nima oficial |
| No forzar trades | Llegar como observador; aceptar no operar 2?3 d?as | ASR_CONTENT_REVIEWED | Sin regla de pausa fija |
| Stop y drawdown | Advierte sobre stop excesivamente ajustado | ASR_CONTENT_REVIEWED | Sin buffer num?rico |
| Gesti?n emocional | Observador interno; emoci?n como informaci?n | ASR_CONTENT_REVIEWED | No es se?al autom?tica |
| Revenge / no stop | Rechaza operar sin SL o vengarse del mercado | ASR_CONTENT_REVIEWED | Principio de cumplimiento |

Day 23 aporta un riesgo hist?rico expl?cito de 0.5% por trade, no promovido a 2026.

## 23. Day 25 ? tomar una p?rdida y clasificar trades ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| P?rdida v?lida | Trade conforme al modelo puede terminar en SL por probabilidades | ASR_CONTENT_REVIEWED | Definir quality tags con fuentes 2026 |
| Error de proceso | Contra tendencia/retroceso/FOMO fuera del plan | ASR_CONTENT_REVIEWED | Depende del modelo vigente |
| Journal | Bias, confluencias, riesgo, trade type, emociones y correcciones | ASR_CONTENT_REVIEWED | Esquema de datos completo pendiente |
| No trade | No operar si faltan confirmaciones | ASR_CONTENT_REVIEWED | No es ausencia de progreso |
| L?mites diarios | Trading plan debe tener m?ximo de trades y riesgo diario | ASR_CONTENT_REVIEWED | Valores no cuantificados |
| Revenge trading | No abrir trade contrario autom?ticamente tras p?rdida | ASR_CONTENT_REVIEWED | Revalidar bias antes de reentrada |
| Una operaci?n/d?a | Preferencia personal de evitar segundo trade salvo bias incorrecto | MENTIONED_NOT_SPECIFIED | No convertir en hard cap |
| Resultados -0.5 a -0.7 / +1 a +2 | Ejemplos personales de resultados | ANECDOTAL_NOT_PROMOTED | No es riesgo ni R:R oficial |

Day 25 aporta criterios de journal y clasificaci?n de p?rdidas, pero no fija valores cuantitativos 2026.


## 24. Day 26 ? SMT / correlaci?n externa ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| SMT definition | Divergencia de high/low entre activos correlacionados | ASR_CONTENT_REVIEWED | Emparejamiento exacto de swings |
| NQ vs ES | NQ es el instrumento; S&P 500 aporta confirmaci?n | ASR_CONTENT_REVIEWED | Sin threshold de correlaci?n |
| DXY | Factor externo mencionado, poco usado por Fede en NASDAQ | ASR_CONTENT_REVIEWED | No es gate de NASDAQ |
| Bullish/Bearish SMT | Un activo toma low/high y el otro no | ASR_CONTENT_REVIEWED | L?mite visual/sincron?a pendiente |
| HTF/LTF | SMT en todos los marcos; HTF aporta contexto superior | ASR_CONTENT_REVIEWED | Sin jerarqu?a fija cuantificada |
| Continuation SMT | Preferir SMT a favor de HTF; no forzar ni contra tendencia | ASR_CONTENT_REVIEWED | Requiere contexto |
| Protected high/low | SMT + HTF trend + BOS/FVG; stop beyond protected level en ejemplo | MENTIONED_NOT_SPECIFIED | No formalizar patr?n a?n |
| SMT lifecycle | Tras completar movimiento buscado, el nivel pasa a ser liquidez | ASR_CONTENT_REVIEWED | Trigger exacto visual |
| SMT exit info | Sweep de nivel relevante en activo correlacionado puede advertir de salida | ASR_CONTENT_REVIEWED | No es salida autom?tica |
| Failed BOS | Se menciona como concepto estudiado, pero no usado por el ponente | NOT_CURRENT_METHOD | No implementar |

Day 26 es fuente hist?rica ASR. SMT queda como confluencia externa, no como se?al aut?noma ni gate 2026.

## 25. Day 27 ? premarket ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Pre-open analysis | Sentarse 15?30 min antes; revisar bias y HTF | ASR_CONTENT_REVIEWED | Checklist completo no especificado |
| Bias update | Open puede cambiar contexto y bias | ASR_CONTENT_REVIEWED | Regla de update no cuantificada |
| Premarket entries | Fede dice que solo las toma con Data High/Low | ASR_CONTENT_REVIEWED | Declaraci?n personal 2025 |
| Personal routine | Rutina de vida para llegar tranquilo | ASR_CONTENT_REVIEWED | No universal/codificable |
| Session window | Ejemplo personal 9?11 NY | MENTIONED_NOT_SPECIFIED | No convertir en horario oficial |
| No forced trades | No premarket un d?a no implica p?rdida; no obligarse | ASR_CONTENT_REVIEWED | Principio conductual |

Day 27 es fuente hist?rica ASR. No crear gates de horario ni rutinas obligatorias para el contrato 2026.


## 26. Day 28 ? Inverse Fair Value Gap ? 7-dic-2026

| Dominio | Evidencia de la clase hist?rica | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| IFVG definition | FVG invalidado que se usa como entrada | ASR_CONTENT_REVIEWED | No equivale autom?ticamente a regla 2026 |
| Body-close invalidation | Cuerpo cierra/desplaza m?s all? del FVG | HISTORICAL_ASR_SUPPORTED | Audio/gr?fico humano pendiente |
| Wick vs fill | Tocar/rellenar no invalida autom?ticamente; mecha puede respetar | ASR_CONTENT_REVIEWED | Ejemplo 13:19?13:24 ambiguo |
| Liquidity first | Toma de liquidez previa mencionada como contexto | ASR_CONTENT_REVIEWED | No promovido a 2026 |
| Unique FVG path | Un ?nico FVG claro hacia la liquidez; m?ltiples pueden invalidar selecci?n | ASR_CONTENT_REVIEWED | Algoritmo de selecci?n pendiente |
| Direct IFVG entry | Entrada directa tras invalidaci?n, en ejemplo, sin esperar necesariamente BOS/retest | ASR_CONTENT_REVIEWED | No es contrato 2026 confirmado |
| Multi-timeframe | Escalar 5m/3m/2m/1m para claridad | ASR_CONTENT_REVIEWED | Sin jerarqu?a fija |
| SL/TP | Stop en vela IFVG o swing; target high/low/liquidez cercana | EXAMPLES_ONLY | No es regla universal |
| Definitive 2026 body-vs-wick | Fuente primaria audio-only no especifica umbral | UNRESOLVED | B-2026 gate CLOSED |

Day 28 hist?rico queda revisado como ASR. No promover sus reglas 2025 al contrato definitivo 2026. El gate B-2026 permanece cerrado.


## 27. Day 29 ? Post-Trading ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Post-trade journal | Documentar raz?n, correcciones, errores y emociones | ASR_CONTENT_REVIEWED | Esquema completo pendiente |
| Session cut-off | No extender AM a lunch/PM por FOMO | ASR_CONTENT_REVIEWED | Horario personal |
| Trade limit | Menciona dos trades por d?a | ASR_CONTENT_REVIEWED | Confirmar contra plan Day31/2026 |
| No-trade days | D?as sin entrada son v?lidos | ASR_CONTENT_REVIEWED | Principio conductual |
| Weekly review | Revisi?n semanal y backtesting | ASR_CONTENT_REVIEWED | Cadencia exacta personal |
| Disconnect routine | Caminar/actividad externa tras sesi?n | ASR_CONTENT_REVIEWED | No es regla t?cnica |

## 28. Day 30 ? Quarter Theory / True Open ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Fractal quarters | A?o 4x3 meses; d?a 4x6h; sesi?n 4x90m | ASR_CONTENT_REVIEWED | Sin validaci?n estad?stica |
| Session map | Asia, London, NY AM, NY PM en bloques te?ricos | ASR_CONTENT_REVIEWED | DST/feriados y mapping exacto |
| Friday | Excluido del ciclo normal descrito | ASR_CONTENT_REVIEWED | Regla contextual hist?rica |
| Q1-Q4 sequences | Continuaci?n/acumulaci?n/manipulaci?n/distribuci?n/retracci?n | ASR_CONTENT_REVIEWED | No es patr?n determinista |
| True Open | Inicio de Q2; ejemplo NY AM 07:30 | ASR_CONTENT_REVIEWED | Hora depende de sesi?n/DST |
| True Open direction | Ventas arriba; compras abajo | ASR_CONTENT_REVIEWED | Filtro, no se?al aut?noma |
| Killzone | 90m dentro de bloque de 6h, ventanas operativas m?s espec?ficas | ASR_CONTENT_REVIEWED | No reemplaza horarios de sesi?n 2026 |

## 29. Day 31 ? Trading Plan y A+ setup ? 7-dic-2026

| Dominio | Evidencia del snapshot 2025 m?s reciente | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Plan contents | Horario, activos, riesgo, tama?o, entradas/salidas, gesti?n, confluencias permitidas/prohibidas | ASR_CONTENT_REVIEWED | Visual del plan pendiente |
| Risk per trade | 0.5% | ASR_CONTENT_REVIEWED | Contrastar fuentes 2026 |
| Daily risk cap | 1% m?ximo | ASR_CONTENT_REVIEWED | Contrastar fuentes 2026 |
| Daily trade limit | 2 trades; prohibido 3 | ASR_CONTENT_REVIEWED | Contrastar con c?digo/2026 |
| Session | Premarket 08:45/09?09:30; trade 09:30?11 NY; no PM; excepci?n lunch condicional | ASR_CONTENT_REVIEWED | No promover horario sin 2026 |
| Journal | Notion diario sin excepci?n | ASR_CONTENT_REVIEWED | Campos de journal se detallan en Day33 |
| News restriction | No operar antes de CPI/PPI/FOMC/NFP y otros rojos especificados | ASR_CONTENT_REVIEWED | Buffer/event list incompleta |
| Bias restriction | No contra Daily Bias ni retroceso contra tendencia | ASR_CONTENT_REVIEWED | Contexto por setup |
| IFVG/CISD gate | No entrar sin IFVG o CISD | ASR_CONTENT_REVIEWED | IFVG body-vs-wick 2026 unresolved |
| A+ process | Bias claro, HTF POI/estructura, continuaci?n, liquidez contraria, IFVG/CISD/FVG, SMT | ASR_CONTENT_REVIEWED | No cuantifica score ni exige todas las confluencias en cada trade |
| SL/TP/BE | SL ?ltimo swing/vela IFVG; TP primera liquidez; BE tras ruptura del m?ximo en ejemplo | EXAMPLES_ONLY | Regla completa no universal |

Day31 es snapshot hist?rico 2025 y separa plan antiguo/nuevo. No promover sus par?metros al contrato 2026 sin reconciliaci?n con fuentes primarias y c?digo vigente.


## 30. Day 32 ? Internal/External Range Liquidity ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| IRL | FVG/ineficiencias en temporalidad diaria | ASR_CONTENT_REVIEWED | L?mites visuales de FVG |
| ERL | Swing highs/lows diarios relevantes | ASR_CONTENT_REVIEWED | Algoritmo de swing |
| IRL ? ERL | Precio puede moverse entre FVGs y swings externos | ASR_CONTENT_REVIEWED | No es secuencia garantizada |
| Trend continuation | Sweep ERL sin BOS puede permitir continuaci?n al siguiente ERL | ASR_CONTENT_REVIEWED | Confirmaci?n visual de estructura |
| HTF map | Diario/semanal con refinamiento 4H/1H/LTF | ASR_CONTENT_REVIEWED | Jerarqu?a exacta por setup |
| PDH/PDL/close | Referencias de d?a anterior | ASR_CONTENT_REVIEWED | Sin reglas cuantitativas |
| NQ/ES SMT | Divergencia de ERL entre ?ndices aporta contexto | ASR_CONTENT_REVIEWED | Swing matching pendiente |

La clase se titula estructura interna/externa, pero define espec?ficamente liquidez interna/externa diaria. No generalizar m?s all? de esa definici?n.

## 31. Day 33 ? Journal ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Daily record | Fecha y bias del d?a | ASR_CONTENT_REVIEWED | Plantilla visual pendiente |
| Confluences | Sweep, FVG/IFVG, BSL/SSL, SMT, CISD, continuaci?n | ASR_CONTENT_REVIEWED | Cat?logo completo por trade |
| Trade grade | A/A+; 5/6 confluencias como ejemplo de calidad | ASR_CONTENT_REVIEWED | Score subjetivo, no probabilidad |
| Execution | Timeframes, entrada, stop, target, resultado | ASR_CONTENT_REVIEWED | Schema visual pendiente |
| No-trade reason | Registrar por qu? no se oper? | ASR_CONTENT_REVIEWED | Taxonom?a de motivos |
| Ideal trade | Registrar el mejor trade que pudo hacerse | ASR_CONTENT_REVIEWED | Comparaci?n con trade ejecutado |
| Emotions/errors | Identificar FOMO, exceso de confianza, contra 4H/CISD | ASR_CONTENT_REVIEWED | Etiquetas cuantitativas |
| Mandatory journal | Registrar todos los d?as, con o sin trade | ASR_CONTENT_REVIEWED | Implementaci?n en plataforma 2026 |

## 32. Day 34 ? CISD ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| CISD definition | Change in State of Delivery / cambio de Order Flow | ASR_CONTENT_REVIEWED | Nivel exacto pendiente |
| Liquidity sweep | Sweep de key level y reversi?n r?pida | ASR_CONTENT_REVIEWED | Sin tolerancia cuantitativa |
| Anchor level | ?ltima vela contraria/serie; close o open siguiente | VARIANTS_RECORDED | Adjudicaci?n visual |
| Body close | Cuerpo cierra m?s all? del nivel | ASR_CONTENT_REVIEWED | Sin body-size/displacement threshold |
| CISD vs CHoCH | CISD puede preceder y existir sin BOS/CHoCH | ASR_CONTENT_REVIEWED | Mantener detectores separados |
| Entry model | Retroceso a FVG/CISD; IFVG/SMT/sweep como confluencia | ASR_CONTENT_REVIEWED | No es entrada aut?noma |
| Multi-timeframe | 5m para lectura, LTF para refinar | ASR_CONTENT_REVIEWED | Sin jerarqu?a fija |
| SL/TP | Ejemplos con ?ltimo swing y primer nivel de liquidez | EXAMPLES_ONLY | Sin regla universal |

Day34 es fuente hist?rica ASR. CISD se mantiene separado de CHoCH/BOS e IFVG. No promover a gate 2026 sin evidencia primaria.


## 33. Day 35 ? simplificaci?n del modelo ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Core workflow | Daily Bias, liquidez, HTF, sweep/POI, IFVG/CISD/BOS-FVG | ASR_CONTENT_REVIEWED | Reconciliar gates 2026 |
| Avoid overfiltering | No a?adir confluencias redundantes ni exigir Quarter Theory/OB4H siempre | ASR_CONTENT_REVIEWED | No quitar gates confirmados |
| Trend priority | No operar contra tendencia solo por se?ales LTF | ASR_CONTENT_REVIEWED | Criterio objetivo en 2026 |

## 34. Day 36 ? metodolog?a de backtesting ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Platform | FX Replay preferida; TradingView alternativa | ASR_CONTENT_REVIEWED | Disponibilidad/precio actual no verificado |
| Instruments | MNQ y ES side-by-side para NQ/ES SMT | ASR_CONTENT_REVIEWED | Datos/contratos hist?ricos |
| Session replay | Next Session/custom time; ejemplo 08:30 NY | ASR_CONTENT_REVIEWED | DST y data settings |
| Hypothesis first | Probar IFVG, SMT, CISD, Data High/Low o regla de stop | ASR_CONTENT_REVIEWED | Definir hip?tesis antes de test |
| Full strategy test | Top-down 4H/1H/15m/LTF | ASR_CONTENT_REVIEWED | Protocolo estad?stico completo |
| Variable isolation | Comparar stop IFVG candle vs ?ltimo swing low | ASR_CONTENT_REVIEWED | Tama?o de muestra/validaci?n |
| Data collection | Frecuencia, trades v?lidos, stops, targets, R:R y resultados | ASR_CONTENT_REVIEWED | Schema formal pendiente |
| Sample | 20 d?as/trades como ejemplo | EXAMPLE_ONLY | No es m?nimo universal |

## 35. Day 37 ? no-trade gates ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| No trend-aligned setup | Si no hay entrada a favor de tendencia, salir del mercado | ASR_CONTENT_REVIEWED | Definir con reglas 2026 |
| POI retracement | No operar solo el retroceso hacia POI; esperar reacci?n | ASR_CONTENT_REVIEWED | Trigger objetivo pendiente |
| HTF bias unclear | No forzar trade cuando Daily/4H no da claridad | ASR_CONTENT_REVIEWED | Umbral no cuantificado |
| Internal accumulation | Evitar estructura interna sin toma de liquidez externa relevante | ASR_CONTENT_REVIEWED | Definir IRL/ERL objetivamente |
| Lateral price action | No operar sin desplazamiento/direcci?n clara | ASR_CONTENT_REVIEWED | Detector de rango pendiente |
| Friday reversal | M?s cautela por posible reversal | MENTIONED_NOT_SPECIFIED | No es prohibici?n |
| News | Esperar reacci?n posterior a noticia roja | ASR_CONTENT_REVIEWED | Buffer en Day24/31, no aqu? |

Day35?37 son fuentes hist?ricas ASR. No crear hard gates 2026 sin thresholds verificables.


## 36. Day 38 ? A+ setup y estrategia de Fede ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Daily Bias | Claro antes del open, usando Previous Day Candle Close | ASR_CONTENT_REVIEWED | Algoritmo 2026 |
| Liquidity sweep | Toma de liquidez relevante | ASR_CONTENT_REVIEWED | Selecci?n objetiva de nivel |
| POI | FVG, OB o Breaker Block | ASR_CONTENT_REVIEWED | Reglas por POI |
| Continuation | Operaci?n debe ser continuaci?n a favor de estructura | ASR_CONTENT_REVIEWED | Criterio por setup |
| Opposite liquidity | Liquidez contraria generada | ASR_CONTENT_REVIEWED | Umbral de generaci?n |
| IFVG | Necesario en checklist A+ | ASR_CONTENT_REVIEWED | Body-vs-wick 2026 unresolved |
| FVG retest | Paso 7 del checklist A+ | ASR_CONTENT_REVIEWED | Contrastar entrada directa Day28 |
| SMT | Paso 8 / confirmaci?n NQ-ES | ASR_CONTENT_REVIEWED | Swing matching |
| Risk plan | 0.5%/trade; 1%/day; max 2 trades | HISTORICAL_2025_SNAPSHOT | No promover sin 2026 |
| Session/journal | 09:30?11 NY; Notion diario; no PM | HISTORICAL_2025_SNAPSHOT | No promover sin 2026 |

## 37. Day 39 ? repetitive-pattern review ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Weekly replay | Friday 14:30; TradingView replay Mon 02:00?Fri | ASR_CONTENT_REVIEWED | Horario personal |
| Ideal vs actual | Comparar trade perfecto con ejecuci?n real/no-trade | ASR_CONTENT_REVIEWED | Campos de journal |
| Pattern tags | Bias, direcci?n, entrada, TP, BE, FOMO, no-trade | ASR_CONTENT_REVIEWED | Taxonom?a completa |
| Process correction | Identificar error repetido y probar correcci?n | ASR_CONTENT_REVIEWED | Validaci?n fuera de muestra |

## 38. Day 40 ? funded accounts / copier infrastructure ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Apex Trade Copier | Replicar cuentas Apex desde una cuenta l?der | ASR_CONTENT_REVIEWED | Reglas actuales de firma |
| TradingView integration | TradingView con Tradovate; Rithmic como alternativa | ASR_CONTENT_REVIEWED | Compatibilidad actual |
| Cross-firm copier | Herramienta externa multi-firma/broker | NOT_IDENTIFIED | Nombre/funci?n exacta pendiente |
| Firms mentioned | Apex, My Funded Futures, Topstep | HISTORICAL_MENTIONS | Pol?ticas actuales no verificadas |
| Copy permissions | Consultar cada firma; payout/terms var?an | ASR_CONTENT_REVIEWED | Verificaci?n contractual por firma |

Este cap?tulo es infraestructura operacional, no metodolog?a de entrada ni recomendaci?n de proveedor.

## 39. Day 41 ? futures strategy backtesting ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Weekly backtest | TradingView y FX Replay | ASR_CONTENT_REVIEWED | Formalizar protocolo |
| No hindsight | Analizar como si no se conociera el futuro del gr?fico | ASR_CONTENT_REVIEWED | Audit look-ahead formal |
| Top-down | Semana/diario/4H/1H/15m/LTF | ASR_CONTENT_REVIEWED | Checklist reproducible |
| NQ/ES | Gr?ficos paralelos para SMT | ASR_CONTENT_REVIEWED | Sincronizaci?n de datos |
| A+ confluence | Sweep, POI, FVG/IFVG, CISD, SMT, retest | ASR_CONTENT_REVIEWED | Variantes separadas |
| Re-entry/scale-in | Segunda posici?n 0.25% tras confirmaci?n adicional | EXAMPLE_ONLY | Agregaci?n de riesgo pendiente |
| Stops/targets | ?ltimo swing o vela IFVG; target liquidez cercana | EXAMPLES_ONLY | No universal |
| R:R | 1:2 / 1:2.75 en ejemplos | EXAMPLE_ONLY | No es par?metro fijo |

Day38?41 son fuentes hist?ricas ASR; no promover al contrato 2026 sin reconciliaci?n primaria, visual y de riesgo agregado.


## 40. Day 42 ? live winning trade ? 7-dic-2026

| Dominio | Evidencia del ejemplo | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| HTF context | 4H bearish; swing high respected | ASR_CONTENT_REVIEWED | Visual swing adjudication |
| Sweep/SMT | 15m high sweep; NQ/ES SMT | ASR_CONTENT_REVIEWED | Matching visual |
| Confirmation | CISD 5m + FVG/IFVG | ASR_CONTENT_REVIEWED | Exact candle boundary |
| Entry | IFVG invalidation | ASR_CONTENT_REVIEWED | Body/wick 2026 unresolved |
| SL | Above last swing vs IFVG candle | EXAMPLE_VARIANTS | Backtest comparison |
| TP | Nearest 15m swing low/liquidity | EXAMPLE_ONLY | No universal target |
| Result | 0.5% risk, about 1.8R, under 1% day | EXAMPLE_ONLY | No performance inference |

## 41. Day 43 ? scaling/funded accounts ? 7-dic-2026

| Dominio | Evidencia del plan personal | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Evaluation | Apex 50k; ~6% target / ~5% trailing drawdown | HISTORICAL_MENTION | Firm rules currentness not checked |
| Evaluation risk | 1% per trade | HISTORICAL_PERSONAL_PLAN | Not 2026 risk |
| Funded risk | 0.5% per trade | HISTORICAL_PERSONAL_PLAN | Not universal |
| Multi-account | Copy trades to several accounts | ASR_CONTENT_REVIEWED | Firm copier permission |
| Cross-firm | Apex, My Funded Futures, Topstep | HISTORICAL_MENTION | Current policies unverified |
| Personal capital | Aspirational growth plan | PERSONAL_SCENARIO | Not recommendation |

## 42. Day 44 ? Forex adaptation ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Instrument | EUR/USD; GBP/USD as possible SMT pair | ASR_CONTENT_REVIEWED | Pair-specific validation |
| HTF context | Daily bias, 4H/1H structure | ASR_CONTENT_REVIEWED | Separate from NQ stats |
| Entry model | Liquidity sweep, BOS, FVG/IFVG/retest | ASR_CONTENT_REVIEWED | Instrument-specific rules |
| CISD | Mentioned, little used in this test | ASR_CONTENT_REVIEWED | Optional confluence |
| Session | 08:30?09:30 and after 09:30 NY | HISTORICAL_ASSET_SPECIFIC | News/calendar gate |
| Spread | Must account for spread and nearer targets | ASR_CONTENT_REVIEWED | Quantitative spread threshold |
| Results | Example backtest, not broad sample | EXAMPLE_ONLY | Statistical validation absent |

## 43. Day 45 ? live losing trade / risk recap ? 7-dic-2026

| Dominio | Evidencia del ejemplo | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Risk per trade | 0.5% | ASR_CONTENT_REVIEWED | Historical snapshot |
| Daily max loss | ~1%; stop after two losses | ASR_CONTENT_REVIEWED | Reconcile 2026 code |
| Entry quality | Entry before external sweep identified as avoidable | ASR_CONTENT_REVIEWED | Visual trade adjudication |
| Valid loss | Main trade considered acceptable despite loss | ASR_CONTENT_REVIEWED | Distinguish process/outcome |
| BE | Move after relevant high/level | EXAMPLE_ONLY | No universal rule |
| Add-on | Second entry after FVG/IFVG; first stop to BE | EXAMPLE_ONLY | Aggregate risk not specified |

Day42/45 are individual live case studies, Day43 is personal prop-firm scaling, Day44 is Forex adaptation. Keep all separate from definitive NQ rules 2026.


## 44. Day 46 ? LLC/business administration ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| US LLC | Experiencia personal de constituci?n | NON_TRADING_TOPIC | Legal/tax advice not verified |
| Mercury | Cuenta bancaria empresarial mencionada | HISTORICAL_MENTION | Elegibilidad/pol?ticas actuales no verificadas |
| Costs/states | Costos y estados mencionados | HISTORICAL_MENTION | No usar como precios/gu?a actuales |

## 45. Day 47 ? top-down workflow ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Daily bias | Previous Day Candle Close, PDH/PDL | ASR_CONTENT_REVIEWED | Regla exacta 2026 |
| HTF structure | 4H/1H direction and swings | ASR_CONTENT_REVIEWED | Swing algorithm |
| External liquidity | Daily swing highs/lows | ASR_CONTENT_REVIEWED | Level selection |
| POI | FVG/IFVG/OB | ASR_CONTENT_REVIEWED | Visual boundaries |
| MTF confirmation | 15m BOS/retest | ASR_CONTENT_REVIEWED | Setup-specific |
| LTF execution | Lower timeframe entry after clarity | ASR_CONTENT_REVIEWED | Trigger exact |
| SMT | Prefer aligned with trend and external liquidity | ASR_CONTENT_REVIEWED | Pair/swing matching |
| No-trade gate | Do not descend to LTF without HTF/MTF clarity | ASR_CONTENT_REVIEWED | Quantified clarity threshold |

## 46. Day 48 ? psychology/motivation ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Work/practice | Backtesting, journal, practice and review | ASR_CONTENT_REVIEWED | Process cadence |
| Emotional discipline | Avoid rushing and impulsive concept changes | ASR_CONTENT_REVIEWED | No numeric score |
| No-trade acceptance | Do not enter out of obligation | ASR_CONTENT_REVIEWED | Reinforces Day37 |
| News restriction | CPI/PPI/FOMC/NFP | ASR_CONTENT_REVIEWED | Buffer from Day24/31 |

## 47. Day 49 ? profit management / capital plan ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Reserve buffer | Accumulate payout cushion | HISTORICAL_PERSONAL_PLAN | Not a user recommendation |
| Prop scaling | Reinvest after multiple consistent payouts | HISTORICAL_PERSONAL_PLAN | Firm policies currentness |
| Personal capital | Keep personal trading capital a fraction of total assets | PERSONAL_OPINION | Not individualized advice |
| Diversification | Real estate, crypto, stocks, business | PERSONAL_OPINION | Outside Fede signal model |
| LLC/payouts | US LLC/bank use | HISTORICAL_MENTION | Legal/tax/banking verification |

## 48. Day 50 ? course closure ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Process review | After losses, audit own execution before adding concepts | ASR_CONTENT_REVIEWED | Reinforces journal |
| Course sequence | Follow 50 lessons in order | ASR_CONTENT_REVIEWED | No new trading rule |
| Goals | Document why trading and personal goals | ASR_CONTENT_REVIEWED | Non-technical |
| New method | None | NONE | Course closure |

Day46/49 are business/financial context, not trading rules. Day47 is top-down technical workflow. Day48/50 are process/psychology.


## 49. Day 6 ? market sessions ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado de revisi?n | Pendiente / l?mite |
|---|---|---|---|
| Asia | 20:00?00:00 NY | ASR_CONTENT_REVIEWED | Instrument specific |
| London | 02:00?05:00 NY | ASR_CONTENT_REVIEWED | DST/calendar |
| NY AM | ~08:30?11:00 NY; cash open 09:30 | ASR_CONTENT_REVIEWED | Distinguish premarket/news/open |
| Lunch | ~12:00?13:00 NY | ASR_CONTENT_REVIEWED | Personal avoidance |
| NY PM | ~13:30?16:00 NY | ASR_CONTENT_REVIEWED | Instrument specific |
| Session choice | NQ prefers NY; FX London/NY | ASR_CONTENT_REVIEWED | No universal session |

## 50. Day 15 ? risk tiers ? 7-dic-2026

| Contexto | Risk snapshot from class | Status | Notes |
|---|---|---|---|
| Beginner | ~0.5% per trade | HISTORICAL_GUIDANCE | Not universal |
| Advanced | Up to ~1% per trade | HISTORICAL_GUIDANCE | Not current model default |
| Forex prop example | ~1% per trade; firm max loss examples ~10% | HISTORICAL_VARIANT | Provider rules not current |
| Futures prop example | ~0.5% beginner / up to 1% advanced; firm max loss examples ~5% | HISTORICAL_VARIANT | Provider rules not current |
| Funded personal plan | 0.5% per trade | CROSS_SUPPORTED | Day31/38, 1% daily max separately |
| Own capital | 2.5?10% scenarios | HIGH_RISK_PERSONAL_OPINION | Never promote to implementation |

## 51. Day 17 ? stop loss and take profit ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado | Pendiente |
|---|---|---|---|
| SL structural | Beyond relevant swing | ASR_CONTENT_REVIEWED | Buffer/swing algorithm |
| SL IFVG | Beyond IFVG creating candle | ASR_CONTENT_REVIEWED | Visual boundary |
| SL POI | Beyond relevant zone | ASR_CONTENT_REVIEWED | Setup-specific |
| TP | Nearest clear liquidity/swing | ASR_CONTENT_REVIEWED | Target selection |
| BE | After structural progress/confirmation | ASR_CONTENT_REVIEWED | Exact gate |
| Partials | Close some contracts, leave remainder | EXAMPLE_VARIANT | Percentage not fixed |
| R:R | No universal fixed ratio | ASR_CONTENT_REVIEWED | Test by setup |

## 52. Day 19 ? position sizing and order types ? 7-dic-2026

| Dominio | Evidencia de la clase | Estado | Pendiente |
|---|---|---|---|
| Position Sizer | MT4/MT5 calculator for Forex lot sizing | ASR_CONTENT_REVIEWED | Vendor identity |
| TradingView tool | Long/Short Position risk/size visualization | ASR_CONTENT_REVIEWED | Platform version |
| Formula | Risk amount / loss per unit at stop | ASR_CONTENT_REVIEWED | Currency conversion/fees |
| MNQ | ~2 USD per point in example | ASR_SUPPORTED | Confirm official spec |
| NQ | ~20 USD per point in example | ASR_SUPPORTED | Confirm official spec |
| Order types | Market vs limit; Fede prefers confirmation vs blind limit | ASR_CONTENT_REVIEWED | Exact execution preference |
| Partials | Split contracts across targets | EXAMPLE_VARIANT | Not mandatory |

Day15 risk tiers are historical and context-dependent; funded plan 0.5% per trade/1% daily is separately supported by Day31/38/45. Day19 sizing tools must not bypass instrument specifications and risk caps.


## 53. Reconciliaci?n de estados 1?50 ? 7-dic-2026

| ?rea | Estado documental | Estado 2026 | Bloqueo |
|---|---|---|---|
| Corpus 50 lecciones | CAPTIONS_AVAILABLE 50/50 | No implica validaci?n | ASR no es audio humano |
| Informes individuales | REPORT_PRESENT 50/50 | No implica implementaci?n | Scope vs technical review |
| Day15 risk | ASR reviewed; category table ambiguous | Fuente 2026 prevalece | No importar 1%/2.5?10% |
| Day17 SL/TP | ASR reviewed; variantes documentadas | Reglas finales por setup pendientes | Swing/IFVG/BE/buffer |
| Day19 sizing | Native transcript complete; tools named | No usar point value ambiguo | Contract spec/costs/slippage |
| Day28 IFVG | Official YouTube captions recovered; ASR reviewed | Body-vs-wick unresolved in definitive source | Gate cerrado |
| Day34 CISD | ASR reviewed; distinct from CHoCH | No implementado desde esta clase | Anchor open/close/series |
| Day36/41 backtest | Workflow documented | OOS/statistical protocol incomplete | Costs/look-ahead/sample |
| Day44 Forex | Adaptation documented | Separate profile only | No mezclar con NQ |
| Day40/43 prop copier | Historical tools/firm mentions | Not part of signal model | Current permissions/payouts |

Los 50 d?as tienen informe individual; la profundidad de revisi?n var?a. No elevar ning?n estado a VERIFIED por existencia de captions o informe.

## Addendum - 2025 Day Trading strategy source review (2026-12-08)

tbkXsppmGcU is now ASR_CONTENT_REVIEWED; see FEDE_2025_BEST_DAY_TRADING_STRATEGY_PRIMARY_REVIEW_2026-12-08.md.

The historical sequence includes daily structure/bias, 4H/1H refinement, liquidity mapping, sweep plus structural follow-through, POI reaction, continuation IFVG, one-clear-FVG path filtering, timeframe selection, stop below the IFVG-creating candle and a relevant swing-liquidity target. An alternative FVG-reaction/retracement variant is kept separate. The source's NY 09:30-11:00 example is not treated as a universal session gate because the speaker later describes use in other sessions.

This is a 2025 caption-based review only. It does not establish fixed risk, a BE rule, trade-frequency cap, universal R:R or deterministic timeframe algorithm. It does not resolve the definitive 2026 IFVG body-versus-wick question.

No definitive-2026 gate changes: IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick remains; Asia remains unresolved; B-2026 backtest remains blocked.

## Addendum - Turtle Soup methodology source review (2026-12-08)

wlsa-_ef7vI is now ASR_CONTENT_REVIEWED; see FEDE_TURTLE_SOUP_STRATEGY_PRIMARY_REVIEW_2026-12-08.md.

Record Turtle Soup as a separate liquidity-reversal model: higher-timeframe bias, external liquidity, internal sweep, reversal evidence and POI reaction. It may combine with FVG/IFVG, OB, Breaker, SMT, structure break and discount/equilibrium, but these are distinct confluences. The source explicitly warns that not every liquidity sweep inside a POI is Turtle Soup.

Preserve the execution variants separately: structure-break confirmation versus reversal-candle/IFVG entry; stop beyond the protected swing; target first 15m swing or opposite external liquidity. NY, Asia and London examples mean the NY window is not universal. No deterministic risk sizing, BE, partials, or universal target is defined.

The wick-sweep description belongs to Turtle Soup and does not define IFVG invalidation for definitive 2026. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick remains; Asia remains unresolved; B-2026 backtest remains blocked.

## Addendum - historical 2024 trading-plan review (2026-12-08)

tRmmte23LN4 is now ASR_CONTENT_REVIEWED; see FEDE_2024_TRADING_PLAN_PRIMARY_REVIEW_2026-12-08.md.

Record the plan as process/risk context: one market/instrument, one time window and one strategy; 30-45 minute premarket preparation; no early entry; journal/review; A+ continuation sequence of daily bias, HTF POI, 15m structure break, liquidity sweep and IFVG.

Preserve the historical conflicts: daily loss cap 1% versus 1.5%; usually one trade/day versus a two-loss allowance; 0.5% per trade; optional 0.5% + 0.5% scale-in; BE without a defined trigger; partials only in some long-target cases. The source says the plan changed and points to the separate 2025 strategy video.

Do not import these historical risk/session/management values into definitive 2026. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick remains; Asia remains unresolved; B-2026 backtest remains blocked.

## Addendum - IFVG and Daily Bias source review (2026-12-08)

Zpa2xO_reMI is now ASR_CONTENT_REVIEWED; see FEDE_IFVG_DAILY_BIAS_STRATEGY_PRIMARY_REVIEW_2026-12-08.md.

Record the source's Daily Bias logic: external swing liquidity and previous-day candle-close/displacement context; internal FVG liquidity; NQ/ES SMT; 1H/4H structure; MSS/BOS; Breaker/FVG/OB POIs; discount context; and one-clear-FVG path filtering.

Preserve the entry variants separately: sweep + IFVG; MSS/BOS + discount retracement + IFVG; direct high-confluence entry without separate MSS/BOS. The source shows NY AM/lunch/PM and London, with a backtesting recommendation. Do not treat its promotional title as evidence of profitability.

This source does not resolve definitive-2026 IFVG body-versus-wick semantics. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick remains; Asia remains unresolved; B-2026 backtest remains blocked.

## Addendum - funding/account operations source review (2026-12-08)

hZuUgysaoUw is now ASR_CONTENT_REVIEWED; see FEDE_FUNDING_ACCOUNTS_AND_TRADE_COPYING_PRIMARY_REVIEW_2026-12-08.md.

Classify as funding operations and historical tooling, not a trading methodology: evaluation challenge, activation fee, nominal account capacity, trade copier, payout/reinvestment workflow and trailing drawdown. Apex Copier and NinjaTrader are named as the speaker's historical stack. Do not assume current pricing, limits, compatibility or rules.

The speaker's 0.5% risk and 1:2/1:3 R:R are funding-account preferences. The ten-loss survival claim is oversimplified under trailing drawdown. Do not merge it with the separate 2026 risk contract. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick remains; Asia remains unresolved; B-2026 backtest remains blocked.

## Addendum - June 2025 two-entry-methods and Rebalance review (2026-12-08)

b3J2WrpJVa8 is now ASR_CONTENT_REVIEWED; see FEDE_2025_TWO_ENTRY_METHODS_AND_REBALANCE_PRIMARY_REVIEW_2026-12-08.md. Full 2,053-cue track reviewed; 10 4K frames were previously cross-checked through 26:18; original audio is still not human-verified and the final 9 minutes have caption-only review.

Register two separate models:
- Method 1: continuation IFVG, preferred when a valid continuation setup appears.
- Method 2: Rebalance, shorter/riskier and potentially countertrend, requiring a clear relevant liquidity sweep, IFVG and a nearby unobstructed FVG/imbalance.
- If neither model is present, no trade.

Do not merge the methods into a single hybrid or generalize the 1:1.4-1.8 examples / BE-after-first-low example. F01 remains in_progress. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick remains; Asia remains unresolved; B-2026 backtest remains blocked.

## Addendum - 2022 ICT model comparison and Reject Block (2026-12-08)

Fn3ag4ZCtv8 is now ASR_CONTENT_REVIEWED; see FEDE_2022_ICT_MODEL_MODIFICATION_REJECT_BLOCK_PRIMARY_REVIEW_2026-12-08.md.

The historical baseline is liquidity sweep + MSS + FVG retracement/continuation. Fede adds IFVG close confirmation. This source explicitly distinguishes wick penetration (FVG remains respected) from candle close beyond the relevant FVG (invalidation/IFVG confirmation). It prefers one clear FVG on the path, associated with the liquidity-taking move.

Reject Block is an Order Block / wick-rejection descriptor in this source, not a standalone interchangeable zone. VPR and BPR remain separate unresolved terms. These are historical 2022/2024-era captions and do not resolve the definitive 2026 IFVG body-vs-wick rule.

IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick remains; Asia remains unresolved; B-2026 backtest remains blocked.

## Addendum - ICT Guide Daily Bias and VPR example (2026-12-08)

jtJpwD6B2G4 is now ASR_CONTENT_REVIEWED; see FEDE_ICT_GUIDE_DAILY_BIAS_VPR_PRIMARY_REVIEW_2026-12-08.md.

Record the historical PDH/PDL rule: wick-only sweep without close/displacement beyond may point toward opposite liquidity; close/displacement beyond supports continuation. PWH/PWL and swing highs/lows are also external liquidity; FVGs are internal liquidity. The source's swing high/low definition is a three-candle local pivot, not a universal protected-swing algorithm.

The 30m FVG-close example is called VPR but the acronym is not expanded. VPR remains unresolved and distinct from BPR, Breaker, IFVG and Reject Block. No 2026 gate changed.
IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick remains; Asia remains unresolved; B-2026 backtest remains blocked.

## Addendum - Forex SMC x ICT strategy (2024) source review (2026-12-08)

KNJv6YVXxOI is now ASR_CONTENT_REVIEWED; see FEDE_FOREX_SMC_ICT_STRATEGY_2024_PRIMARY_REVIEW_2026-12-08.md.

Record Daily Bias/external liquidity, Daily/4H unmitigated OB/FVG, 5m structure, inducement and lower-timeframe IFVG. Preserve three execution variants: limit at OB; MSS + retracement; IFVG confirmation (speaker preference). Ping Pong Zone describes price moving between unmitigated supply/demand zones; Unicorn Model is described separately as Breaker + FVG.

VPR is named but not expanded; BPR is not defined here. NYMO/NIMO is ASR-ambiguous. Do not transfer Forex/gold sessions/zone behavior to Nasdaq without validation. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick remains; Asia remains unresolved; B-2026 backtest remains blocked.

## Final playlist source ASR review (2026-12-08)

IENxxlTLcpU dedicated ASR review: FEDE_EARLY_2024_TRADING_PLAN_PRIMARY_REVIEW_2026-12-08.md. Historical early-2024 evaluation risk 1%/+4%/2%/-2%/0.5%; live risk 1%, max one trade/day; TP1 break-even, approximately 25/25/50 partials. Separate from tRmmte23LN4 risk/partial rules. Forex Factory, journal and pre-entry checklist documented. Liquidity 5m preference with isolated 3m mention; VPR unresolved. 27/27 ASR-reviewed, 0 terminology-only, 0 partial, 0 pending. Audio/visual adjudication remains incomplete. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick remains; Asia remains unresolved; B-2026 backtest remains blocked.

## VPR/BPR reconciliation (2026-12-08)

27/27 caption tracks scanned: 30 matching cues, five tracks, nine VPR and one BPR rolling-caption groups; no searched expansion text. All five source reviews reconciled. B/V spelling variation can be systematic in Spanish ASR, so recurring VPR spelling is not proof of an independent concept, and adjacent BPR/VPR captions establish neither semantic distinction nor equivalence. Preserve literal labels; no detector or 2026 authorization. PARTIAL: caption inventory VERIFIED; semantic definition and geometry BLOCKED.
