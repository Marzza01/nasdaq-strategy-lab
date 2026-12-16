> **Actualización 2026-12-16 — estado vigente:** consultar la [matriz maestra v235](Fede_Methodology_Status_Matrix_v235_2026-12-16.md). El contenido que sigue es una fotografía histórica de diciembre 7; en particular, la incertidumbre AM/PM de Asia descrita allí fue superada por la adjudicación horaria documentada en v234. El estado de integración y los bloqueos actuales se rigen por la matriz vigente. No se modifica retrospectivamente el texto histórico ni se habilita ejecución.

> Estado vigente 2026-12-07: corpus de captions 50/50 archivado; Day15 y Day19 revisados; Day17 con auditor?a ASR preliminar; Day38 con revisi?n de fuente completa (hist?rico 2025) y adjudicaci?n visual pendiente. Las reglas hist?ricas siguen separadas de la estrategia definitiva 2026.

# Fede — auditoría maestra consolidada

**Alcance:** exclusivamente el modelo de Fede. Fabio y cualquier modelo híbrido permanecen pausados.

**Fuente de autoridad para la integración inicial:** audio/transcripción española de la estrategia definitiva 2026, duración aproximada 22:25.94, con los timestamps consignados en `Fede_2026_Risk_Execution_Contract_v1.md` y `Fede_Risk_Management_2026_Audit.md`.

**Regla de evidencia:** una regla solo puede considerarse `VERIFIED` cuando coinciden fuente primaria, especificación, implementación en el repositorio correcto y pruebas pertinentes. Las pruebas locales no equivalen a integración ni a validación de mercado.

## 1. Estado ejecutivo

- **Fase 1 — estrategia definitiva 2026:** implementada como referencia local con guardrails de sesión, horario, HTF, objetivo, abstención, riesgo, frecuencia y revisión manual de break-even. La puerta de entrada exige una adjudicación M1/M2/M3 confirmada, versión `DEFINITIVE_2026` y coincidencia de instrumento, sesión y timestamp. El registro local también rechaza un TP/SL fechado antes de la entrada y ofrece un ledger SQLite opcional que persiste el presupuesto y el resultado tras reinicios. `LOCAL_INTEGRATION_TESTED`; aún no integrada en el repositorio original.
- **Fase 2 — M1/M2/M3:** especificación primaria, validador de adjudicación humana y ruta de prioridad M1→M2→M3 integrados localmente. La ruta exige hechos revisados manualmente y comprueba que no se salte una oportunidad M1 temprana para etiquetar después M2/M3. La estrategia 2026 está identificada explícitamente como `DEFINITIVE_2026`; los registros `BOOTCAMP_2025` no pueden pasar el guard. No clasifica gráficos ni adjudica eventos por sí solo.
- **Fase 3 — metodologías históricas:** `PARTIAL`; Day 22 se reconcilió con su especificación primaria v2 y se corrigieron atribuciones antiguas de SMT/noticias. Day 37 tiene problema de idioma/ASR; Day 28 y Day 15/17/19 siguen sin transcripción primaria utilizable.
- **Fase 4 — datos y auditoría final:** bloqueada por falta del repositorio original, datasets Parquet originales y paquete completo de adjudicación manual de seis eventos.

## 2. Reglas confirmadas de la estrategia definitiva 2026

| Regla | Evidencia primaria | Implementación local |
|---|---|---|
| Asia — el audio dice 08:00–09:30 ET, pero omite AM/PM | 07:24–08:36 | `UNRESOLVED`; Strategy Guard bloquea toda solicitud Asia (`ASIA_WINDOW_UNRESOLVED`) hasta confirmación primaria |
| NY AM 09:30–11:00 ET | 07:24–08:36 | Ventana validada con `America/New_York` |
| Preparación 15 minutos antes | 08:19–08:36 | Estado `PREPARATION`; no autoriza operación |
| Cerrar gráficos al terminar la ventana | 08:19–08:36 | Estado `CLOSED`; el módulo no controla la interfaz gráfica |
| Contexto 1H, 4H y 15m antes de ejecutar en 1m | 13:28–13:53 | Confirmación manual obligatoria de los tres marcos |
| Objetivo claro | 10:02–10:30; 15:00–15:30 | Gate manual obligatorio |
| Abstenerse ante malas condiciones generales | 12:21–12:39 | Gate manual obligatorio |
| Riesgo 0.5%–0.7% por trade | 20:05–20:30 | Validación numérica del rango; no elige el valor |
| Un trade por día; si opera ambas sesiones, uno por sesión | 20:05–20:30 | Presupuesto independiente por fecha ET y sesión |
| TP o SL termina la búsqueda de otra variable en esa sesión | 18:24–18:40 | Registro TP/SL cierra la sesión; el guard también bloquea un segundo trade desde que uno se registra |
| BE: revisar primer máximo/mínimo intermedio que no sea el objetivo final | 17:51–18:24 | Solo emite revisión manual; nunca mueve el stop |

### Convención técnica de horario

**Excepción crítica — Asia:** la fuente primaria solo conserva “08:00–09:30, hora de Nueva York” y no pronuncia AM/PM. Por ello, los valores del reloj están documentados, pero no existe todavía una ventana Asia autorizada. `20:00–21:30 ET` es plausible, no confirmado. La implementación local devuelve `UNRESOLVED` y bloquea Asia; no debe interpretarse el valor literal como 08:00 AM habilitado.

La fuente establece los horarios, pero no define explícitamente la inclusividad matemática de sus extremos. La implementación utiliza intervalos `[inicio, fin)`: incluye el inicio y excluye el final. Esta es una convención técnica explícita y revisable, no una regla textual atribuida a Fede. Todas las marcas temporales deben tener zona horaria; se convierten a `America/New_York` para respetar DST.

## 3. Lo que deliberadamente NO se automatiza

- Tamaño de posición/contratos: faltan base monetaria, point/tick value, distancia del stop, costes, slippage y redondeo; Day 19 primario pendiente.
- Selección automática entre 0.5%, 0.6% y 0.7%.
- Ubicación universal del SL o buffer: el ejemplo de stop sobre el máximo no es una fórmula universal.
- Precio exacto de destino del break-even.
- Parciales, adds, escalado y RR fijo.
- Decisión automática de que las condiciones generales del día son malas.
- Clasificación automática M1/M2/M3 o generación de señales.
- Envío de órdenes, ejecución real o control de plataforma.
- Lista detallada de los “tres pilares” y “cinco puntos”: la fuente 2026 los menciona, pero la documentación disponible no certifica una enumeración completa. No importar automáticamente la lista histórica de Day 37.

## 4. Modelos M1/M2/M3 — especificación respaldada por la fuente primaria 2026

Se reexportó y revisó la transcripción española de la composición `definitive_2026_strategy.f140.m4a` desde Descript. Los tramos relevantes son:

- **M1 — manipulación en apertura (09:32–10:43):** apertura → manipulación/toma de liquidez → reacción a POI/FVG → IFVG como referencia de entrada → objetivo claro. La referencia aproximada 09:30–10:00 se presenta como ejemplo/probabilidad, no como límite rígido.
- **M2 — continuación (10:43–11:32; ejemplo 17:00–17:51):** si no aparece una buena oportunidad temprana de M1, el mercado puede expandir; se espera retroceso a POI y luego IFVG para continuar. Fede aclara que el mercado pudo haber manipulado alrededor de 08:00/08:15 o no haber manipulado; no se exige ausencia absoluta de cualquier sweep, sino ausencia de una buena entrada temprana M1.
- **M3 — retroceso (11:32–12:55; ejemplo 14:32–16:02):** tras expansión sin una buena entrada de continuación, se espera un retroceso hacia un área de interés. El ejemplo incluye toma de liquidez, reacción a FVG/POI, IFVG y objetivo pendiente. Que el precio haya seguido desplazándose no equivale por sí solo a que hubiera una buena entrada de continuación.
- **Reglas comunes:** Fede resume las tres variables como toma de liquidez, IFVG y objetivo claro (10:02–10:30; 12:07–12:21). Para ejecutar en 1m se debe comprender el contexto/tendencia de 1H, 4H y 15m (13:28–13:53).
- **FVG/IFVG:** FVG se explica como vacío entre la primera y tercera vela (14:32–14:48). IFVG se describe como un FVG en el camino que el mercado invalida en vez de respetar y que se utiliza como entrada. La transcripción ASR escribe “IFBG”; la normalización contextual no fija una regla de cierre por cuerpo o mecha.
- **Dirección:** en un ejemplo se indica que M1/M2 idealmente van a favor de la tendencia (19:11–19:30). Se registra la alineación, pero no se convierte en un veto universal. M3 tampoco se fuerza a una dirección universal.
- **Alternativas, no acumulación:** una vez tomada una variable, no se busca otra; TP o SL termina la sesión (18:24–18:40).

No se inventan umbrales de expansión/retroceso, regla cuerpo/mecha de IFVG, dirección universal de M3, edad máxima de FVG, timeout de sweep/reclaim, SL universal ni RR fijo.

### Herramienta de adjudicación

`fede_2026_model_adjudication.py` valida fichas humanas con fuente/timecodes, evidencia gráfica timestamped, contexto 1H/4H/15m, secuencia toma de liquidez → reacción POI → IFVG → entrada, objetivo claro y requisitos específicos del modelo. `fede_2026_model_adjudication_template.json` sirve como plantilla. El validador no detecta patrones, no elige M1/M2/M3, no genera señales y no crea operaciones. La decisión sigue siendo humana y cada evento debe revisarse visualmente. La ruta de prioridad usa únicamente banderas explícitas introducidas por el revisor: M1 tiene prioridad cuando se confirma manipulación de apertura y oportunidad temprana; M2 requiere que no hubiera oportunidad M1 temprana y que se confirme expansión, retroceso a POI y continuación; M3 requiere que no hubiera oportunidad M1 temprana ni buena entrada de continuación, además de expansión y retroceso a un área de interés. La ruta es una comprobación de consistencia, no un detector de velas ni una señal. Los registros deben declarar `strategy_version: DEFINITIVE_2026`; Day 22/37 y demás material 2025 permanecen fuera del gate 2026. La ficha ahora exige el identificador canónico del audio primario 2026 (`descript:7ed08016-2e15-4725-b320-2f77bd61776f/a06d31bf-1ca0-4a8e-a6c7-0d893480d6f0`) y rechaza timecodes que excedan su duración real de 22:25.944671. Esto mejora la trazabilidad de la fuente; no añade reglas de trading.

## 5. Estado de herramientas

| Componente | Estado actual | Límite |
|---|---|---|
| `fede_2026_risk_guard.py` | `LOCAL_TESTED` | 35 pruebas; ledger en memoria por defecto y persistencia SQLite opcional; valida fecha pura y tolera carrera transitoria de activación WAL |
| `fede_2026_strategy_guard.py` | `LOCAL_TESTED` | 29 pruebas; integra horario, risk guard, versión 2026, adjudicación M1/M2/M3 y orden temporal; SQLite opcional persiste trade, entrada y resultado |
| `fede_b2026_10s_1m_source_reconciliation.py` | `LOCAL_TESTED` | 35 pruebas sintéticas incluidas; valida OHLCV, `trade_count`, relaciones OHLC, alineación temporal hasta nanosegundos y rechazo de timestamps sin zona horaria explícita; sin datasets originales ni reconciliación de mercado real |
| `fede_2026_model_adjudication.py` | `LOCAL_TESTED` | 52 pruebas; valida fichas humanas, exige ID y URL de la composición primaria canónica, timecodes dentro de 22:25.94 y entradas de tipo seguro; verifica prioridad M1→M2→M3; no clasifica automáticamente |
| Suite completa del repositorio | `BLOCKED` | Repositorio original no accesible; diez fallos conocidos pendientes de diagnóstico |

### Regresión del paquete local

Las cuatro suites incluidas pasan **151/151 unittest** y **151/151 pytest**. `py_compile` y la validación del JSON de plantilla pasan. Desglose actual: Risk Guard 35, Strategy Guard 29, reconciliación 10s/1m 35 y adjudicación M1/M2/M3 52. La ficha rechaza una fuente distinta del audio primario canónico, una URL que no corresponda exactamente a la composición canónica y cualquier timecode fuera de la duración del audio. También rechaza tipos no textuales/unhashables en los campos enum sin lanzar excepciones. Las pruebas SQLite verifican que el límite de una operación por sesión se comparte entre instancias y sobrevive a reinicios, y que el resultado TP/SL y el timestamp de entrada persisten; el ledger persistente es opcional y local. Se añadió una prueba concurrente que sincroniza la apertura inicial de dos conexiones al mismo archivo; el arranque WAL se reintenta ante bloqueos transitorios `SQLITE_BUSY`/`SQLITE_LOCKED`, y la prueba pasó 10/10 repeticiones adicionales. Otra prueba concurrente confirma que dos conexiones que intentan registrar TP y SL para el mismo trade solo permiten un cierre ganador; la segunda recibe `SESSION_ALREADY_CLOSED`. También se corrigió `SessionKey` para rechazar `datetime` como fecha de trading, porque `datetime` hereda de `date`. Se afinó la ruta M2/M3: una continuación de precio sin una buena entrada no se trata automáticamente como conflicto; si después hay retroceso a un área de interés, puede ser candidato M3, conforme a la distinción verbal de la fuente 2026. La cifra anterior de 85/85 no se podía reproducir con el RAR original; el validador y sus pruebas actuales sí están incluidos en esta versión consolidada. Son pruebas sintéticas, no validación de mercado.

## 6. Fuentes históricas 2025 — separadas

- Day 22: audio primario y transcripción española disponibles; especificación documental. Estado `HISTORICAL_ONLY`. PDCC conserva ambigüedad parcial; SMT se anuncia como tema posterior y no queda desarrollado en Day 22.
- Day 37: audio primario disponible, pero exportación en inglés con errores ASR. Estado `ASR_REVIEW_REQUIRED`; no usar el texto defectuoso como regla literal.
- Day15: captions autom?ticos oficiales en espa?ol y revisi?n fuente v2; tabla Forex/futuros pendiente de cotejo audiovisual. Day17: captions autom?ticos oficiales (1,898 cues) y auditor?a ASR preliminar; confirmaci?n visual de SL/TP pendiente. Day19: transcript nativo completo (63 segmentos) y revisi?n fuente v1; requisitos de sizing todav?a incompletos. Todo permanece HISTORICAL_2025_ONLY; no inferir reglas por t?tulo ni trasladarlas al modelo 2026.
- Day 28: video oficial identificado; transcripción primaria no recuperada. Una nota de terceros de cinco páginas menciona un FVG único en el camino, cierre corporal en la temporalidad elegida y referencias de SL/TP; queda `SECONDARY_REFERENCE_ONLY`, no confirma la clase ni se implementa. La regla de invalidación por cierre corporal sigue pendiente de re-verificación.
**IDs secundarios recuperados para ampliar la cola de revisión:**

| Lección | ID localizado en miniatura | Ficha de catálogo | Estado |
|---|---|---|---|
| Day 38 — Mi estrategia de por vida | `VYPi2B-B7aw` | https://coursehive.io/lessons/mi-estrategia-de-por-vida-esses-bootcamp-dia-38-594565 | `METADATA_ONLY` |
| Day 41 — Backtesting de mi estrategia (futuros) | `3k8A7c29MmE` | https://coursehive.io/lessons/backtesting-de-mi-estrategia-futuros-esses-bootcamp-dia-41-594571 | `METADATA_ONLY` |
| Day 47 — Top-down análisis | `IBQs-wdBQ6g` | https://coursehive.io/lessons/top-down-analisis-esses-bootcamp-dia-47-594581 | `METADATA_ONLY` |

Los IDs se recuperaron de las miniaturas de YouTube incrustadas en las fichas de CourseHive. Se inspeccionaron las tres páginas: el bloque `Full Transcript` contiene solo texto promocional/resumen, no la transcripción hablada; las FAQs indican que los subtítulos dependen de que el video de YouTube los incluya. No se han revisado las fuentes habladas; las fichas y miniaturas son metadatos secundarios, no evidencia metodológica.
- El catálogo de 50 lecciones y las fichas CourseHive son índices secundarios para localizar fuentes, no evidencia de reglas habladas.

### Reconciliación Day 22 (2025) frente a la estrategia definitiva (2026)

| Elemento histórico Day 22 | Qué confirma la fuente 2026 | Tratamiento actual |
|---|---|---|
| Weekly / Daily Bias | No establece Weekly ni Daily Bias como filtro obligatorio. | `HISTORICAL_ONLY`; no se añade al gate 2026. |
| 4H / 1H / 15m | La fuente 2026 sí exige comprender tendencia/contexto de 1H, 4H y 15m al ejecutar en 1m (13:28–13:53). | Concepto HTF compartido; no importar automáticamente toda la secuencia histórica Weekly→Daily→4H/1H→15m→5m/3m/1m. |
| Liquidity take, POI/FVG, IFVG, target | La fuente 2026 los utiliza como componentes comunes de M1/M2/M3 (09:32–12:21; 14:32–14:48). | `2026_SOURCE_CONFIRMED` solo con las definiciones y secuencias de la fuente 2026; los detalles históricos no amplían la regla por similitud de nombre. |
| PDH / PDL / PDCC | No se mencionan como requisitos de la estrategia 2026. PDCC mantiene semántica parcial en Day 22. | `HISTORICAL_ONLY`; no programar PDCC ni usar PDH/PDL como filtro 2026 sin nueva fuente. |
| OB, EQH/EQL, BSL/SSL, Fibonacci/Equilibrium, trendline liquidity | No aparecen como requisitos operativos explícitos de la estrategia 2026 revisada. | Inventario histórico; no añadir al clasificador M1/M2/M3. |
| 30m / 5m / 3m | Day 22 los usa en ejemplos o ejecución histórica; la fuente 2026 no los fija como marcos obligatorios. | `HISTORICAL_ONLY / EXAMPLE_ONLY`. |
| SMT Nasdaq/S&P 500 | Day 22 solo lo anuncia como tema posterior; no enseña una regla operativa. La estrategia 2026 revisada tampoco lo especifica. | `MENTIONED_ONLY`; no tratar como herramienta explicada ni filtro 2026. |
| Filtro de noticias | La revisión directa de Day 22 no confirma un filtro de noticias; la atribución anterior de 10:13–10:58 se corrigió. | `NOT_TAUGHT_IN_DAY22`; no crear regla desde esta clase. |
| Criterio cuerpo/mecha para IFVG | La fuente 2026 no cuantifica esta regla; Day 28 primario sigue sin recuperarse. | `BLOCKED`; no imponer el cierre corporal histórico no re-verificado. |
| Abstención por falta de claridad / RR | Day 22 describe abstención histórica, incluida una ocasión de RR poco atractivo sin umbral universal. La fuente 2026 solo dice abstenerse ante malas condiciones generales. | Mantener ambos registros separados; no inventar un RR mínimo ni un detector cuantitativo. |

La especificación `Fede_Day22_Daily_Bias_Source_Spec_v2.md` es la referencia actual para Day 22. Sus correcciones de SMT y noticias sustituyen las atribuciones antiguas que aparecen en versiones previas del inventario/matriz; las versiones anteriores se conservan solo como historial.
La reexportación primaria también confirma que una toma de liquidez en 1H anterior a las 09:30 puede conservarse como contexto para una ejecución posterior; Fede no exige repetir después del open la misma toma del máximo (20:18–20:57). No es una entrada autónoma: la ejecución aún requiere su confirmación/reacción de temporalidad inferior. En otro ejemplo, Fede menciona que “nuestra sesión” arrancaría a las 09:00 (17:55–18:05), pero no fija zona horaria ni un horario universal. Ambos pasajes son `HISTORICAL_2025_ONLY`; el ejemplo de 09:00 no altera la ventana explícita NY AM 09:30–11:00 ET de la estrategia 2026.

### Auditoría de software y herramientas nombradas — cola de fuentes primarias (6-dic-2026)

El inventario de software se separa en **herramientas que Fede usa**, **herramientas solo candidatas** y **plataformas de comunicación**. No se atribuye una herramienta a Fede por aparecer en el chat de un video, una miniatura o un documento secundario.

| Elemento | Evidencia disponible | Clasificación actual |
|---|---|---|
| TradingView | El ASR inglés de Day 37 lo reconoce en 06:16–06:20 y 26:32–26:36. El resumen IA secundario de Day 4 lo sitúa en 00:21 como plataforma de análisis/gráficos. En la miniatura, cualquier aparición en chat de espectadores sigue excluida. | `ASR_CANDIDATE_ONLY; SECONDARY_AI_SUMMARY_CANDIDATE`; requiere cotejo auditivo primario. |
| FX Replay | El ASR de Day 37 marca 04:47–04:51 como posible nombre de herramienta de replay/backtesting; el resumen IA secundario de Day 4 lo sitúa en 12:59 como herramienta de backtesting. | `ASR_CANDIDATE_ONLY; SECONDARY_AI_SUMMARY_CANDIDATE`; no confirmado. |
| Forex Factory | El resumen IA secundario de Day 4 lo sitúa en 10:10 como calendario/noticias económicas. La fuente primaria no se ha recuperado y la estrategia definitiva 2026 no establece filtro de noticias. | `SECONDARY_AI_SUMMARY_CANDIDATE; NOT_A_2026_RULE`; no automatizar. |
| Notion / MetaTrader | Los nombres visibles en el chat superpuesto de la miniatura de Day 4 siguen excluidos. Separadamente, el resumen IA secundario del video sitúa Notion en 16:32 como journal y MetaTrader en 18:57 como alternativa Forex. No se ha cotejado con audio primario. | `SECONDARY_AI_SUMMARY_CANDIDATE`; no atribuir como stack vigente. |
| NinjaTrader | El resumen IA secundario de Day 4 lo menciona en 34:14 dentro de una sección de integración de plataformas; eso no demuestra que Fede lo utilice personalmente. | `SECONDARY_MENTION_ONLY`; uso personal no confirmado. |
| ICT Killzone & Pivots | Un perfil editorial secundario de octubre 2026 lo identifica como indicador mencionado en un título de 2025 que lo llama el único indicador usado por Fede. No se ha recuperado aquí el video primario correspondiente. | `HISTORICAL_SECONDARY_LEAD`; no promover a 2026. |
| Tradesyncer | Un perfil editorial secundario informa que las descripciones públicas de videos de sep–oct 2026 incluyen un enlace rotulado “Replicador”; un rastreador externo también registra enlaces de marca. No se ha archivado/cotejado aquí la descripción original del video. | `2026_PUBLIC_LINK_LEAD`; confirmar con descripción primaria antes de tratar como componente operativo. |
| Discord, Kick y YouTube | Se mencionan como comunidad, streaming o distribución de clases. | `COMMUNICATION_CHANNEL`; no son plataforma de ejecución ni herramienta de análisis confirmada. |
| Plataforma de gráficos, broker, ejecución, journal y replicador | No se puede cerrar el stack de Fede con las transcripciones primarias 2026 y Day 22 revisadas. | `PRIMARY_SOURCE_GAP`. |

**Búsqueda de fuentes para cerrar el gap:** se recuperaron IDs de video desde las miniaturas de YouTube incrustadas en las fichas CourseHive. Son identificadores `METADATA_ONLY`, no transcripciones ni evidencia de uso de software:

| Lección | Duración de catálogo | ID recuperado de miniatura | Estado |
|---|---:|---|---|
| Day 4 — Plataformas & Broker | 58:07 | `i4P9gfjQs6A` | `OFFICIAL_VIDEO_METADATA_VERIFIED; PRIMARY_TRANSCRIPT_PENDING; PRIORIDAD ALTA` |
| Day 33 — Journal | 14:16 | `4lS0aS8TIG0` | `OFFICIAL_VIDEO_METADATA_VERIFIED; PRIMARY_TRANSCRIPT_PENDING` |
| Day 36 — Cómo hacer backtesting | 17:24 | `yDxNtEFI-jY` | `OFFICIAL_VIDEO_METADATA_VERIFIED; PRIMARY_TRANSCRIPT_PENDING` |
| Day 40 — Mi empresa de fondeo y cómo replicar cuentas | 07:33 | `HUK6sYyIiPY` | `METADATA_ONLY` |
| Day 41 — Backtesting de mi estrategia (futuros) | 41:28 | `3k8A7c29MmE` | `METADATA_ONLY` |
| Day 44 — Backtesting de mi estrategia (forex) | 31:45 | `2AX0Qx054CQ` | `METADATA_ONLY` |

Las páginas de CourseHive consultadas repiten enlaces promocionales en el bloque rotulado `Full Transcript`; no contienen el discurso de las lecciones. La miniatura de Day 4 incluye nombres de software dentro del chat de espectadores, que se excluyen expresamente como atribución. La prioridad de recuperación es obtener el audio/subtítulo primario de Day 4 y Day 40, además de Day 33/36/41/44; no implementar ni recomendar ninguna plataforma hasta revisar lo que Fede realmente dice.



### Actualización de investigación — software y fuentes Day 4 / stack público 2026 (6-dic-2026)

**Identidad de las lecciones:** las búsquedas web confirman las páginas oficiales de YouTube para Day 4 (`i4P9gfjQs6A`, 20-feb-2025), Day 33 (`4lS0aS8TIG0`, 21-mar-2025) y Day 36 (`yDxNtEFI-jY`, 24-mar-2025). Esto verifica título/autoría/fecha, no transcripciones ni herramientas enseñadas. Day 40 (`HUK6sYyIiPY`), Day 41 (`3k8A7c29MmE`) y Day 44 (`2AX0Qx054CQ`) continúan como IDs localizados en miniaturas CourseHive; no se obtuvo confirmación independiente de sus páginas oficiales en esta revisión.

**Day 4 — resumen secundario con timestamps:** la página Video Highlight ofrece un resumen generado por IA de `Plataformas & Broker | Esses Bootcamp Dia 4`. El propio sitio advierte que sus resúmenes pueden contener inexactitudes. El resumen atribuye menciones a TradingView (00:21), Forex Factory (10:10), FX Replay (12:59), Notion (16:32), MetaTrader (18:57) y NinjaTrader (34:14). Se conservan únicamente como `SECONDARY_AI_SUMMARY_CANDIDATE`/`SECONDARY_MENTION_ONLY`; no son citas literales ni reemplazan el audio/transcript primario. El mismo resumen menciona paper trading, alertas, reproducción histórica, paneles divididos y selección de marcos, pero no se codifica ninguna función sin revisión primaria.

**Distinción importante sobre Day 4:** los nombres que aparecen dentro de la miniatura/chat de espectadores siguen clasificados `VIEWER_CHAT_ONLY`. La nueva lista procede de un resumen de contenido del video, no del chat de la miniatura; aun así, al ser un resumen IA de terceros, tampoco alcanza `SOURCE_REVIEWED`. No hay contradicción ni ascenso automático de estado.

**Pistas públicas del entorno 2026:** un perfil editorial de MarketFramework (el propio perfil declara que es editorial, no está avalado por Fede y está operado por MyFundedFutures) informa que el indicador ICT Killzone & Pivots aparece como el único indicador citado en un título de 2025; también informa que las descripciones de videos de sep–oct 2026 llevan Tradesyncer bajo la etiqueta “Replicador”, además de enlaces/códigos de Apex Trader Funding, Lucid Trading, Tradeify y Alpha Futures. Sponsoor registra enlaces de Tradesyncer y Tradeify en descripciones del canal, pero su clasificación de enlaces/afiliación no prueba por sí sola el uso operativo ni una recomendación metodológica. Todo queda como `SECONDARY_PUBLIC_EVIDENCE`; las prop firms se catalogan aparte de software, indicadores y brokers.

**No cambia la estrategia 2026:** el audio primario definitivo 2026 revisado no menciona estas herramientas ni hace del calendario de noticias, de TradingView, FX Replay, Notion, MetaTrader, NinjaTrader, ICT Killzone & Pivots o Tradesyncer requisitos del setup. No se añaden filtros, indicadores, condiciones ni dependencias de software al guard 2026.

**Siguiente paso de evidencia:** recuperar y revisar el audio/subtítulos primarios de Day 4 y Day 40; luego Day 33 y Day 36, y las lecciones de backtesting Day 41/44. En paralelo, obtener las descripciones originales de los videos 2026 que contienen el enlace Tradesyncer y las empresas de fondeo. La URL pública de YouTube no se ha podido importar directamente a Descript porque el endpoint entrega una página HTML, no un archivo multimedia directo; no se modificó ningún proyecto original.

## 7. Datos, eventos e integración real

- Seis eventos B-2026: 0/6 adjudicados.
- Campos manuales del evento 25-sep: 0/35 adjudicados.
- Señales y trades de backtest: 0.
- P&L validado: ninguno; trading real deshabilitado.
- Parquet originales HFD y MultiAlphas: no incluidos en el RAR ni recuperados en las búsquedas documentadas.
- Repositorio original de Fede/Nasdaq: no aparece entre los repositorios propios accesibles de GitHub. El homónimo `entukio/Nasdaq_trading_strategy_lab` pertenece a otra cuenta y no tiene permiso de escritura.
- No modificar Bloom ni otro repositorio para alojar la estrategia de Fede.

## 8. Criterios de cierre de auditoría

- [ ] Cada metodología/herramienta tiene fuente primaria y timestamps.
- [ ] Reglas 2025 y 2026 separadas y reconciliadas.
- [ ] M1/M2/M3 completamente especificados y probados sin reglas inventadas.
- [ ] Todos los indicadores, herramientas y componentes propietarios inventariados.
- [ ] Implementación revisada en el repositorio correcto.
- [ ] Pruebas focalizadas y suite completa ejecutadas en el repositorio.
- [ ] Parquet originales reconciliados con hashes, cobertura y diferencias documentadas.
- [ ] Seis eventos adjudicados manualmente con sus 35 campos y evidencia.
- [ ] Backtest independiente realizado solo después de adjudicación.
- [ ] Sin afirmaciones de rentabilidad no respaldadas por resultados reproducibles.

**No cerrar Fede ni empezar Fabio hasta cumplir los criterios aplicables.**


## 11. Actualización de continuidad — Day 37 y fuentes secundarias de riesgo

### Day 37: reexportación completa y cobertura de revisión

- Se volvió a exportar en solo lectura la composición original de Descript `822865ef-8570-4927-9cd6-4fb58ce9d4f0`; el proyecto original no se editó. La salida SRT contiene 584 cues, dura aproximadamente 28:28 y sigue en inglés.
- Un barrido reproducible de vocabulario técnico marcó 31 cues candidatos a revisión; siete intervalos nuevos se añadieron al documento de anclas. Son localizadores de posibles fallos ASR, no 31 errores confirmados.
- El ASR permite construir un mapa provisional de cinco puntos, tres pilares y cuatro razones del movimiento. Los cinco puntos parecen incluir Daily Bias, continuación/retroceso, claridad HTF, POI/estructura y Order Flow; los tres pilares parecen ser HTF 1D/4H/1H, medios 15m/30m y bajos 5m/3m/1m. La frase sobre POI/estructura y varios nombres técnicos siguen dañados. Todo permanece `HISTORICAL_ONLY; ASR_REVIEW_REQUIRED`.
- También aparecen ejemplos de no operar ante falta de entrada a favor de la tendencia, FOMO, falta de claridad HTF, sobrecompra/sobreventa y lateralización/acumulación. Son observaciones del material histórico, no reglas cuantificadas ni reglas de la estrategia 2026.
- El término repetido que el ASR representa como “split fence” continúa sin identificar. No se crea una equivalencia ni se implementa.

### Day 15/17/19: pista secundaria, no fuente primaria

- La ficha de CourseHive confirma solo metadatos del catálogo: Day 15 Gestión de Riesgo (17:19), Day 17 Stop Loss/Take Profit (29:18) y Day 19 Cálculo de riesgo/tipos de entrada (13:35). No contiene transcripciones habladas.
- Se encontró en Scribd un documento de terceros titulado `Curso Completo de Trading Fede Esses` (133 páginas), subido por `marcialelian18`; la propia página indica que título y descripción fueron mejorados con IA. Incluye apartados de gestión de riesgo, riesgo-beneficio, contratos/lotes, tipos de órdenes y SL/TP. No presenta procedencia primaria verificable, IDs de video ni timecodes que permitan asignar cada apartado a Day 15, 17 o 19. Se clasifica `SECONDARY_UNVERIFIED`; sirve solo como lista de temas por comprobar.
- Ese documento atribuye al modelo histórico reglas como no tener dos pérdidas en un día, máximo un trade al día, solo trades A+ y no arriesgar más del 1.5% diario. También atribuye ejecución con órdenes de mercado en futuros, cálculo de contratos mediante TradingView, SL detrás del último swing o de la vela IFVG, TP en zonas de liquidez y BE después de 1:1. Ninguna de estas afirmaciones se promueve a `VERIFIED` por proceder de un documento de terceros sin vínculo demostrable con la fuente audiovisual original.
- Existe una discrepancia importante entre ese material secundario (hasta 1.5% diario) y la fuente primaria definitiva 2026 (0.5%–0.7% por operación, además de su regla de frecuencia por sesión). No se combinan ni se promedia; se mantienen como versiones/fuentes separadas. La regla 2026 conserva prioridad para el modelo definitivo.
- El apartado de tipos de órdenes del documento secundario describe órdenes de mercado y límite de forma genérica y afirma que Fede usa órdenes de mercado en futuros. Queda como pregunta de verificación para Day 19, no como regla implementada.

### Estado tras esta continuación

- Estrategia definitiva 2026 y M1/M2/M3: `LOCAL_INTEGRATION_TESTED`; en aquel checkpoint la regresión era 130/130. La revisión más reciente del comparador amplía la suite a 143/143 (véase sección 15). No equivale a integración en el repositorio original.
- Day 37: audio primario disponible; transcripción en inglés con ASR defectuoso; revisión auditiva española pendiente.
- Day 15/17/19: metadatos confirmados y pista secundaria localizada; transcripciones primarias pendientes.
- Eventos B-2026: 0/6 adjudicados; 0/35 campos manuales del 25-sep; no se generan señales ni backtests.
- Repositorio original, Parquet HFD/MultiAlphas y paquete original de adjudicación siguen sin estar disponibles. No se usó Desktop Commander Remote ni se publicó una Issue en un repositorio ajeno.

**Referencias externas de descubrimiento (no fuentes de reglas):**
- CourseHive, catálogo y duraciones: https://coursehive.io/courses/esses-bootcamp-curso-de-trading-desde-cero-15938
- Scribd, documento secundario de terceros: https://es.scribd.com/document/843552995/Curso-Fede-Esses-Completo
- Video oficial Day 37: https://www.youtube.com/watch?v=nc1xNRpbQqk


## 12. Endurecimiento adicional de integridad — 6 de diciembre de 2026

Una revisión estática del validador manual M1/M2/M3 encontró dos debilidades de integridad que no estaban cubiertas por la suite anterior:

1. La ficha exigía el ID canónico de la fuente 2026, pero aceptaba cualquier texto no vacío como `source_ref`; por tanto, el ID podía apuntar al audio correcto mientras el enlace visible apuntaba a otro recurso.
2. Los campos `model`, `session`, `decision` y `trend_alignment.status` se comprobaban directamente contra conjuntos. Un JSON malformado con listas u objetos en esos campos podía provocar `TypeError` en vez de devolver errores de validación controlados.

Se confirmó el recurso canónico en Descript: proyecto `7ed08016-2e15-4725-b320-2f77bd61776f`, composición `a06d31bf-1ca0-4a8e-a6c7-0d893480d6f0`, duración 22:25.944671. Cambios locales:

- Añadida la constante `CANONICAL_SOURCE_REF` y validación de igualdad exacta entre `source_ref` y la composición primaria canónica.
- Añadidas comprobaciones explícitas de tipo `str` antes de validar los campos enum, evitando excepciones con valores JSON no hashables.
- Añadidas cinco pruebas: referencia no canónica y cuatro entradas malformadas (modelo, sesión, decisión y alineación).

Resultado en ese checkpoint: **130/130 unittest** y **130/130 pytest con warnings como errores**, `py_compile` aprobado y plantilla JSON válida. La regresión vigente fue ampliada posteriormente a 143/143 en la sección 15 y a 144/144 en la sección 16.

**Límite:** el cambio solo existe en el paquete local de trabajo. El repositorio original continúa inaccesible; no hay commit ni integración remota. No cambia ningún estado metodológico, no adjudica eventos B-2026 y no habilita trading real.


## 13. Endurecimiento del control manual de break-even — 6 de diciembre de 2026

La revisión de `requires_manual_break_even_review()` detectó una coerción implícita de tipos: `bool("false")` es `True`, por lo que un valor textual malformado podía activar una indicación de revisión manual. Aunque esta función nunca mueve el Stop Loss, la activación debe depender de dos observaciones manuales explícitas. El helper ahora exige `bool` estricto para `reached_first_intermediate_swing` e `is_final_target` y rechaza otros tipos con `TypeError`. Se añadieron dos pruebas de regresión (cadena y entero).

Regresión en ese checkpoint: Risk Guard 35/35, Strategy Guard 29/29, comparador 10s/1m 14/14 y adjudicación M1/M2/M3 52/52; **130/130 unittest y 130/130 pytest** con warnings como errores. La suite del comparador y la regresión total se ampliaron después a 27/27 y 143/143, respectivamente, y una revisión posterior añadió un caso submicrosegundo para llegar a 28/28 y 144/144 (secciones 15–16). `py_compile` y la plantilla JSON siguen aprobados. Este cambio es un endurecimiento de tipos, no una regla nueva de trading. No cambia la especificación 2026, no mueve stops, no crea señales ni habilita ejecución. La integración remota sigue bloqueada por falta de acceso al repositorio correcto.


## 14. Day 28 — triangulación secundaria del IFVG (sin promoción de reglas)

Se localizó una nota de terceros de cinco páginas en Scribd, subida por `Mayer Gamer yt` y marcada por Scribd como título mejorado con IA. El documento atribuye a Fede un único FVG en el camino a la liquidez, invalidación por cierre del cuerpo a través del FVG, exigencia de cierre en la misma temporalidad elegida, SL tras última vela/máximo/mínimo y objetivo en liquidez contraria. Es una pista de verificación, no una transcripción ni una fuente primaria. Se actualizó `Fede_Day28_IFVG_Source_Recovery_Status_v1.md` con esos puntos y se clasificaron `SECONDARY_REFERENCE_ONLY`. No se implementan las reglas, no se modifica el modelo 2026 y no se adjudican eventos B-2026 a partir de este documento.

## 15. Auditoría de integridad del comparador HFD 10s / MultiAlphas 1m

La revisión estática del código incluido en el paquete v4 encontró una discrepancia entre el alcance que se había atribuido a la herramienta en notas anteriores y las comprobaciones realmente presentes en `fede_b2026_10s_1m_source_reconciliation.py`: el comparador comprobaba timestamps, duplicados y la cuadrícula de seis barras, pero todavía no rechazaba explícitamente valores OHLCV no numéricos/no finitos, volumen negativo, `trade_count` negativo/fraccionario ni relaciones OHLC imposibles. También podía tratar una marca 1m desplazada de `:00` como una ausencia de barra en vez de invalidar el contrato del timestamp.

Se corrigió el código local y se añadieron 13 pruebas de regresión en la revisión base; una revisión posterior añadió una prueba adicional para la precisión submicrosegundo (14 en total):

- Rechazar OHLCV no numérico o no finito en fuentes 10s/1m.
- Rechazar volumen negativo.
- Rechazar `trade_count` negativo o no entero en 10s.
- Rechazar barras con `high`/`low` incompatibles con `open`, `close` y entre sí.
- Revalidar los agregados 10s antes de unirlos con 1m.
- Exigir que los timestamps 10s agregados y los timestamps 1m estén alineados al inicio exacto del minuto UTC.

La validación convierte los campos a valores numéricos para comprobarlos, pero no rellena, corrige ni interpola datos. No añade reglas de trading ni cambia la adjudicación de M1/M2/M3.

Resultado en la extracción de trabajo: **144/144 unittest**, **144/144 pytest con warnings como errores**, `py_compile` aprobado y plantilla JSON válida. Desglose: Risk Guard 35, Strategy Guard 29, adjudicación M1/M2/M3 52 y reconciliación 10s/1m 28.

**Límite:** las pruebas usan fixtures sintéticos. No se han recuperado los Parquet originales HFD/MultiAlphas y no se ha ejecutado reconciliación de mercado real. El componente continúa `LOCAL_TESTED`, no `VERIFIED` ni integrado en el repositorio original.


### Revisión de precisión submicrosegundo en la cuadrícula HFD 10s

Una revisión de límites temporales encontró un caso no cubierto: `_timestamp_grid_is_complete()` comprobaba `second` y `microsecond`, pero no el componente `nanosecond` de `pandas.Timestamp`. Una serie con seis marcas desplazadas exactamente 1 ns (`:00.000000001`, `:10.000000001`, …, `:50.000000001`) podía superar la prueba de intervalos de 10 segundos y ser declarada cuadrícula completa, aunque no estuviera anclada al inicio canónico de la rejilla.

Se corrigió el control para exigir también `stamps[0].nanosecond == 0` y se añadió `test_submicrosecond_offset_ten_second_grid_is_incomplete`. El caso se clasifica como `incomplete_10s_minute`; no se redondea ni se corrige automáticamente el timestamp.

Regresión local actualizada: **144/144 unittest**, **144/144 pytest con warnings como errores**; `py_compile` y JSON válidos. Desglose: Risk Guard 35, Strategy Guard 29, adjudicación 52 y comparador 28. El comparador permanece `LOCAL_TESTED`: los fixtures son sintéticos y siguen faltando los Parquet originales.


## 17. Rechazo de timestamps sin zona horaria explícita

Una revisión del flujo de lectura encontró que `pd.to_datetime(..., utc=True)` interpreta silenciosamente timestamps ingenuos (sin zona horaria) como UTC. Para datos de mercado esto es peligroso: una hora local de Nueva York sin offset podría convertirse en un minuto UTC incorrecto y emparejar barras equivocadas.

Se incorporó `_parse_explicit_timezone_to_utc()` y se usa en los tres puntos de entrada del comparador: agregación de barras 10s, reconciliación de los frames agregados/1m y lectura de ambos Parquet en `run()`. El comportamiento ahora es:

- Aceptar columnas datetime con zona horaria y convertirlas a UTC.
- Aceptar valores de texto solo si cada timestamp declara un offset/zona explícita, por ejemplo `Z` o `-04:00`.
- Rechazar datetime64 sin zona y strings sin offset con `timezone-naive`.
- Rechazar nulos y valores temporales malformados con errores controlados.
- No inferir `America/New_York`, no asumir UTC, no desplazar ni redondear timestamps.

Se añadieron siete pruebas de regresión: naive datetime en 10s y 1m; naive ISO string en 10s y 1m; aceptación/normalización de ISO strings con offset; y rechazo de naive timestamps en ambas rutas de lectura de Parquet.

Regresión local actual: **151/151 unittest y 151/151 pytest con warnings como errores**. Desglose: Risk Guard 35, Strategy Guard 29, adjudicación M1/M2/M3 52 y comparador 35. `py_compile` y plantilla JSON válidos. Esta corrección endurece el contrato temporal, pero no demuestra la zona horaria real de los Parquet ausentes ni valida datos de mercado. El comparador permanece `LOCAL_TESTED`, no `VERIFIED`.


## 18. Revalidación de fuentes primarias Day 15/17/19 — 6 de diciembre de 2026

Se volvieron a localizar las páginas oficiales de YouTube del canal de Fede Esses y se confirmó identidad, título y fecha de publicación:

| Lección | Video oficial | Publicación | Estado de contenido |
|---|---|---|---|
| Day 15 — Risk Management | https://www.youtube.com/watch?v=pYtvoK5y_Uk | 03-mar-2025 | `OFFICIAL_VIDEO_IDENTITY_CONFIRMED; PRIMARY_TRANSCRIPT_NOT_RECOVERED` |
| Day 17 — Where to Place Your Stop Loss and Take Profit | https://www.youtube.com/watch?v=nDY8aNVU0mA | 05-mar-2025 | `OFFICIAL_VIDEO_IDENTITY_CONFIRMED; PRIMARY_TRANSCRIPT_NOT_RECOVERED` |
| Day 19 — Calculate Risk and Entry Types | https://www.youtube.com/watch?v=-FO1uJdtWPU | 07-mar-2025 | `OFFICIAL_VIDEO_IDENTITY_CONFIRMED; PRIMARY_TRANSCRIPT_NOT_RECOVERED` |

Las páginas públicas devuelven metadatos y descripción promocional, pero no se recuperó una transcripción hablada utilizable. Los tres medios tampoco aparecen en el Drive conectado de Descript consultado anteriormente. La página oficial del Bootcamp anuncia 50 clases y acceso tras registro; ese catálogo no sustituye el contenido hablado. No se declara que los subtítulos estén deshabilitados: únicamente que no se pudieron recuperar por las rutas consultadas.

**Impacto metodológico:** ninguno de los detalles de riesgo, SL, TP, lotaje o tipos de entrada se promueve a `SOURCE_CONFIRMED` por esta búsqueda. Los documentos secundarios siguen como pistas de verificación. Se mantiene la separación entre las reglas definitivas 2026 (0.5%–0.7% por operación) y cualquier regla histórica pendiente de Day 15/17/19.

### Regresión limpia del paquete local

Se volvió a ejecutar la copia limpia del paquete v8, sin cachés: **151/151 unittest**, **151/151 pytest con warnings como errores**, `py_compile` aprobado y plantilla JSON válida. Desglose: Risk Guard 35, Strategy Guard 29, adjudicación M1/M2/M3 52 y comparador HFD/MultiAlphas 35. Estas pruebas son locales/sintéticas y no equivalen a integración en el repositorio original, reconciliación de Parquet reales ni validación de rentabilidad.

**Sin cambios en bloqueos:** no hay Parquet originales disponibles en la Library/contenedor consultados; no se recuperó el repositorio original; siguen 0/6 eventos B-2026 adjudicados y 0/35 campos manuales del 25-sep.


## 19. Revisión de software en la fuente primaria definitiva 2026 — 6-dic-2026

Se reexportó en solo lectura la transcripción española de la composición primaria 2026 y se revisó el tramo inicial, que no estaba reflejado en el inventario anterior. Aparecen tres componentes del entorno operativo:

| Componente | Evidencia primaria | Clasificación actual | Límite |
|---|---|---|---|
| Journal / auditoría de operaciones | 02:12–02:28: el ASR transcribe el nombre como “Tradecela”; Fede describe una aplicación conectada al broker que incorpora los trades diarios y permite revisar/auditar el historial. | `ASR_NAME_UNCONFIRMED; FUNCTION_SOURCE_CONFIRMED; LIKELY_TRADEZELLA` | TradeZella coincide funcionalmente con la descripción de sincronización de broker y journal, pero el nombre pronunciado debe cotejarse con el audio antes de marcar la marca como confirmada. |
| Replicador de cuentas | 02:36–02:56: Fede describe una cuenta líder que replica los trades a las demás cuentas. | `PRIMARY_FUNCTION_CONFIRMED; VENDOR_UNNAMED_IN_AUDIO` | La transcripción no nombra el proveedor del copier. |
| Apex Trader Funding | 03:00–03:09: Fede la menciona como una de las empresas de fondeo que utiliza. | `PRIMARY_EXAMPLE_CONFIRMED` | Es una prop firm, no un indicador, broker ni regla de entrada. La mención no implica que la estrategia dependa de Apex. |

### Triangulación de TradeSyncer

La descripción del video oficial de la estrategia 2026 incluye un enlace rotulado `TradeSyncer`. Un perfil editorial secundario identifica ese enlace como replicador. La combinación es consistente con la función de copia de cuentas que Fede describe en el audio, pero el nombre del proveedor no se pronuncia en la transcripción revisada. Estado: `PRIMARY_DESCRIPTION_LINK; SECONDARY_FUNCTION_MATCH; PROVIDER_NOT_YET_VERIFIED_AS_THE_COPIER`. No sustituir automáticamente el campo de proveedor desconocido por TradeSyncer.

### Tratamiento de TradeZella

El nombre ASR “Tradecela” es compatible fonéticamente con TradeZella, y la documentación oficial de TradeZella describe sincronización de operaciones desde brokers y funciones de journal/reporting. Esta coincidencia funcional solo sirve como pista para revisar el audio; no demuestra por sí sola que la marca mencionada sea TradeZella. Estado: `LIKELY_TRADEZELLA; AUDIO_CONFIRMATION_REQUIRED`.

### Separación entre stack operativo y estrategia

Estos componentes describen cómo Fede registra y replica su operativa, no nuevos filtros de entrada. No se añadieron TradeZella, TradeSyncer ni Apex como dependencias del Strategy Guard, ni se modificó M1/M2/M3. El software de journal y el replicador se auditan como infraestructura operativa separada de indicadores y herramientas de análisis.

## 20. Day 37 — límite de copia segura en Descript

Se consultó Agent Underlord sobre la creación de una copia independiente de `Fede Bootcamp Day 37 - Cuándo NO hacer Trading - Primary Audio`. El agente confirmó que solo puede editar dentro del proyecto abierto y no puede crear una copia de proyecto independiente. Informó `project_changed: false`: no modificó el proyecto original, no añadió composiciones y no reemplazó el SRT. Para retranscribir sin alterar el original, primero debe duplicarse el proyecto desde Descript Home/Drive (`Duplicate` o `File > Save as copy`) y después trabajar sobre esa copia. Hasta entonces, Day 37 permanece `PRIMARY_AUDIO_AVAILABLE; ENGLISH_ASR_EXPORT; REVIEW_REQUIRED`.


## 21. Identificación del repositorio GitHub — resultado de búsqueda 6-dic-2026

Se investigó el repositorio público homónimo `entukio/Nasdaq_trading_strategy_lab` que apareció en la búsqueda global. **Es un falso positivo y no es el repositorio de Fede**: su README lo identifica como `Falcon Brain`, describe un prototipo de señales para acciones NASDAQ con indicadores RSI/MACD/Bollinger y no contiene referencias a Fede, IFVG, sweeps de liquidez ni modelos M1/M2/M3. Su única rama visible es `main`, su propietario es `entukio` y el permiso conectado es solo lectura. No se abrió PR, no se creó Issue y no se modificó ese repositorio.

La cuenta GitHub conectada se revisó por afiliación: no hay repositorios Fede/NASDAQ en `owner`, `collaborator` ni `organization_member`; tampoco aparece en las búsquedas de repositorios instalados. Los repositorios propios visibles son de otros proyectos y no deben usarse como sustituto.

El único repositorio original identificado por los registros de proyecto sigue siendo el directorio local `nasdaq-strategy-lab` en `DESKTOP-VA9BGV3`, rama `master`, último HEAD local conocido `f830e03624956ff8845deeeceb0f83836925365f`, sin remoto Git configurado. El host original permanece reportado offline. El último estado conocido del directorio es un snapshot de 3-dic-2026; no se debe presentar ese HEAD como estado actual en tiempo real. `DESKTOP-NE02F0F` fue usado en una sesión anterior para un checkpoint `c4fbb94`, pero no está verificado como sustituto actual y no se utilizó en esta continuación.

**Estado de integración:** `BLOCKED_ORIGINAL_HOST_OFFLINE_AND_NO_REMOTE`. El paquete local v9 no se ha subido a ningún repositorio. La Issue maestra sigue siendo un borrador local. No gastar cuota de Desktop Commander Remote para volver a comprobar un host que aparece desconectado; reanudar la integración cuando el host original esté disponible y se pueda verificar el árbol real.

## 22. Verificación de distribución local v11 — 6-dic-2026 UTC

Se saneó el paquete de distribución local: se excluyeron `.pytest_cache`, `__pycache__` y archivos `.pyc`, y se eliminó la duplicación de la carpeta URL-encoded. La distribución conserva una única raíz `Docs Modelo de Fede/`.

La extracción limpia volvió a pasar **151/151 unittest** y **151/151 pytest** (`-W error -p no:asyncio`), además de `py_compile` y la validación JSON de la plantilla. No se cambió código de estrategia ni se promovió ninguna regla metodológica en este paso.

**Límite:** v11 es una distribución local verificada, no una integración en el repositorio original. El host `DESKTOP-VA9BGV3` sigue reportado offline; los Parquet HFD/MultiAlphas y el paquete original de 35 campos no están disponibles; permanecen 0/6 eventos adjudicados y 0/35 campos del 25-sep. No hay señales, backtest ni P&L validado.


## 23. Protección de horario Asia — 6 de diciembre de 2026

La fuente primaria 2026 indica Asia 08:00–09:30 ET, pero omite AM/PM. 20:00–21:30 ET es la interpretación contextual más plausible; aún no está confirmada por una etiqueta visual ni por otra fuente primaria. La ventana 08:00–09:30 AM ET sería premarket y no debe autorizarse como Asia.

Se aplicó un parche preventivo en la copia local de `fede_2026_strategy_guard.py`: `Session.ASIA` devuelve `SessionPhase.UNRESOLVED` y toda solicitud de operación Asia devuelve `ASIA_WINDOW_UNRESOLVED`. NY AM conserva 09:30–11:00 ET. No se autorizó ninguna interpretación por inferencia.

Fuentes primarias pendientes de transcripción:
- `The Best Trading Strategy for the Asian Session` (28-may-2026): https://www.youtube.com/watch?v=6gD2P6kXFsQ.
- `Trading the Asian Session in Pursuit of the TP Live - Live Session 6` (26-may-2026): https://www.youtube.com/watch?v=oDHku7ivJWM.

Validación desde extracción limpia v12: **151/151 unittest**, **151/151 pytest con `-W error -p no:asyncio`**, `py_compile` aprobado. No se modificó el repositorio original, no se publicaron commits ni la Issue, y no se usó Desktop Commander Remote.

Se intentó una consulta read-only a Agent Underlord para cotejar un nombre en el audio de la estrategia 2026; devolvió acceso denegado. El proyecto de Descript no fue modificado ni publicado. Se envió feedback genérico a Descript sobre la diferencia entre permisos de lectura/exportación y permisos del agente.

**Bloqueos sin cambio:** 0/6 eventos B-2026 adjudicados; 0/35 campos manuales del 25-sep; Parquet originales ausentes; repositorio original inaccesible; Day 15/17/19 y Day 38/41/42/45/47 sin transcripción primaria recuperada; P&L no validado y trading real deshabilitado.

**Siguiente paso P0:** revisar la imagen del gráfico o transcribir una fuente oficial de Asia para confirmar AM/PM. Mantener Asia bloqueada hasta entonces.

## 24. Ampliación del corpus IFVG y ruta de recuperación — 6-dic-2026

La metadata del canal oficial confirma una playlist `Estrategia IFVG - ICT x SMC` de 27 videos, separada del Bootcamp de 50. El ID y el listado completo de elementos no se recuperaron; no se declara auditada esa playlist.

Fuentes oficiales IFVG identificadas para revisión cronológica:
- Estrategia 2024 ICT x SMC, 27-dic-2023: https://www.youtube.com/watch?v=rg6Pk9doyAU.
- Secrets of My IFVG Strategy, 26-feb-2024: https://www.youtube.com/watch?v=h5I5_FT42H8.
- Inverse Fair Value Gap - Leaked Class #2, 03-abr-2024: https://www.youtube.com/watch?v=cMCl9lxQeEs.
- Day 28 — Inverse Fair Value Gap, 16-mar-2025: https://www.youtube.com/watch?v=NTnjdu_rwWI.

El perfil editorial MarketFramework (no avalado por Fede) afirma que enseñó tres tipos de entrada IFVG en 2024 y luego dos preferidas en 2025. El video explicador 2025 que el perfil cita no tiene ID confirmado. Esta afirmación queda `EDITORIAL_LEAD`; no se inventan ni se implementan variantes.

Se revalidó metadata oficial de dos fuentes para la sesión Asia: https://www.youtube.com/watch?v=6gD2P6kXFsQ (28-may-2026) y https://www.youtube.com/watch?v=oDHku7ivJWM (26-may-2026). Ambas siguen sin transcripción primaria recuperada. La ventana Asia de la estrategia 2026 conserva `AM_PM_UNRESOLVED`; el guardrail local continúa fail-closed.

Se identificó TranscriptYT como posible ruta pública para recuperar captions de YouTube con timestamps. No se ejecutó el formulario, no se creó cuenta ni se consumieron créditos. La ruta es `RECOVERY_PATH_IDENTIFIED`, no `TRANSCRIPT_RECOVERED`. Descript Drive continúa sin medios Day 15/17/19 ni Asia.

No hubo cambios de código, pruebas, reglas M1/M2/M3, commits ni integración. El último resultado de pruebas v12 permanece: 151/151 unittest, 151/151 pytest (`-W error -p no:asyncio`) y `py_compile` aprobados. No se usó Desktop Commander Remote.

**Siguiente paso P0:** recuperar transcripciones primarias de Day 15/17/19 y las dos fuentes de Asia; después revisar cronológicamente los cuatro videos IFVG y recuperar la lista completa de la playlist de 27 videos.


## Actualización de recuperación de captions oficiales — 7 de diciembre de 2026

La auditoría local del corpus completo de captions del Bootcamp modifica el estado de disponibilidad documental de Day 15/17/19:

| Lección | Video oficial | Caption recuperado | Segmentos | SHA-256 del VTT |
|---|---|---|---:|---|
| Day 15 — Risk Management | `pYtvoK5y_Uk` | YouTube auto-caption, español | 960 | `7d270074946b42c3433c1ce34811c98c2aa7a0f9f196aabd05bb4a5b0b40b43d` |
| Day 17 — Stop Loss y Take Profit | `nDY8aNVU0mA` | YouTube auto-caption, español | 1,898 | `aeb1846e175987c3da74cb76264a4fbb46ac9794b0b778f4a2f05ce52c50c147` |
| Day 19 — Calculate Risk and Entry Types | `-FO1uJdtWPU` | YouTube auto-caption, español | 794 | `5be2168e9af14849450993190f6cc4731fa4ccbface0f7f8409d126397a2c0f4` |

**Procedencia e integridad:** los tres IDs coinciden exactamente con los videos oficiales registrados en la matriz. Las pistas forman parte de `fede_caption_sources_2026-12-03_50videos.zip`, cuya SHA-256 es `2ce712fd7cfa721d8bb26782b0bbe7132b0d8821708ddcde93b46c1423c488cb`. El archivo fuente pasó `testzip()`; los 50 VTT del Bootcamp coinciden con el tamaño, SHA-256 y conteo de segmentos del índice. Se archivaron VTT y TXT con timestamps en `Fede/Bootcamp_50_Lessons/`.

**Corrección de estado:** reemplazar la lectura de “no existe transcripción/caption” por `OFFICIAL_YOUTUBE_AUTO_CAPTIONS_AVAILABLE; SPANISH; ASR_REVIEW_REQUIRED`. La búsqueda de Descript sigue sin encontrar proyectos/audio de Day 15/17/19; esto es un estado distinto y no contradice que existan captions automáticos públicos.

**Límite:** son captions automáticos, no una transcripción humana verificada ni una exportación de Descript. El ASR contiene errores visibles; aún no se adjudican reglas a partir de ellos sin revisión de pasajes y términos técnicos. Day 15/17/19 siguen siendo metodología histórica 2025 y no modifican el contrato de la estrategia definitiva 2026 (riesgo 0.5%–0.7% por operación).

Esta corrección supersede cualquier frase de este documento que sugiera que no hay texto de captions disponible para esos tres videos; no cambia el estado de acceso a Descript ni convierte el contenido en `VERIFIED`.


## Primera extracción de anclas Day 15/17/19 — captions automáticos, revisión pendiente

Se realizó una primera lectura textual con timestamps de las nuevas pistas VTT/TXT. Es un **mapa de revisión**, no una adjudicación final de reglas: las pistas son ASR, pueden omitir decimales y no se cotejaron todavía con cada gráfico/audio.

### Day 15 — Gestión de riesgo (2025)
- 01:42–02:17 y 02:44–03:55: el texto ASR sugiere recomendaciones de riesgo diferenciadas por Forex/futuros, experiencia y retiros, además de referencias a límites de pérdida de cuentas fondeadas.
- 04:44–06:07: aparecen cifras que el ASR representa como 0.5% y 1%, con distinción entre principiantes/avanzados y Forex/futuros.
- 10:52–11:18: se describe dividir cuentas fondeadas entre grupos que operarían con distintos porcentajes.
- 13:57–15:57: aparecen cifras transcritas como 5% y 10% para capital propio/cuentas pequeñas. **No usar literalmente:** el ASR puede haber perdido el separador decimal (por ejemplo, 0.5 frente a 5); la frase debe escucharse en el video antes de documentar porcentajes.
- Estado: `CAPTIONS_AVAILABLE; NUMERIC_ASR_AMBIGUOUS; AUDIO_VISUAL_ADJUDICATION_PENDING; HISTORICAL_2025_ONLY`.

### Day 17 — Stop Loss y Take Profit (2025)
- 03:51–04:27: el texto relaciona el TP con liquidez opuesta y el SL con la zona de liquidez cuya superación invalidaría el análisis; advierte contra stops demasiado expuestos a una manipulación que luego continúa al objetivo.
- 13:56–15:31: aparecen tres alternativas de SL para un ejemplo bajista: por encima del último swing high, por encima de la vela que crea el IFVG o por encima del FVG. El texto dice que Fede suele preferir la vela que crea el IFVG. Requiere comprobar el gráfico para identificar exactamente qué vela/zona está señalando.
- 15:34–15:43: el ASR describe IFVG como un FVG invalidado por una vela que cierra al otro lado; no convertir esta frase aislada en una regla universal cuerpo/mecha sin revisar el audio y el contexto visual.
- 18:26–18:42: el TP se dirige a liquidez clara y cercana; menciona como referencias el primer swing high de 15m o 1H.
- 20:05–20:24: al ajustar el objetivo para mejorar el riesgo-beneficio, advierte no aumentar con ello la probabilidad de que el precio alcance el SL.
- Estado: `CAPTIONS_AVAILABLE; VISUAL_CONTEXT_REQUIRED; HISTORICAL_2025_ONLY`.

### Day 19 — Cálculo de riesgo y tipos de entrada (2025)
- 04:45–05:34: nombra `Position Sizer / Position Sizer Calculator` para MetaTrader, como ayuda para calcular lotaje en Forex a partir de la operación y riesgo elegidos.
- 06:01–07:15: el valor monetario por punto/tick depende del broker y del activo; el ejemplo menciona micro futures y un valor de 2 por punto, pero los números incompletos del ASR no se adoptan como especificación contractual.
- 07:21–08:50: describe la herramienta de posición de TradingView para calcular contratos, riesgo en porcentaje/dólares y resultado potencial usando la zona de entrada y el stop.
- 09:12–09:36: explica entradas limit y dice que no suele utilizarlas en el ejemplo descrito; 10:00–10:24 muestra una entrada a mercado y comenta diferencias de spread/ejecución entre Forex y futuros. No generalizar el ejemplo como prohibición universal de órdenes limit.
- 11:08–11:58: muestra un ejemplo de parciales con contratos; requiere revisar la imagen para fijar cantidades y secuencia.
- 12:23–12:44: define break-even en el ejemplo como mover el SL a la zona/precio de entrada; menciona que comisiones pueden dejar un pequeño resultado neto distinto de cero.
- Estado: `CAPTIONS_AVAILABLE; TOOLING_AND_VISUAL_DETAILS_PENDING; HISTORICAL_2025_ONLY`.

**Decisión metodológica:** estos tres videos pasan de “sin captions disponibles” a “captions automáticos disponibles y pendientes de revisión”. No se actualizan aún reglas del modelo 2026, no se cambia el guardrail de riesgo y no se marca ningún componente como `VERIFIED`. En particular, no se deben mezclar las recomendaciones históricas de Day 15 con el riesgo 0.5%–0.7% por trade documentado en la estrategia definitiva 2026.


## Drift de implementación detectado: ventana Asia — 7-dic-2026

La referencia v14 implementa el criterio fail-closed: la fuente 2026 dice `08:00–09:30 New York time` sin AM/PM; `Session.ASIA` queda `UNRESOLVED` y `request_trade()` devuelve `ASIA_WINDOW_UNRESOLVED`. Solo NY AM (09:30–11:00 ET) queda habilitada en ese guard.

El código anterior del repositorio raíz todavía contradice esto:
- `fede_2026_rules.py`: `WINDOWS['asia'] = (08:00, 09:30)`.
- `test_fede_2026_rules.py`: espera explícitamente que 08:00–09:29 ET sea `asia`.
- Consumidores que dependen de esta clasificación incluyen `fede_b2026_bracket_replay.py`, `fede_b2026_candidate.py`, `fede_b2026_execution_spec.py`, `fede_b2026_expanded_economic_sensitivity.py`, `fede_b2026_priority_reclaim_latency_audit.py`, `fede_b2026_review_validation.py` y `fede_b2026_scenario_replay.py`.

Por ello, no basta con borrar la clave `asia`: `strategy_window()` se reutiliza para clasificación de investigación, replay y validación de ejecuciones. Un cambio directo podría alterar diagnósticos históricos, IDs de eventos y validadores. **No se modificó código en esta actualización.**

Hasta reconciliar la arquitectura, cualquier conteo o resultado etiquetado `Asia` en el repositorio raíz debe leerse como diagnóstico del intervalo candidato 08:00–09:30 ET, no como evidencia de que esa sea la sesión correcta. Los resultados de IFVG etiquetados Asia (incluidos los de 132 sesiones) no son confirmación de horario ni autorización de trading.

Siguiente corrección técnica propuesta: separar explícitamente `research_window` (clasificación histórica/diagnóstica, preservando intervalos candidatos) de `authorized_strategy_window` (fail-closed; Asia bloqueada hasta resolver AM/PM), y actualizar replay, execution spec, candidate gate y pruebas como una sola migración. No cambiar el horario a 20:00–21:30 por inferencia.


## Addendum ? 7 de diciembre de 2026: Day17 y acceso al repositorio

La disponibilidad de fuentes hist?ricas cambi?: Day15/17/19 tienen captions autom?ticos oficiales en espa?ol dentro del corpus 50/50. Day17 fue revisado en detalle por anclas; Day15 y Day19 a?n requieren revisi?n. El informe Day17 separa reglas, ejemplos y preguntas abiertas; no se promueve ninguna regla a VERIFIED.

Hallazgos Day17: SL en invalidaci?n/liquidez; comparaci?n de stop m?s all? del swing, vela IFVG o FVG; TP en liquidez cercana; mejora de R:R sin aumentar stop-out; BE tras confirmaci?n estructural; parciales opcionales; backtest de ubicaciones de SL caso por caso. Los ejemplos de 2025 permanecen HISTORICAL_2025_ONLY y no modifican el contrato 2026.

El repositorio privado Marzza01/nasdaq-strategy-lab est? accesible y sincronizado en project-main. Esto elimina el bloqueo de acceso, pero no significa que el c?digo est? integrado o validado. La auditor?a del c?digo real, sus pruebas y la correspondencia con la metodolog?a siguen pendientes.

Referencias vigentes:
- Fede_Methodology_Status_Matrix_v9_2026-12-07.md
- Fede_Source_Coverage_Matrix_v5_2026-12-07.md
- Fede_Day17_Stop_Loss_Take_Profit_Audit_v1_2026-12-07.md
- Fede_2026_Risk_Execution_Contract_v1.2_2026-12-07.md

## 25. Revisi?n fuente Day15/Day19 y estado reconciliado Day17 ? 7-dic-2026

Se incorporan al paquete local los informes fuente Fede_Day15_Risk_Management_2025_Source_Review_v2.md y Fede_Day19_Risk_and_Entry_Types_Source_Review_v1.md.

| Lecci?n | Estado de fuente | Pendiente real |
|---|---|---|
| Day15 ? Risk Management | YOUTUBE_AUTO_GENERATED_SPANISH; ASR_REVIEWED | Tabla exacta Forex/futuros y categor?as: cotejo visual/auditivo |
| Day17 ? SL/TP | OFFICIAL_YOUTUBE_AUTO_CAPTIONS_AVAILABLE; PRELIMINARY_ASR_REVIEW_COMPLETE | Contexto visual; swing exacto, vela IFVG/FVG, wick/body, buffer, invalidaci?n, TP, BE, parciales y excepciones |
| Day19 ? Risk and Entry Types | NATIVE_YOUTUBE_TRANSCRIPT_COMPLETE; SOURCE_REVIEWED | Point/tick value por instrumento/broker, fees, slippage, rounding, l?mites de prop firm y exposici?n agregada |

Day15: 0.5% principiantes; posible 1% tras sistema probado y 3?4 retiros; 0.5% como marco final de conservaci?n PA; RR variable por liquidez (ejemplos 1:2/1:3/1:4); escenarios de diez cuentas PA y replicador Apex; opiniones hist?ricas de capital propio. La tabla Forex/futuros no es inequ?voca. Ning?n porcentaje hist?rico se importa a 2026.

Day19: lotes Forex est?ndar/mini/micro/nano y Position Sizer Calculator en MetaTrader; contratos de futuros con valor punto/tick dependiente de activo/broker; TradingView para contratos, riesgo y P&L; market/limit, parciales y BE. USD 2/punto y cuatro contratos son ejemplos contextuales, no defaults. El antiguo ejemplo 1%/USD 10,000 no est? corroborado por el transcript completo.

Day17: el corpus 50/50 aporta 1,898 cues autom?ticos para el video oficial. La auditor?a ASR identifica alternativas de SL, TP por liquidez cercana, revisi?n de stop-out, BE y parciales, pero no sustituye el gr?fico ni la escucha humana. No marcar como regla universal.

Gate de implementaci?n: NO_2026_RULE_CHANGED; NO_CODE_CHANGE; NO_AUTOMATED_SIZING; NO_BACKTEST_OR_SIGNALS. Las tres clases son hist?ricas 2025. El contrato 2026 de riesgo 0.5%?0.7% permanece intacto. La investigaci?n sigue incompleta.


### Day19 ? cruce externo de identidad de herramientas (7-dic-2026)

Se contrastaron las descripciones verbales con documentaci?n oficial de los fabricantes, sin atribuir marcas por similitud:

- **MetaTrader / Position Sizer:** EarnForex mantiene un EA llamado Position Sizer para MT4/MT5. La documentaci?n oficial dice que calcula lotes desde entrada, stop-loss, tolerancia de riesgo, tama?o/moneda de cuenta y tipos de cambio; incluye ?ndices y futuros, valor por punto, margen, spread, costes/comisiones y m?ltiples TP. Es una coincidencia funcional fuerte con la frase de Day19 ?Position Sizer Calculator?, pero Fede no pronuncia el fabricante ni se ha cotejado la interfaz del video. Clasificaci?n: STRONG_CANDIDATE; PRODUCT_IDENTITY_UNVERIFIED. Fuente: https://www.earnforex.com/metatrader-expert-advisors/Position-Sizer/
- **TradingView:** la ayuda oficial documenta las herramientas Long Position / Short Position; permiten configurar cuenta, riesgo en dinero o porcentaje, lote, apalancamiento, entrada, stop, objetivo y precisi?n; muestran tama?o, cantidad, P&L y riesgo-beneficio. La funci?n coincide con lo que Fede describe en Day19, pero el nombre exacto de la herramienta no se pronuncia. Clasificaci?n: OFFICIAL_FUNCTION_MATCH; EXACT_TOOL_ATTRIBUTION_UNVERIFIED. Fuente: https://www.tradingview.com/support/solutions/43000475660-how-to-use-long-and-short-position-drawing-tools/

No se instala ni se recomienda ning?n producto por este hallazgo. La identidad exacta de Position Sizer y la configuraci?n que Fede utilizaba en 2025 permanecen pendientes de confirmaci?n visual. No se importa ninguna funci?n del software como regla metodol?gica.


### Archivo hist?rico Fede preservado ? 7-dic-2026

La rama local local-archive-master contiene 110 commits no presentes en project-main. Se gener? una copia de solo lectura, limitada a rutas Fede, sin fusionar ramas ni modificar historial:
- Archivo: Fede/Source_Library/Legacy_Research_Archive_local-archive-master_2026-12-06.zip
- Origen: local-archive-master HEAD 3193dc87f85ebf26b2cc1d39b0e8178264e86cfa; base com?n 68b38e27bdec0fad5f2b83773ba24ffb267acf49.
- Contenido: 381 archivos: 58 Markdown, 84 Python, 45 JSON, 8 CSV, 184 JPG, 1 PNG y 1 ZIP. Incluye documentaci?n, evidencia visual, reportes, datos y c?digo hist?rico; los scripts se archivaron ?nicamente como referencia y no se ejecutaron ni integraron.
- Tama?o comprimido: 41,663,513 bytes. SHA-256: 6966f3b7f08f6f9e313ab025a3a8014f0af7f7378ea54aca2ed7591603da7844.
- Integridad ZIP: PASS (382 miembros, incluido SOURCE_MANIFEST.json). Escaneo de patrones de credenciales de alta confianza: 0 hallazgos.
- No se hizo stage, commit, push, merge ni checkout. Fabio qued? fuera del archivo por filtro de rutas.
- Estado: ARCHIVED; CONTENT_AUDIT_PENDING. Este paquete conserva versiones hist?ricas y no sustituye la matriz vigente ni autoriza promover reglas de 2025 a 2026.

## 26. Day38 ? estrategia hist?rica y setup A+ (7-dic-2026)

Fuente: video oficial VYPi2B-B7aw, 37:59, 2,350 cues del corpus 50/50. Estado: SOURCE_REVIEW_COMPLETE; VISUAL_ADJUDICATION_PENDING; HISTORICAL_2025_ONLY.

**L?mite de versi?n:** a 02:25?02:31 Fede dice que es la estrategia que utilizaba aproximadamente un a?o antes y que mostrar? cambios respecto de su operativa actual. No se puede tratar Day38 como especificaci?n definitiva 2026.

**Modelo simplificado (03:10?04:45):**
- Definir bias diario; puede cambiar si el mercado aporta nuevas confluencias.
- Marcar liquidez cercana a la apertura: equal highs/lows, buy-side/sell-side liquidity y m?ximos/m?nimos relevantes.
- Esperar sweep de esa liquidez.
- En el camino al objetivo exige un solo FVG claro; si aparecen dos, cambiar de temporalidad para encontrar una lectura limpia.
- Despu?s del sweep, esperar el movimiento contrario que invalida el FVG con cierre del cuerpo m?s all? de la zona, creando IFVG. La mecha sola no cumple esa definici?n.

**Setup A+ ? ocho pasos numerados (08:23?09:59):**
1. Daily Bias claro antes de la apertura, usando Previous Day Candle Close (PDCC); no operar contra ese bias durante la sesi?n.
2. Sweep de liquidez relevante, que puede estar en 15m, 1H o 4H.
3. Reacci?n a un POI: FVG, Order Block o Breaker Block; destaca especialmente FVG/OB.
4. Operar a favor de la estructura; el trade debe ser continuaci?n.
5. Liquidez contraria generada.
6. IFVG.
7. CISD (la caption lo transcribe como CIS; la expansi?n posterior ?Change in State of Delivery? confirma el t?rmino).
8. SMT.

**Correcci?n de conteo:** el retesteo de FVG aparece entre CISD y SMT, pero no se enumera como paso. A 18:39?18:50 Fede lo describe como una preferencia/confluencia que le gusta considerar, no como obligatorio. Por tanto, no son nueve pasos: son ocho pasos numerados m?s un retesteo opcional.

**Ejecuci?n y gesti?n (04:20?05:20; 15:30?17:50):**
- Entrada a mercado en el punto donde se crea el IFVG; tambi?n contempla entrar en el retesteo.
- Stop de referencia sobre/bajo la vela que crea el IFVG o el ?ltimo swing high/low; en el esquema inicial tambi?n menciona el high/low del d?a anterior. Son alternativas hist?ricas, no una ?nica f?rmula universal.
- Objetivo en la siguiente liquidez contraria. EQH/EQL aparecen como objetivos de alta confluencia en esta versi?n antigua, pero Fede dice que ya no se obsesiona con ellos.
- En un ejemplo, suele mover a BE tras el primer m?ximo cuyo cierre queda por encima; es una pr?ctica descrita, no un trigger universal.
- Si hay dos FVG en el camino, muestra cambiar a 2m para buscar uno solo. La direcci?n exacta de ?subir/bajar? temporalidad se conserva como dependiente del contexto, no como regla r?gida.

**Plan hist?rico (06:55?07:45):**
- Operar 09:30?11:00 ET; no operar PM.
- Evitar lunch 11:00?13:30 salvo una excepci?n descrita como ?que la M acumule?; el significado de ?M? no queda claro y no se automatiza.
- Riesgo 0.5% por trade, m?ximo dos trades al d?a y 1% total diario. Si ya hubo un trade BE, no a?ade dos operaciones adicionales.
- Journal de todos los trades en Notion.
- Un ejemplo muestra una noticia de carpeta naranja mientras el trade estaba en BE; no basta para inferir una regla completa de veto/noticias.

**Herramientas y validaci?n (01:05?01:15; 19:20?19:30; 24:09?24:16):**
- Notion para journal/show-run del paso a paso.
- FX Replay para revisar ejemplos y hacer backtesting.
- Fede dice que en el video solo har? uno o dos d?as y que habr? un cap?tulo separado de backtesting; no tratar esta muestra corta como validaci?n estad?stica.
- No se confirma por audio el nombre de una herramienta espec?fica de charting en esta clase.

**Pendientes:** cotejo visual de los ejemplos, direcci?n de las SMT, ancla exacta de CISD, significado de ?M acumule?, y reconciliaci?n con los cambios de 2026. Ninguna regla de Day38 se importa al contrato 2026 ni se marca VERIFIED.


## 27. Integridad de biblioteca completa y bundles locales — 7-dic-2026

La biblioteca Bootcamp 50/50 se verificó directamente desde el ZIP final y su manifiesto externo. Resultado: 105 miembros; 50 VTT + 50 TXT + 5 índices; 50/50 lecciones; 65,814 segmentos indexados; ZIP PASS; ningún archivo de transcripción vacío; 50 hashes VTT y 50 hashes TXT coinciden con el índice. SHA-256 ZIP final: 808cfff647c39ede9544d13ee7a849106a4cc274236f272242e8100f6789d1ea. SHA-256 del ZIP fuente 50-video: 2ce712fd7cfa721d8bb26782b0bbe7132b0d8821708ddcde93b46c1423c488cb. Ver también docs/BOOTCAMP_ZIP_ARTIFACT_MANIFEST_2026-12-07.md.

**Interpretación:** 100% de disponibilidad de captions automáticos españoles, no 100% de transcripción humana revisada. El requisito de biblioteca ZIP está satisfecho; no está cerrada la corrección ASR ni la auditoría de metodología de las 50 lecciones.

Los cinco ZIP externos pertinentes se compararon por contenido y SHA-256 contra el repositorio: 0 miembros únicos. Los 118 Git bundles externos son válidos; exponen 243 refs y 118 object IDs distintos (117 commits y un tree), todos presentes localmente; 0 objetos faltantes. No se importaron ni fusionaron bundles redundantes. No se ejecutó código de trading ni se modificó la estrategia 2026 en esta auditoría.


## 28. Day 4/Day 7 y auditoría selectiva del código — 7-dic-2026

### Fuentes y metodología

- Day 4 — Plataformas & Broker (i4P9gfjQs6A): 2,978 captions automáticos, 58:08.24. Revisión ASR del inventario de software: TradingView, Forex Factory, FX Replay, Notion, MetaTrader, Investing.com, NinjaTrader y Midnight Open. Tradovate/Rithmic son identificaciones probables con ASR defectuoso; Trader's Casa procede del chat y no se atribuye a Fede. Las firmas de fondeo citadas incluyen FTMO, Funding Pips, Apex, My Funded Futures, Topstep y probablemente The5ers. El análisis de brokers de capital propio queda incompleto.
- Day 7 — Qué son las velas (nXVvQYnA83U): 660 captions automáticos, 12:14.399. Revisión ASR de anatomía OHLC, cuerpo/mechas y temporalidades. No define ratios, umbrales, patrones operativos ni volumen medible. No se crea detector ni señal.
- Ambos informes conservan el estado ASR_CONTENT_REVIEWED; VISUAL/AUDIO_REVIEW_PENDING; no se elevan a SOURCE_REVIEWED ni VERIFIED.

Informes: Fede_Day04_Platforms_Brokers_Tooling_Audit_v1_2026-12-07.md y Fede_Day07_Candlestick_Basics_Audit_v1_2026-12-07.md.

### Auditoría de código y corrección de ventana

Se inspeccionaron módulos centrales raíz de reglas, IFVG, HTF y precedencia, además de los guardrails y adjudicador manual v14. Se detectó que evaluate_trade_gate() heredaba la etiqueta histórica Asia 08:00–09:30 ET como elegible. Se añadió authorized_strategy_window() para separar clasificación de investigación y autorización: NY AM 09:30–11:00 ET es la única ventana autorizada por ese gate; Asia falla cerrado como asia_window_unresolved. strategy_window() y los consumidores de replay mantienen su clasificación histórica sin cambios.

La regla IFVG de cierre corporal sigue versionada a Day 28 histórico 2025 y permanece sin resolver para 2026. HTF y enrutamiento M1/M2/M3 siguen siendo herramientas manuales. Los guardrails/adjudicador v14 no están integrados directamente al pipeline raíz B-2026; la reconciliación de esquemas está pendiente.

### Validación

- 186/186 pruebas raíz Fede PASS con -W error, en 12 módulos.
- 116/116 pruebas v14 PASS tras el cambio.
- py_compile y git diff --check PASS.
- No se ejecutó backtest de mercado, no se calculó P&L, no se generaron señales ni se enviaron órdenes.

**Estado:** PARTIAL_CODE_AUDIT; ASIA_WINDOW_UNRESOLVED; FULL_PIPELINE_INTEGRATION_PENDING. Ver Fede_2026_Repository_Code_Audit_v1_2026-12-07.md, Fede_Source_Coverage_Matrix_v6_2026-12-07.md y Fede_Methodology_Status_Matrix_v10_2026-12-07.md.


## 30. Bloqueo integral del backtest B-2026 por fuente IFVG — 7-dic-2026

La auditoría end-to-end confirmó que el pipeline candidato → adjudicación → execution_spec → scenario_replay tenía gates separados. Se conectaron los controles de fuente en candidate y execution_spec:

- Asia 08:00–09:30 ET queda bloqueada como ASIA_WINDOW_UNRESOLVED; los manifiestos mantienen las filas como investigación.
- IFVG cuerpo/mecha permanece unresolved_body_vs_wick y la constante de fuente 2026 es False. candidate engine y execution_spec bloquean cualquier candidato/replay mientras no exista adjudicación primaria 2026.
- review_validation y scenario_replay heredan los bloqueos; no hay replay definitivo posible.
- El campo ifvg_body_close_confirmed se etiqueta como variante histórica Day 28, no como regla 2026.
- Se conservan 264 filas de candidate review (132 Asia/132 NY AM) y 423 de execution template (167 Asia/256 NY AM), todas pendientes. No se encontró archivo de adjudicación completada.

La sensibilidad IFVG de 11 variantes muestra 7 casos donde la mecha precede al cuerpo, 4 en la misma vela, 10 velas de mecha sola y demora máxima de 95 minutos. No hay señales ni trades en ese informe; el timestamp elegido usa el detector Day 28/2025.

Se identificó una brecha de unidades para integrar riesgo: root B-2026 expresa 0.5–0.7 en porcentaje; v14 espera 0.005–0.007 como fracción Decimal. Conversión requerida: percent / 100. El ledger SQLite y el esquema de adjudicación v14 siguen pendientes de integración.

Validación tras los cambios: 193/193 pruebas raíz Fede PASS con -W error; 116/116 v14 PASS; py_compile y git diff --check PASS. No se ejecutó backtest, no se generaron señales ni órdenes.

Informe: Fede_B2026_Pipeline_Gate_Audit_v1_2026-12-07.md. Estado: BACKTEST_GATE_BLOCKED; IFVG_SOURCE_UNRESOLVED; ASIA_WINDOW_UNRESOLVED.


## 31. Corrección de procedencia en CSV B-2026 — 7-dic-2026

Se actualizaron 387 etiquetas source_specification en cuatro CSV generados para dejar de presentar Day 28/2025 como definición IFVG 2026. Solo cambió la metadata de procedencia; timestamps, event_id, precios, métricas y estados quedaron intactos. El gate continúa bloqueado por IFVG cuerpo/mecha no resuelto y Asia AM/PM no aclarado.


## 32. Adjudicación de la fuente IFVG definitiva — 7-dic-2026

La fuente primaria disponible en Descript es audio-only (22:25.94). En 14:50–15:00 define IFVG como un FVG invalidado, pero no determina body-close vs wick-only; la frase de entrar al cierre en 19:40–19:50 es un ejemplo, no un umbral universal. No hay gráficos para revisión visual.

Day 28/2025 contiene captions ASR con cuerpo-cierre explícito en 02:44.640–02:49.229 y 12:03.639–12:10.230; 13:19.839–13:24.360 es ambiguo. No está human-verified. Se conserva como regla histórica/proxy, no como regla 2026. El gate B-2026 permanece bloqueado. Ver Fede_IFVG_2026_Primary_Source_Adjudication_v1_2026-12-07.md.


## 33. Verificación final de fuente IFVG y regresión — 7-dic-2026

La comparación de la fuente definitiva 2026 (audio-only, 22:25.94) con Day 28/2025 confirma que la definición histórica de cierre corporal no se puede promover automáticamente. La fuente 2026 no determina cuerpo/mecha; Day 28 tiene captions ASR explícitos en 02:44.640–02:49.229 y 12:03.639–12:10.230, pero un pasaje ambiguo en 13:19.839–13:24.360 y revisión humana pendiente.

Se registraron en fede_2026_ifvg.py los IDs, medio, duración y timecodes de ambas fuentes. El estado definitivo 2026 sigue unresolved_body_vs_wick y el backtest gate sigue bloqueado.

Regresión final: 195/195 pruebas raíz Fede PASS con -W error; 116/116 pruebas v14 PASS; py_compile y git diff --check PASS. No se ejecutó backtest, no se generaron señales ni órdenes.


## 34. Day 8/9 — tendencia, BOS y MSS — 7-dic-2026

Se revisaron los captions oficiales españoles de Day 8 (gDNUxyVEpdY, 1,032 segmentos, 19:40.72) y Day 9 (SuJNZM2pzmI, 1,280 segmentos, 23:02.24). Se crearon informes separados y matrices v7/v11.

- Day 8: tendencia alcista HH/HL; bajista LL/LH; impulsos/retrocesos; tendencia lateral; la lectura debe etiquetarse por timeframe. El cierre respecto del swing relevante aparece en los ejemplos, pero no se especifica un algoritmo de swing.
- Day 9: BOS es continuación y requiere cierre/desplazamiento más allá del swing relevante; una penetración sin desplazamiento/cierre suficiente puede ser falso quiebre/toma de liquidez. MSS representa cambio de estructura; CHoCH se menciona como nombre alternativo. La estructura interna puede generar liquidez y no debe reemplazar automáticamente a la externa; las temporalidades altas dominan el contexto.
- Límites: no se cuantifica displacement, cuerpo mínimo, swing selection, ni jerarquía universal de timeframes. Captions ASR, no revisión humana ni visual.
- Clasificación: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; VISUAL_ADJUDICATION_PENDING; no se promueven reglas a VERIFIED ni se modifica B-2026.

Informes: Fede_Day08_Trend_Recognition_Source_Review_v1_2026-12-07.md y Fede_Day09_Structure_Breaks_Source_Review_v1_2026-12-07.md. Matrices: Source_Coverage_Matrix_v7 y Methodology_Status_Matrix_v11.


## 35. Day 11/12 — oferta/demanda, mitigación y liquidez — 7-dic-2026

Se revisaron captions oficiales españoles de Day 11 (jqUdIsZNBJY, 1,530 segmentos, 25:05) y Day 12 (XBi6gnThEB0, 870 segmentos, 14:59.2).

- Day 11: zonas de oferta/demanda alrededor del origen/base del impulso; mitigación tras visita/uso; contexto de tendencia y Order Flow. Order Block, Breaker y FVG se mencionan como POI para clases posteriores, pero Day 11 no los define.
- Day 12: pools de liquidez en EQH/EQL, swing highs/lows, inicios de impulsos, trendlines, rangos con liquidez a ambos lados y extremos de highs/lows. La liquidez contraria debe considerarse al evaluar un escenario. El propio creador reserva la toma de liquidez para Day 13.
- Límites: no hay tolerancia cuantitativa para EQH/EQL, algoritmo de zonas/swing/trendline, regla completa de sweep ni objetivo automático. Captions ASR; visual y audio humano pendientes.
- Clasificación: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; VISUAL_ADJUDICATION_PENDING; sin promoción a VERIFIED ni cambios a 2026.

Informes: Fede_Day11_Supply_Demand_Source_Review_v1_2026-12-07.md y Fede_Day12_Liquidity_Source_Review_v1_2026-12-07.md. Matrices: Source_Coverage_Matrix_v8 y Methodology_Status_Matrix_v12.


## 36. Day 13 — toma de liquidez, sweep e inducement — 7-dic-2026

Fuente: 66XrQphkgbE, 1,338 captions, 22:43.84. La clase define sweep como el precio sacando un high/low, tanto mediante mecha como mediante cierre más allá. Por ello sweep no debe codificarse como wick-only. La clase distingue sweep de BOS, que requiere cierre/desplazamiento estructural según el material de Day 9; pueden aparecer en secuencia o coexistir. El sweep no implica reversión automática: la tendencia, la estructura, la liquidez contraria y la confirmación multi-timeframe condicionan el escenario. También introduce inducement como liquidez generada antes de alcanzar un pool/POI más relevante, sin umbral cuantitativo.

Se documentó en Fede_Day13_Liquidity_Sweeps_Source_Review_v1_2026-12-07.md y matrices v9/v13. Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; VISUAL_ADJUDICATION_PENDING; no se promueve a VERIFIED ni se modifica B-2026.


## 37. Day 16 — Fair Value Gap — 7-dic-2026

Fuente: ZWpiO5V_ozI, 1,526 captions, 25:42.48. Day 16 describe FVG como patrón de tres velas donde las mechas de la primera y tercera no se solapan, dejando una ineficiencia; la variante alcista y bajista son simétricas. En los ejemplos, el cierre del cuerpo más allá del límite invalida el FVG. Fede advierte que no todos los FVG son válidos: importa la tendencia y el contexto multi-timeframe. Aunque propone estudiar retesteos como ejercicio, declara que el retesteo de FVG no forma parte de su modelo de entrada actual en esta clase. No cuantifica gap mínimo ni fill ratio.

El informe Fede_Day16_Fair_Value_Gap_Source_Review_v1_2026-12-07.md y matrices v10/v14 quedan registrados. Fuente histórica 2025; ASR revisado, visual/audio humano pendientes. No sustituye la adjudicación primaria IFVG 2026 y no modifica el gate B-2026.


## 38. Day 14 — Miedo ft. Conra Trades — 7-dic-2026

Fuente: v6BQRm1QHO0, 770 captions, 14:46.08. Entrevista sobre miedo pre/post operación, gestión de emociones, riesgo asumido, aprendizaje tras pérdidas, break-even como protección, rutina, exceso de confianza/sobreoperación y aceptación de pérdidas. No se extraen porcentajes, límites diarios/semanales/mensuales ni trigger de BE. El anfitrión presenta a Conra como invitado con más experiencia; captions sin etiquetas de hablante, por lo que no se atribuyen todas las intervenciones a Fede. Informe: Fede_Day14_Fear_Conra_Trading_Psychology_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; SPEAKER_ATTRIBUTION_PARTIAL; sin promoción a reglas cuantitativas 2026.

## 39. Day 18 — Order Block — 7-dic-2026

Fuente: cxOu2bcgDjo, 2,100 captions, 32:30.32. La clase relaciona OB con la última vela contraria antes de BOS/MSS; enumera como filtros un BOS que genere MSS, toma de liquidez previa, OB no mitigado y posibles confluencias FVG/inducement. Explica refinamiento multi-timeframe y variantes decisional/extremo, además de OB de continuación vs retroceso. Se registran variantes y contradicciones sin resolver: mecha/cuerpo/última vela/serie de velas; mitigación frente a ejemplos de múltiples usos; atribución del ponente/clip (el propio texto distingue cómo Fede usa OB de la recomendación del presentador). OB puede ser confluencia y no gatillo obligatorio.

Informe: Fede_Day18_Order_Block_Source_Review_v1_2026-12-07.md. Matrices: Source_Coverage_Matrix_v11 y Methodology_Status_Matrix_v15. Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; SPEAKER_ATTRIBUTION_PENDING; VISUAL_ADJUDICATION_PENDING; sin promoción a VERIFIED ni cambio de B-2026.


## 40. Day 20 — Equilibrio / Premium & Discount — 7-dic-2026

Fuente: r9pRDYLd-rY, 1,146 captions, 19:50.12. El Equilibrium corresponde al 50% del rango entre swings relevantes: por encima Premium (relativamente caro, contexto de venta) y por debajo Discount (relativamente barato, contexto de compra). Se menciona el uso de Fibonacci, pero el foco está en la división 50%, no en 61.8/78.6. El rango se actualiza cuando cambia la estructura/BOS. La estructura sigue siendo el enfoque principal; Premium/Discount es confluencia valiosa, no condición universal. Se combina con FVG, OB, liquidez y BOS. Data High/Low y AMD aparecen en ejemplos, sin definición completa. Informe: Fede_Day20_Equilibrium_Premium_Discount_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; swing visual pendiente; no promover a gate 2026.

## 41. Day 21 — Cómo operar sin emociones — 7-dic-2026

Fuente: 7zkCD5MxKmc, 1,148 captions, 18:38.88. La clase recomienda backtesting antes de operar capital propio/fondeado, definir por escrito stop/BE/TP y probar el procedimiento, repetir el modelo a favor de tendencia, registrar emociones/errores al cierre de sesión y revisar la semana para detectar FOMO y trades contra tendencia. La mención de 0.5–1% «en el día» es aproximada y ambigua; no se convierte en riesgo por trade ni límite oficial 2026. El ejemplo BOS→FVG→re-ruptura→BE es ilustrativo, no universal.

Informe: Fede_Day21_Trading_Without_Emotions_Source_Review_v1_2026-12-07.md. Matrices: Source_Coverage_Matrix_v12 y Methodology_Status_Matrix_v16. Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; sin promoción de riesgo/BE a reglas 2026.


## 42. Day 22 — Daily Bias — 7-dic-2026

Fuente: pF3-VLd0Tgg, 2,292 captions, 35:02.72. Secuencia de contexto semanal/diario y estructura 4H/1H; 15m/5m para confirmación/ejecución. PDH/PDL son high/low de la vela diaria anterior; también se considera Previous Day Candle Close. La clase distingue liquidez externa diaria (máximos/mínimos) de liquidez interna (FVG diario). Prioriza la estructura HTF: BOS en 3m/5m/15m puede ser solo retroceso frente a 1H/4H/diario. Sweep, BOS y reacción en POI/FVG refuerzan escenarios. Informe: Fede_Day22_Daily_Bias_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; visual de niveles pendiente; algoritmo completo de bias no establecido; sin promoción 2026.

## 43. Day 24 — Trading con noticias / Data High & Data Low — 7-dic-2026

Fuente: LjgljoWDcWc, 876 captions, 15:45.52. Recomienda calendario Forex Factory y filtro USD para NASDAQ; esperar noticias rojas de alto impacto y no predecir el resultado fundamental. Data High/Low son los extremos superior/inferior de la expansión/mechas de la vela de noticia y pueden actuar como pools/targets de liquidez, nunca como obligación de visita ni señal autónoma. Deben alinearse con tendencia, estructura, sweep y POI/FVG/OB. Se menciona que a veces espera la apertura regular si la noticia ocurre antes de ella. Informe: Fede_Day24_News_Trading_Data_High_Low_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; límites visuales pendientes; sin buffers horarios cuantificados ni cambios a reglas 2026.


## 44. Day 23 — Exceso de confianza — 7-dic-2026

Fuente: WYHsyIX40XU, 1,502 captions, 27:05.80. La clase identifica el exceso de confianza tras rachas ganadoras/primeros retiros como detonante de romper filtros, sobreoperar y abandonar paciencia. Fede declara como práctica propia arriesgar 0.5% en cada trade de forma constante y evaluar una serie de operaciones del mismo modelo (20 como ejemplo), no aumentar riesgo para recuperar. Recomienda llegar como observador, no forzar trades, aceptar movimientos perdidos, no cerrar por emoción, no usar stops arbitrariamente ajustados, registrar emociones y evitar revenge trading/operar sin SL. Informe: Fede_Day23_Overconfidence_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; 0.5% es afirmación personal histórica; requiere reconciliación con fuentes de riesgo 2026.

## 45. Day 25 — Cómo tomar una pérdida — 7-dic-2026

Fuente: MeToLHyuBes, 1,556 captions, 26:53.40. La clase distingue pérdida válida (trade conforme al modelo que termina en SL) de error de proceso (FOMO, contra tendencia, retroceso fuera del plan). Recomienda evaluar proceso sobre P&L diario, documentar bias, confluencias, riesgo, trade type, emociones y correcciones; el plan debe contener límites diarios de operaciones y riesgo, pero no se cuantifican. Advierte contra revenge trading y contra abrir automáticamente una operación contraria tras una pérdida. La preferencia de evitar una segunda operación diaria es una práctica personal expresada, no hard cap. Los resultados aproximados -0.5/-0.7 y +1/+2 son anécdotas, no parámetros. Informe: Fede_Day25_How_to_Take_a_Loss_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; criterios de journal documentados; límites cuantitativos no establecidos; sin promoción a reglas 2026.


## 46. Day 26 — SMT — 7-dic-2026

Fuente: l568b_-taTY, 1,152 captions, 19:07.12. Define SMT como divergencia de high/low entre activos correlacionados. Para NASDAQ, Fede opera NQ y usa S&P 500/ES como confirmación; dice que DXY no le aporta tanto para NASDAQ. Una SMT puede acompañar sweep, FVG y BOS; prefiere divergencias de continuación a favor de HTF, no forzarlas ni operarlas contra tendencia. HTF aporta más contexto que LTF. Tras completarse el movimiento buscado, el nivel deja de ser protegido y pasa a ser liquidez. «Protected high» es su lectura explicativa; Failed BOS se menciona como concepto que no usa actualmente. Informe: Fede_Day26_SMT_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; matching visual NQ/ES pendiente; sin threshold cuantitativo ni promoción a gate 2026.

## 47. Day 27 — Consejos Pre-Market — 7-dic-2026

Fuente: IiUhZ_GWSOA, 474 captions, 08:41.56. Recomienda entrar a gráficos 15–30 minutos antes, revisar Daily Bias/HTF (4H/diario/15m) y actualizar el bias si la apertura cambia la estructura. Dice que sus operaciones premarket personales se limitan a Data High/Low. La rutina de vida busca llegar tranquilo, pero no hay una rutina universal; menciona horario personal 9–11 NY sin convertirlo en ventana oficial. Informe: Fede_Day27_PreMarket_Advice_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; no crear gates horarios ni rutinas obligatorias 2026.


## 48. Day 28 — Inverse Fair Value Gap — revisión ampliada y reconciliación 2026 — 7-dic-2026

Fuente histórica: NTnjdu_rwWI, 906 captions automáticos, 15:55.32. La clase enseña invalidación histórica cuando el cuerpo de una vela cierra/desplaza más allá del FVG (02:44–02:49; 12:03–12:13). Aclara que rellenar/tocar no invalida automáticamente y que una mecha puede respetar la zona (13:09–13:24, con frase ambigua sin gráfico). Añade toma de liquidez previa, un único FVG claro en el camino hacia la liquidez y ejemplos de entrada directa en IFVG sin esperar necesariamente BOS/retest. Los criterios de SL/TP son ejemplos, no reglas universales.

Se recuperaron captions oficiales del corpus 50/50, por lo que se actualiza el estado de recuperación: ASR_CONTENT_REVIEWED; audio humano/visual pendientes. Se versionaron Fede_Day28_IFVG_Source_Review_v1_2026-12-07.md, Fede_Day28_IFVG_Source_Recovery_Status_v2_2026-12-07.md y Fede_IFVG_2026_Primary_Source_Adjudication_v2_2026-12-07.md. Matrices: Source_Coverage_v16 y Methodology_Status_v20.

La fuente primaria definitiva 2026 sigue siendo audio-only; confirma IFVG como FVG invalidado usado para entrada, pero no resuelve body vs wick. Las reglas adicionales de Day28 son históricas 2025 y no se promueven. Estado: IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; IFVG_RULE_STATUS_FOR_DEFINITIVE_2026=unresolved_body_vs_wick; B-2026 BACKTEST_GATE=CLOSED. No se modificó código ni se ejecutó backtest.


## 49. Day 29 — Consejos Post-Trading — 7-dic-2026

Fuente: Z33AW26cMIU, 744 captions, 12:27.20. Recomienda journal inmediatamente después de cada trade con razón, errores y correcciones; límite personal de dos trades diarios; aceptar días sin entrada y priorizar calidad; desconectarse al cerrar la sesión; revisión semanal y backtesting. Su ventana local argentina 10:30–12:00 equivale aproximadamente a 09:30–11:00 NY, pero es una práctica personal. Informe: Fede_Day29_Post_Trading_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; no promover horario ni rutina a regla universal 2026.

## 50. Day 30 — Teoría de los Cuartos — 7-dic-2026

Fuente: LKD0vQlI1yQ, 974 captions, 18:14.84. Divide año en cuatro quarters, día en cuatro sesiones teóricas de seis horas y cada sesión en cuatro bloques de 90 minutos. Friday queda fuera del ciclo normal. Presenta secuencias Q1/Q2/Q3/Q4 de continuación/acumulación/manipulación/distribución/retracción, no deterministas. True Open es el inicio de Q2 (ejemplo NY AM 07:30); filtro histórico: vender por encima y comprar por debajo. La teoría se usa como confluencia, no señal autónoma; horarios requieren DST/calendario. Informe: Fede_Day30_Theory_of_Quarters_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; sin validación estadística ni promoción de horarios a 2026.

## 51. Day 31 — Trading Plan — 7-dic-2026

Fuente: 8-gG13AyuSA, 1,314 captions, 22:54.16. Se separa plan antiguo del snapshot más reciente de 2025. El plan más reciente leído en clase: premarket 08:45/09:00–09:30 NY; operar 09:30–11:00 NY; no PM (excepción de lunch si AM acumula y distribución ocurre 11–12); 0.5% por trade; máximo dos trades/día y 1% riesgo diario; journal Notion diario; stop debajo del último swing o vela IFVG; no tres trades, no contra bias/retrocesos, no antes de noticias rojas especificadas, no entrar sin IFVG o CISD. A+ integra Daily Bias, POI/estructura HTF, continuación, liquidez contraria, IFVG/CISD/FVG y SMT. TP en primera liquidez clara; BE tras ruptura de high en ejemplo. Informe: Fede_Day31_Trading_Plan_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; notebook visual pendiente; parámetros no promovidos a 2026 hasta reconciliar con fuentes definitivas/código.


## 52. Day 32 — Estructura Interna y Externa — 7-dic-2026

Fuente: f6s15gIdifA, 1,378 captions, 22:58.80. Aunque el título usa «estructura», la clase define específicamente liquidez interna diaria como FVGs/ineficiencias diarias y liquidez externa como swing highs/lows diarios relevantes. Explica el desplazamiento entre IRL y ERL, con estructura para decidir continuación o agotamiento; tomar ERL no implica automáticamente reversión. Se refinan niveles en 4H/1H/LTF y se usan PDH/PDL/cierre diario, swings semanales y SMT NQ/ES. Informe: Fede_Day32_Internal_External_Liquidity_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; visual pendiente; no generalizar a toda estructura interna/externa ni promover a 2026.

## 53. Day 33 — Journal — 7-dic-2026

Fuente: 4lS0aS8TIG0, 852 captions, 14:17.24. Journal diario obligatorio incluso sin trade, con ganancia o pérdida. Registra fecha, bias, confluencias, temporalidades, trade type/grade A-A+, riesgo, razón, ejecución, stop/target, resultado, emociones, errores y correcciones; también motivo de no operar y el «trade perfecto» del día. El journal permite detectar patrones repetidos como operar contra 4H/CISD o sobreoperar tras una ganancia. Informe: Fede_Day33_Journal_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; plantilla visual pendiente; sin promoción automática de score A/A+ a probabilidad 2026.

## 54. Day 34 — CISD — 7-dic-2026

Fuente: 9p50OI_ZkOQ, 1,270 captions, 20:08.84. CISD (Change in State of Delivery) es una de las principales confirmaciones de Fede junto con IFVG. Se describe después de sweep de liquidez en key level y reversión rápida; se marca en la última vela contraria o serie, usando close/open según el ejemplo, y exige cierre del cuerpo más allá del nivel. Puede preceder a CHoCH y existir sin BOS, por lo que deben mantenerse detectores separados. Después puede esperarse retroceso a FVG/CISD y usar IFVG/SMT/sweep como confluencias. Informe: Fede_Day34_CISD_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; anchor open/close y vela/serie requieren visual; sin promoción a regla 2026.


## 55. Day 35 — Complicating Things — 7-dic-2026

Fuente: RkV4Op4S3CA, 486 captions, 07:38.36. Advierte contra sobrecomplicar el plan con demasiadas confluencias. Resume el flujo como Daily Bias, liquidez, HTF, sweep/reacción en POI y un modelo de entrada (IFVG, CISD o BOS/FVG), buscando liquidez opuesta. No exige Quarter Theory perfecta ni OB 4H todos los días. La prioridad es tendencia superior; señales LTF no justifican por sí solas operar contra ella. Informe: Fede_Day35_Complicating_Things_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; sin promoción 2026.

## 56. Day 36 — Cómo hacer Backtesting — 7-dic-2026

Fuente: yDxNtEFI-jY, 994 captions, 17:25.80. Fede recomienda FX Replay (TradingView como alternativa), MNQ y ES side-by-side para comparar SMT, elegir fechas/sesiones y usar Next Session/custom time para saltar a 08:30 NY u open. Propone empezar con hipótesis clara, probar una variable o estrategia completa con top-down 4H/1H/15m/LTF, recolectar frecuencias/resultados y comparar variantes, por ejemplo stop bajo vela IFVG vs último swing low, midiendo R:R. Veinte días/trades son ejemplo, no muestra mínima. Informe: Fede_Day36_Backtesting_Method_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; protocolo estadístico formal pendiente; plataforma solo identificada históricamente.

## 57. Day 37 — Cuándo NO hacer Trading — 7-dic-2026

Fuente: nc1xNRpbQqk, 1,550 captions, 28:29.92. No operar sin entrada a favor de tendencia, mientras el precio solo retrocede hacia POI, con Daily/4H bias confuso, dentro de estructura interna/acumulación sin sweep externo, ni con price action lateral sin desplazamiento. Después de sweep debe observarse Order Flow/reacción. Si se opera dentro de estructura interna, targets deben ser más modestos. Friday se menciona como día potencial de reversal y motivo de cautela, no prohibición. Informe: Fede_Day37_When_Not_to_Trade_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; thresholds objetivos pendientes; sin hard gates nuevos 2026.


## 58. Day 38 — Mi estrategia de por vida — 7-dic-2026

Fuente: VYPi2B-B7aw, 2,350 captions, 37:59.20. Reitera snapshot del plan 2025: 0.5% por trade, 1% diario, máximo dos trades, 09:30–11 NY, Notion diario, no contra bias, no antes de noticias rojas, no entrar sin IFVG o CISD. Checklist A+ de ocho pasos: (1) Daily Bias claro/Previous Day Candle Close, (2) sweep relevante, (3) POI FVG/OB/Breaker, (4) continuación de estructura, (5) liquidez contraria generada, (6) IFVG, (7) retesteo FVG, (8) SMT. La clase también muestra entrada directa IFVG/CISD o esperar retroceso si el R:R es pobre; conservar variantes separadas. Informe: Fede_Day38_Lifetime_Strategy_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; checklist A+ documentado; sin promoción automática a 2026.

## 59. Day 39 — Patrones repetitivos — 7-dic-2026

Fuente: NuT5O8rnmfM, 914 captions, 18:39.20. Describe revisión semanal los viernes 14:30 (horario personal) usando TradingView replay desde lunes 02:00 hasta viernes; en cada sesión registra trade ideal y lo compara con la ejecución real/no-trade. Revisa bias, confluencias, sweep, FVG/IFVG, CISD, SMT, entrada, TP, BE, FOMO y patrones de conducta. Los cambios al modelo deben validarse y no derivarse de un solo trade. Informe: Fede_Day39_Repetitive_Patterns_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; thresholds estadísticos no establecidos.

## 60. Day 40 — Fondeo y replicar cuentas — 7-dic-2026

Fuente: HUK6sYyIiPY, 442 captions, 07:33.04. Documenta infraestructura histórica: Apex Trade Copier, TradingView, Tradovate (elegido) y Rithmic (alternativa); menciona Apex, My Funded Futures y Topstep, además de un replicador externo multi-firma cuyo nombre no se recupera con fiabilidad. Fede dice que llegó a replicar 20 cuentas y tenía ocho en la grabación, pero no recomienda firmas ni casarse con una. Advierte que permisos de copy trading y payout varían por empresa. Informe: Fede_Day40_Funding_Account_Replication_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; políticas actuales no verificadas; infraestructura fuera del modelo de señales.

## 61. Day 41 — Backtesting estrategia futuros — 7-dic-2026

Fuente: 3k8A7c29MmE, 2,312 captions, 41:29.20. Describe backtesting semanal con TradingView y FX Replay, NQ/ES lado a lado, sin conocer el resultado futuro. Hace análisis top-down semana/diario/4H/1H/15m/LTF, conserva bias HTF hasta invalidación estructural, registra días sin trade y prueba sweep/POI/FVG/IFVG/CISD/SMT. Muestra stops en último swing o vela IFVG, objetivos de liquidez y un ejemplo de reentrada/scale-in con 0.25% adicional frente a 0.5% inicial; es un ejemplo, no regla. El riesgo agregado debe respetar el plan. Informe: Fede_Day41_Futures_Backtesting_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; no look-ahead como principio; reentry risk aggregation no especificada; sin promoción 2026.


## 62. Day 42 — Ejecución en vivo ganadora — 7-dic-2026

Fuente: WIG9k3CYhpY, 772 captions, 21:59.76. Caso de continuación bajista: contexto 4H y swing high respetado; sweep de high 15m y SMT NQ/ES; estructura bajista; CISD 5m/FVG/IFVG; entrada al invalidarse la zona. Stop por encima del último swing high (aunque comenta que la vela IFVG habría dado stop más ajustado); target en swing low/liquidez 15m. Resultado aproximado 1.8R con 0.5% de riesgo y menos de 1% en el día. Informe: Fede_Day42_Live_Winning_Trade_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; caso individual, no inferir rendimiento ni regla universal.

## 63. Day 43 — Plan para escalar tu trading — 7-dic-2026

Fuente: FjefT1Ab5l4, 1,310 captions, 27:53.80. Plan personal de prop firm: ejemplo Apex 50k con objetivo ~6% y trailing drawdown ~5% en las condiciones mencionadas en 2025; riesgo 1% durante evaluación y 0.5% una vez funded; replicación de varias cuentas y posible diversificación entre firmas. Nombra Apex, My Funded Futures, Topstep y un copier externo posiblemente Trader Connect, pero identidad/políticas requieren verificación. Payouts/precios/condiciones son históricos y no actuales. Informe: Fede_Day43_Scaling_Trading_Plan_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; infraestructura personal, no recomendación ni regla del modelo de señales.

## 64. Day 44 — Backtesting My Forex Strategy — 7-dic-2026

Fuente: 2AX0Qx054CQ, 1,536 captions, 31:46.00. Aplica el método actual a EUR/USD, separándolo de NQ futures y de una estrategia Forex antigua basada solo en OB HTF. Usa Daily Bias, 4H/1H, 15m/LTF, liquidez/sweep, BOS, FVG/IFVG/retest, CISD opcional, SMT con GBP/USD; considera spread y targets más cercanos. Forex puede ofrecer oportunidades 08:30–09:30 NY y después de 09:30; horario específico por instrumento. Informe: Fede_Day44_Forex_Strategy_Backtest_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; adaptación cross-asset, no mezclar estadísticas ni reglas de ejecución con NQ.

## 65. Day 45 — Ejecución en vivo, pérdida y recap — 7-dic-2026

Fuente: R1bwwyZnets, 1,424 captions, 37:31.76. Reitera 0.5% por trade y máximo diario aproximado 1%; tras dos pérdidas deja de operar. Diferencia una entrada anticipada antes del sweep externo (error evitable) de un trade posterior que considera válido aunque termine en pérdida. Describe mover el stop a BE y una segunda entrada/add-on tras FVG/IFVG, pero la sigla usada y la agregación de riesgo no quedan definidas. Informe: Fede_Day45_Live_Losing_Trade_Recap_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; caso de gestión, no regla universal; scale-in risk aggregation pendiente.


## 66. Day 46 — Cómo abrir tu LLC — 7-dic-2026

Fuente: nvKLZpgIcoc, 2,216 captions, 39:55.68. Tema empresarial/legal sobre LLC de EE. UU., Mercury, costos y experiencia personal de constitución. No aporta señales ni metodología técnica. El ponente hace afirmaciones personales sobre impuestos/residencia y aclara que no es abogado/especialista; no usar como asesoría ni como información actual. Informe: Fede_Day46_LLC_Business_Context_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; NON_TRADING_TOPIC; legal/tax currentness no verificada.

## 67. Day 47 — Top-down análisis — 7-dic-2026

Fuente: IBQs-wdBQ6g, 1,630 captions, 28:48.40. Flujo diario/PDCC/PDH/PDL → 4H/1H estructura y liquidez externa → POI FVG/IFVG/OB → 15m BOS/retest → LTF ejecución. Prefiere SMT alineada con tendencia y cerca de liquidez externa; no bajar a LTF si HTF/MTF no da claridad; aceptar no-trade. Informe: Fede_Day47_Top_Down_Analysis_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; swing/POI visual pendiente; sin promoción 2026.

## 68. Day 48 — Motivation — 7-dic-2026

Fuente: G5vP35AvyEg, 758 captions, 13:30.80. Trabajo sostenido, práctica, backtesting, journal, control emocional y no acelerar el proceso. Reitera no operar por obligación y la lista de noticias rojas CPI/PPI/FOMC/NFP. Recomienda Trading in the Zone y The Psychology of Trading. No añade reglas técnicas. Informe: Fede_Day48_Motivation_Psychology_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; psicología/proceso; no nuevas reglas de entrada.

## 69. Day 49 — Qué hacer con tus ganancias — 7-dic-2026

Fuente: cbaerI3rRi4, 1,130 captions, 20:26.72. Plan personal: crear colchón, escalar prop accounts después de payouts consistentes, desarrollar capital propio y diversificar en real estate/cripto/acciones/negocios. Las proporciones y número de payouts son opiniones personales, no recomendaciones. Conecta con Day43/46, fuera del modelo de señales. Informe: Fede_Day49_Profit_Management_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; business/financial topic; no promoción a reglas técnicas.

## 70. Day 50 — Final — 7-dic-2026

Fuente: eGOv_doBfJc, 942 captions, 15:44.76. Cierre del Bootcamp; recordar objetivos, seguir secuencia, documentar y revisar ejecución antes de agregar conceptos nuevos después de una pérdida. No agrega setup, indicador, riesgo o regla técnica. Informe: Fede_Day50_Final_Course_Closure_Source_Review_v1_2026-12-07.md.

Estado: HISTORICAL_2025_ONLY; COURSE_CLOSURE; metodología nueva: NONE.


## 71. Day 1 — Arranca Ahora — 7-dic-2026

Fuente: CSPhJll-ovE, 2,440 captions, 40:05.20. Introducción al Bootcamp de 50 lecciones, historia y motivación. No añade reglas técnicas. Los porcentajes de rentabilidad/tasa de acierto e ingresos que se mencionan son afirmaciones del ponente sin dataset verificable y no se promueven a evidencia. Informe: Fede_Day01_Intro_Bootcamp_Source_Review_v1_2026-12-07.md.

## 72. Day 2 — Qué es Trading — 7-dic-2026

Fuente: Zelf3dHzQ1w, 2,530 captions, 46:21.20. Introduce trading, day/swing/scalping, Forex, futuros, acciones/índices, cripto, brokers y prop firms. Preferencias personales de Forex/NQ no son recomendaciones universales. Informe: Fede_Day02_What_is_Trading_Source_Review_v1_2026-12-07.md.

## 73. Day 3 — Paciencia — 7-dic-2026

Fuente: KdHIALegod4, 1,344 captions, 20:35.08. Paciencia, no forzar entradas, aceptar días sin trades, esperar setups y no recuperar pérdidas impulsivamente. Sin reglas técnicas nuevas. Informe: Fede_Day03_Patience_Source_Review_v1_2026-12-07.md.

## 74. Day 5 — Metas y objetivos — 7-dic-2026

Fuente: pf5boolEV6U, 1,290 captions, 22:43.60. Recomienda metas de proceso, práctica, backtesting, journal y revisión, no expectativas de ingresos fijos. Sin reglas técnicas nuevas. Informe: Fede_Day05_Goals_Objectives_Source_Review_v1_2026-12-07.md.

## 75. Day 6 — Horarios de mercado — 7-dic-2026

Fuente: RqC0Bwp5yCA, 1,180 captions, 21:04.40. Mapa aproximado NY: Asia 20:00–00:00, Londres 02:00–05:00, NY AM ~08:30–11:00, lunch ~12:00–13:00, NY PM ~13:30–16:00. Para NQ prioriza NY; Forex Londres/NY. Separar 08:30 premarket/noticias de cash open 09:30. Day31/38 especifican la ventana más estrecha 09:30–11:00 para su plan histórico NQ. Horarios generales no incorporan DST/feriados ni pausas de cada contrato. Informe: Fede_Day06_Market_Hours_Source_Review_v1_2026-12-07.md.

## 76. Day 10 — Disciplina — 7-dic-2026

Fuente: dVu83Y4RE0I, 944 captions, 16:55.92. Disciplina como adherencia al plan, control de FOMO, no operar por obligación, aceptar no-trade y revisar ejecución. Sin reglas técnicas nuevas. Informe: Fede_Day10_Discipline_Source_Review_v1_2026-12-07.md.

## 77. Day 15 — Gestión de Riesgo — 7-dic-2026

Fuente: pYtvoK5y_Uk, 960 captions, 17:20.48. Diferencia riesgo por experiencia/instrumento: 0.5% principiantes/futuros, hasta 1% avanzados y 1% en ejemplos Forex; 0.5% como snapshot funded conservador que coincide con Day31/38. Menciona límites de pérdida de prop firms de la época (aprox. 5% futuros/10% Forex), no actuales. Porcentajes 2.5–10% en capital propio son escenarios personales de alto riesgo y quedan fuera de implementación. Informe: Fede_Day15_Risk_Management_Source_Review_v1_2026-12-07.md.

## 78. Day 17 — Stop Loss y Take Profit — revisión consolidada v2 — 7-dic-2026

Fuente: nDY8aNVU0mA, 1,898 captions, 29:18.96. Consolida auditoría v1: stop detrás del swing, vela IFVG o POI que invalida; target en liquidez próxima; BE después de avance/confirmación estructural, no R fijo; parciales opcionales con varios contratos; ajustar tamaño al stop para mantener riesgo monetario constante. No existe R:R universal. Informe v2: Fede_Day17_Stop_Loss_Take_Profit_Source_Review_v2_2026-12-07.md; conserva v1.

## 79. Day 19 — Calcula Riesgo y Tipo de Entradas — 7-dic-2026

Fuente: -FO1uJdtWPU, 794 captions, 13:36.36. Herramientas históricas: Position Sizer Calculator para MT4/MT5 (lotaje Forex) y TradingView Long/Short Position tool (visualización de tamaño/riesgo/R:R). Tamaño deriva de riesgo monetario dividido por pérdida por unidad al stop. MNQ ~2 USD/punto y NQ ~20 USD/punto en ejemplos; verificar especificación de contrato/tick. Contrasta market vs limit; Fede prefiere confirmación y no dejar limit ciega. Parciales con varios contratos son opcionales. Informe: Fede_Day19_Risk_Calculation_Entry_Types_Source_Review_v1_2026-12-07.md.


## 80. Auditoría cruzada de cobertura 1–50 — 7-dic-2026

Se verificó por nombres de archivo que cada una de las 50 lecciones tiene al menos un informe/auditoría individual y que el ZIP de captions contiene 50/50 lecciones. La profundidad de revisión varía: scope review, ASR focalizado, revisión de herramienta, auditoría técnica o caso en vivo. No todos los videos tienen audio humano ni adjudicación visual. Informe: Fede_Bootcamp_50_Lesson_Coverage_Reconciliation_v1_2026-12-07.md.

### Precedencia documental
- Day15: Risk Management Source Review v3 supersede v2/v1 y conserva la tabla por categorías como pendiente de revisión visual.
- Day17: Stop Loss/Take Profit Source Review v2 consolida audit v1.
- Day19: Risk Calculation/Entry Types Source Review v2 corrige valores de punto no atribuibles con certeza a MNQ/NQ y aclara herramientas.
- Day28: recuperación de captions oficial y revisión ASR; cuerpo-vs-mecha definitivo 2026 sigue bloqueado.

### Estados que no deben confundirse
CAPTIONS_AVAILABLE no equivale a ASR_REVIEWED; ASR_REVIEWED no equivale a HUMAN_AUDIO/CHART_VERIFIED; ninguno equivale a IMPLEMENTED. VERIFIED solo cuando fuente primaria 2026, especificación, código y tests coinciden.

Matrices: Source Coverage v24 y Methodology Status v28. No declarar Fede terminado: faltan reconciliación final de reglas con fuente primaria 2026 y auditoría del código/tests.

## 81. Recuperaci?n y primera revisi?n de la playlist IFVG de 27 videos ? 8-dic-2026

Se recuper? la playlist oficial independiente Estrategia IFVG - ICT x SMC (ID PL4hId-DTkHg5crb2xiVOxuaHTcMLbVOx4). Hay 27/27 captions originales es-orig, cero faltantes; todos los VTT pasan verificaci?n de tama?o y SHA-256. La fuente ZIP, manifiesto y CSV de hashes est?n versionados en Fede/Source_Library/IFVG_Playlist_2024/.

Se a?adieron revisiones ASR hist?ricas:
- h5I5_FT42H8 ? Secrets of My IFVG Strategy: bias, liquidity sweep, IFVG, filtro de un ?nico FVG en el camino, selecci?n de temporalidad y cautela con BE prematuro; 2024 only.
- mWTGosTpxeg ? Live Entry With My ICT Strategy x SMC 2024: top-down 1H/15m, POI/FVG, sweep, un ?nico FVG claro, entrada de ejemplo sin esperar otro pullback y seguimiento hacia liquidez; 2024 only.

La matriz de cobertura por video clasifica 10/27 como ASR-reviewed, 5/27 como revisi?n terminol?gica transversal ?nicamente, 1/27 como revisi?n visual/ASR parcial y 11/27 con revisi?n de contenido pendiente. Informe: Fede_IFVG_27_Video_Playlist_Source_Inventory_v1_2026-12-08.md.

No se promovieron reglas 2024/2025 al modelo 2026. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; body-vs-wick sigue sin resolver; Asia sigue bloqueada; B-2026 backtest gate sigue cerrado. No se generaron se?ales, trades ni ?rdenes.

## 82. Modelo de entrada 2024 ? cierre vs mecha y secuencia de entrada (8-dic-2026)

Revisado el video NRzP1nr1Eyg (THE BEST TRADING ENTRY MODEL FOR 2024 - SMC X ICT). Define tres componentes: barrido de liquidez, IFVG alineado con bias y un ?nico FVG claro en el camino al objetivo. La fuente es expl?cita: la invalidaci?n requiere cierre de vela, no solo mecha. La entrada se toma al cierre IFVG, sin exigir el MSS + retest posterior del modelo ICT 2022. El BE del ejemplo se mueve tras cierre m?s all? del swing, no por mero toque.

Esta es evidencia hist?rica 2024; no resuelve el IFVG definitivo 2026. Se registra tambi?n un conflicto de frecuencia entre videos 2024: uno recomienda un A+ diario y este muestra m?ltiples oportunidades. No se impone un l?mite universal.

## 83. Cinco ejemplos A+ IFVG ? filtro temporal y ambig?edad de mecha (8-dic-2026)

Revisado el video 8S2r0eqPt4g. A?ade un filtro hist?rico: el cierre de confirmaci?n debe corresponder a la misma temporalidad del FVG seleccionado; no se debe usar un FVG de 3m y confirmar con un cierre de 1m. Tambi?n documenta targets escalonados y mover BE tras TP1 en un ejemplo.

Los captions parecen contradecirse: en un segmento hablan de cierre de vela; en otros, de mecha que atraviesa/invalida el FVG y forma una zona BPR. Se requiere audio/gr?fico para adjudicarlo. BPR se mantiene separado de IFVG/VPR. No se cambia el gate 2026.

## 84. Tres fuentes de backtesting y aplicaci?n Forex ? 8-dic-2026

Se revisaron _qu5qA13VHE (+80%), 7cpiJbg00J8 (XAU/USD) y yjWubRmC1wo (100%). El primero describe aproximadamente 13 d?as y un sample hablado ambiguo de 10/12 operaciones con dos p?rdidas; el segundo es una demostraci?n de aplicaci?n en oro, no una muestra estad?stica; el tercero planea mayo 1?20 pero termina antes y cuenta seis victorias consecutivas.

Se documentan variantes hist?ricas: preferencia 3m y no mover BE en la variante +80%; riesgo 1% para confluencia completa y 0.5% para parcial, con SMT NQ/ES en la variante 100%; estructura 15m, OB/inducement y discount para XAU/USD. Ninguna cifra de win rate es verificada. Ver FEDE_2024_BACKTEST_CLAIMS_RECONCILIATION_2026-12-08.md.

No hay ledger completo, costos/slippage ni holdout independiente. No se declara rentabilidad. El gate definitivo 2026 sigue cerrado.

## 85. Estrategia simplificada 2024 ? un trade/d?a y no-BE (8-dic-2026)

Revisado kojQ1R-s3nU. Tres pasos: daily bias + liquidity sweep + IFVG. El speaker recomienda una operaci?n diaria para este setup, ventana personal NY 09:30?11, no mover SL a BE y un ?nico FVG claro en el camino. Dice que entra al cierre IFVG sin esperar MSS/retest. Su claim de 100% se limita a los tres d?as mostrados y no es estad?stica validada.

## 86. Nueva estrategia 2024 ? riesgo escalonado y PDH/PDL (8-dic-2026)

Revisado cVXPMoafJmo. El bias se obtiene de estructura diaria y PDH/PDL; distingue wick sweep de desplazamiento por cierre corporal. La entrada base es IFVG en el camino a liquidez; el riesgo descrito es 0.5% inicial y otro 0.5% solo tras BOS + retest FVG + nuevo IFVG. SMT ES/NQ y POI HTF son confluencias. La promoci?n de estos par?metros al modelo 2026 queda pendiente de fuente primaria.

## 87. The Best Day Trading Strategy in 2025 - primary-source ASR review (2026-12-08)

Reviewed video tbkXsppmGcU (15:36, 921 es-orig cues; SHA-256 923c89826d7fcf6fb9175464897e21dc54e4c0078266a375a10b70e14b2ac30e). The source review is FEDE_2025_BEST_DAY_TRADING_STRATEGY_PRIMARY_REVIEW_2026-12-08.md.

The historical model is top-down: daily bias/structure, 4H/1H refinement, liquidity mapping, sweep plus structural follow-through, POI reaction, continuation IFVG and one-clear-FVG path filtering. It selects a cleaner timeframe if lower timeframes show competing FVGs. The 2025 stop preference is below the candle creating the IFVG; the target example is a relevant swing high. A separate alternative discusses direct FVG reaction/retracement when the IFVG route does not offer favorable R:R.

The NY 09:30-11:00 window is used in the worked example, but the speaker later says the model may occur in London, Asia and other sessions. Do not convert the example into a universal session gate. No fixed sizing, BE, daily trade cap or universal R:R is established. The captioned close-beyond-FVG example is not sufficient to resolve the definitive 2026 body-vs-wick rule.

Playlist coverage now: 18/27 ASR-reviewed, 4/27 terminology-only, 1/27 partial visual/ASR, 4/27 pending. No 2026 rule promoted, no code changes, no backtest trades or live orders.

## 88. ICT Turtle Soup Strategy in Spanish - primary-source ASR review (2026-12-08)

Reviewed video wlsa-_ef7vI (19:03, 1,169 es-orig cues; SHA-256 52d99a7d3b79bcfe2060cf645bfd2494e5dc73e9ff5582f90daf0746664cf165). Source review: FEDE_TURTLE_SOUP_STRATEGY_PRIMARY_REVIEW_2026-12-08.md.

Turtle Soup is recorded as a distinct liquidity-reversal model: higher-timeframe bias, external liquidity, internal sweep, reversal evidence and POI reaction. A wick sweep that fails to close/displace beyond a level is described in one example. A sweep inside a POI alone is explicitly not sufficient. Optional confluences include FVG/IFVG, OB, Breaker, SMT, structure break and discount/equilibrium.

Entry variants differ (structure-break confirmation versus reversal candle/IFVG); stops are described beyond a protected swing; targets include the first 15m swing or opposite external liquidity. NY, Asia and London examples are shown. The live profit, R-multiple and added-contract claims are not validation or sizing rules.

Playlist coverage: 19/27 ASR-reviewed, 4/27 terminology-only, 1/27 partial visual/ASR and 3/27 pending. Turtle Soup wick-sweep language is not imported into the definitive 2026 IFVG definition. No code, signals, backtests or live orders changed.

## 89. Revelo Mi Plan De Trading MILLONARIO - historical trading-plan ASR review (2026-12-08)

Reviewed tRmmte23LN4 (11:20, 677 es-orig cues; SHA-256 db1b3826d3a0ac26db2030c679a158c8311c11f6ae11fc9dce00b6c06be8be65). Source review: FEDE_2024_TRADING_PLAN_PRIMARY_REVIEW_2026-12-08.md.

The clip describes a historical process framework: one market/instrument, one session window and one strategy; 30-45 minute premarket preparation; no entry five minutes before the open; daily/weekly journaling; and an A+ continuation process combining daily bias, HTF POI, 15m structure break, liquidity sweep and IFVG.

Risk/management statements include 0.5% per trade, usually one trade/day, optional BE/partials, optional 0.5% + 0.5% scaling and swing/IFVG-candle stop anchors. The daily loss limit conflicts: 1% in one passage and 1.5% later. No value is selected. The speaker says the written plan changed and points to a separate 2025 strategy.

Playlist coverage: 20/27 ASR-reviewed, 4/27 terminology-only, 1/27 partial visual/ASR, 2/27 pending. No 2026 rule promoted; no code, signals, backtests or live orders changed.

## 90. IFVG strategy and Daily Bias source - primary-source ASR review (2026-12-08)

Reviewed Zpa2xO_reMI (15:40, 981 es-orig cues; SHA-256 6f3d5e311e66b9962d5a0953bd096d49e86a2047f54f7af44b764ea75d7f5421). Source review: FEDE_IFVG_DAILY_BIAS_STRATEGY_PRIMARY_REVIEW_2026-12-08.md.

The source adds Daily Bias detail based on external liquidity and previous-day candle-close/displacement context; internal liquidity includes FVGs. It uses NQ/ES SMT, 1H/4H structure, MSS/BOS, Breaker/FVG/OB POIs, discount context and a single-clear-FVG path filter.

Entry routes remain distinct: liquidity sweep + IFVG; MSS/BOS + discount retracement + IFVG; direct high-confluence entry without separate MSS/BOS. NY AM, lunch, PM and London examples are shown. The title's income claim is promotional and not validated.

Playlist coverage: 21/27 ASR-reviewed, 4/27 terminology-only, 1/27 partial visual/ASR and 1/27 pending. No definitive-2026 rule promoted, no code changes, no backtest trades or live orders.

## 91. Funding accounts and trade-copying source - primary-source ASR review (2026-12-08)

Reviewed hZuUgysaoUw (13:01, 745 es-orig cues; SHA-256 599b4327e98c67fe9f10d6415031c3530b34e84e5537f9fe0c3f9acb6f396f34). Source review: FEDE_FUNDING_ACCOUNTS_AND_TRADE_COPYING_PRIMARY_REVIEW_2026-12-08.md.

Classified as funding/account operations, not a new entry methodology. The speaker describes nominal $50k prop accounts, master-to-follower trade copying, Apex Copier + NinjaTrader, evaluation/activation examples, a 5% trailing drawdown, 0.5% risk per trade, 1:2/1:3 R:R and reinvesting withdrawals. Prices, payouts, caps and firm rules are historical claims, not current verified terms. The title's $750k is nominal account capacity, not cash owned/withdrawable.

The 14-day title and seven-day statement are not reconciled. The ten-loss survival claim is oversimplified under trailing drawdown, fees, slippage and commissions. No copier, account, fee or order was created.

Playlist coverage: 22/27 ASR-reviewed, 4/27 terminology-only, 1/27 partial visual/ASR, 0/27 pending. All have at least some documented review; five still need deeper dedicated review. No 2026 methodology gate changed.

## 92. June 2025 two-entry-methods source - full ASR review (2026-12-08)

Reviewed b3J2WrpJVa8 (35:19, 2,053 es-orig cues; VTT SHA-256 223ef9ab5e165dc8ea017a3d738c8581b3a4c5f08c30108fd6d05731525993eb). Source review: FEDE_2025_TWO_ENTRY_METHODS_AND_REBALANCE_PRIMARY_REVIEW_2026-12-08.md. Ten 4K frames were previously hash-verified and cross-checked through 26:18; final 9 minutes are caption-reviewed only; audio is not human-verified.

The source separates Method 1 continuation IFVG (preferred) from Method 2 Rebalance (shorter, riskier, potentially countertrend, requiring clear relevant liquidity sweep + IFVG + nearby unobstructed FVG/imbalance). If neither appears, no trade. Example R:R and BE details are not universal.

Playlist coverage: 23/27 ASR-reviewed, 4/27 terminology-only, 0/27 pending. Four terminology-only sources still need deeper review. F01 remains in_progress; no 2026 gate changed.

## 93. 2022 ICT model comparison and Reject Block - primary-source ASR review (2026-12-08)

Reviewed Fn3ag4ZCtv8 (25:47, 1,361 es-orig cues; SHA-256 bde008dc3533c2265f5d9596eae67158dfdc7cf534dddd61aa56a41825bdeaba). Source review: FEDE_2022_ICT_MODEL_MODIFICATION_REJECT_BLOCK_PRIMARY_REVIEW_2026-12-08.md.

The historical baseline is liquidity sweep + MSS + FVG retracement/continuation. Fede adds IFVG close confirmation and prefers one clear FVG on the path associated with the liquidity-taking move. The source says wick-only penetration respects the FVG; a candle close beyond it invalidates it in this historical example.

Reject Block is used as an Order Block / wick-rejection descriptor (00:19:49-00:20:06), not a standalone interchangeable zone. VPR and BPR remain separate unresolved labels. No 2026 rule promoted; no code, signals, backtests or live orders changed.

## 94. Stop Getting Lost in the Markets - ICT Guide - primary-source ASR review (2026-12-08)

Reviewed jtJpwD6B2G4 (21:09, 1,053 es-orig cues; SHA-256 cc323af1ccc1dfa728551efd53ceda9c26b38bdb61ec2761cc0617ef48c64109). Source review: FEDE_ICT_GUIDE_DAILY_BIAS_VPR_PRIMARY_REVIEW_2026-12-08.md.

The guide develops PDH/PDL Daily Bias: wick-only sweep without close/displacement beyond may point toward opposite liquidity; close/displacement beyond supports continuation. PWH/PWL and swing highs/lows are also external liquidity; FVGs are internal. Swing High/Low is described as a three-candle local pivot.

A 30m FVG close example is labelled VPR, but the acronym is not expanded and full geometry remains unresolved. VPR remains distinct from BPR, Breaker, IFVG and Reject Block. No 2026 rule promoted; no code, signals, backtests or live orders changed.

## 95. The Best Forex Strategy 2024 - SMC x ICT - primary-source ASR review (2026-12-08)

Reviewed KNJv6YVXxOI (13:50, 913 es-orig cues; SHA-256 ba60d17ca534967c31bb5f20ad72abb80717e436803b059b94d7d65ca58e55aa). Source review: FEDE_FOREX_SMC_ICT_STRATEGY_2024_PRIMARY_REVIEW_2026-12-08.md.

The source combines Daily Bias/external liquidity, Daily/4H unmitigated OB/FVG POIs, 5m structure, inducement and lower-timeframe IFVG. Three entry variants are compared: limit at OB (higher R:R/more risk), MSS + retracement, IFVG confirmation (speaker preference). Ping Pong Zone is price moving between unmitigated supply/demand zones; Unicorn Model is Breaker + FVG.

VPR is named but not expanded; BPR is not defined. NYMO/NIMO is ASR-ambiguous. Forex/gold behavior is not assumed to transfer to Nasdaq. No 2026 rule promoted, no code, signals, backtests or live orders changed.

## 96. Early-2024 trading plan source review

IENxxlTLcpU dedicated ASR review: FEDE_EARLY_2024_TRADING_PLAN_PRIMARY_REVIEW_2026-12-08.md. Historical early-2024 evaluation risk 1%/+4%/2%/-2%/0.5%; live risk 1%, max one trade/day; TP1 break-even, approximately 25/25/50 partials. Separate from tRmmte23LN4 risk/partial rules. Forex Factory, journal and pre-entry checklist documented. Liquidity 5m preference with isolated 3m mention; VPR unresolved. 27/27 ASR-reviewed, 0 terminology-only, 0 partial, 0 pending. Audio/visual adjudication remains incomplete. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick remains; Asia remains unresolved; B-2026 backtest remains blocked.

Matrices: Source Coverage v39; Methodology Status v43.

## 97. Definitive 2026 visual evidence reconciliation

Visual source availability corrected: Descript remains audio-only, but the original cached 4K video and five reviewed versioned frames match the retained manifest; 32 frame hashes are now checked by the source-version test. See Fede_IFVG_2026_Visual_Evidence_Reconciliation_v1_2026-12-08.md. The 20-Aug 30s frame suggests a discriminating wick-before-body sequence requiring continuous replay. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick; B-2026 backtest remains blocked.

## 98. M3 IFVG sequence review

M3 20-Aug-2026: 21 samples inspected from four 12s contact sheets and five exact crops; narrow gap drawn retrospectively at 14:55 after rebound candles visible; wick-before-body geometry remains non-dispositive. Position tool at 15:15 (32.25/32.25, R:R 1), 15:16 (32.25/28.25, 1.14), 15:27 (35/34.50, 1.01, displayed -34.50). These are hypothetical adjustments of one chart, not realized trades; 15:27 near-1:1 setting supplements earlier 0.60/0.84 readings. See Fede_IFVG_2026_M3_Sequence_Review_v1_2026-12-08.md and reports/fede_definitive_2026_m3_ifvg_sequence_2026-12-08/manifest.json. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick; B-2026 backtest remains blocked.

## 99. M2 IFVG and break-even sequence review

M2 19-Aug-2026: 27 inspected samples, 5m POI / 1m IFVG; short drawing at/below IFVG lower edge after apparent wick crossing; replay reveals subsequent decline. Intermediate low is marked apart from final target. At 18:20 stop tool is edited to 0.25 points (one tick), not an executed amendment or universal buffer; original risk is 37 points, not post-edit R:R 377. 17:00 poor M1 example does not override explicit 18:24-18:57 one-variable/TP/SL restriction. See Fede_IFVG_2026_M2_Sequence_Review_v1_2026-12-08.md and reports/fede_definitive_2026_m2_ifvg_sequence_2026-12-08/manifest.json. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick; B-2026 backtest remains blocked.

## 100. M1 opening manipulation and IFVG sequence review

M1 17-Aug-2026: 26 inspected samples, broad 30m POI mapped onto 1m opening manipulation example; narration specifies candle-close entry, but exact lower-timeframe gap bounds and first eligible candle unresolved. 19:42 tool TP/SL 48.50/25.25, R:R 1.92; 19:48 34.25/25.25, R:R 1.36 compatible with narrated approximate 1:1.3. Hypothetical drawings, not broker fills. All three models now have sampled example-level reviews, not complete validation. See Fede_IFVG_2026_M1_Sequence_Review_v1_2026-12-08.md and reports/fede_definitive_2026_m1_ifvg_sequence_2026-12-08/manifest.json. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick; B-2026 backtest remains blocked.

## 101. Cross-model reconciliation and missed-opportunity review

Cross-model matrix compares the three sampled examples (74 views). Added review_2026_session_opportunities as an additive manual-only gate distinguishing unresolved/no_entry/missed/available from actual trade consumption; M3 following a missed earlier opportunity is flagged for adjudication, not strict confirmed fallback. Unknown budget or earlier status and bad/unknown day conditions fail closed. No automated chronology or eligibility, no B-2026 integration, historical selector unchanged. See Fede_2026_M1_M2_M3_Reconciliation_v1_2026-12-08.md. F01-07 remains PARTIAL; IFVG definitive unresolved_body_vs_wick.

## 102. VPR/BPR caption reconciliation

27/27 caption tracks scanned: 30 matching cues, five tracks, nine VPR and one BPR rolling-caption groups; no searched expansion text. All five source reviews reconciled. B/V spelling variation can be systematic in Spanish ASR, so recurring VPR spelling is not proof of an independent concept, and adjacent BPR/VPR captions establish neither semantic distinction nor equivalence. Preserve literal labels; no detector or 2026 authorization. See reports/fede_vpr_bpr_caption_inventory_2026-12-08.json. Earlier source-scan absence and assertions of distinct concepts are superseded; no independent audio or chart confirmation.

## 103. FVG/POI selection sensitivity

POI/FVG sensitivity: 65 existing causal path rows, 13 event/target cases (seven proxy variants, six unique sweeps). Count definition changes candidate TF set in 12/13 cases; same-trigger-TF single-gap count 2/10/3 for geometric/untouched/not-fully-filled. Historical same-timeframe confirmation is distinct from HTF POI plus LTF entry; 10/13 cases need new confirmation review for alternative TFs. No ranking, source-rule promotion, signal or backtest. See Fede_FVG_POI_Selection_Sensitivity_v1_2026-12-08.md. F01-03/F01-07 remain PARTIAL.

## 104. Causal liquidity hierarchy inventory

Causal liquidity inventory joins existing prior-day/week target, MNQ Daily FVG and 15m/1H/4H confirmed pivot snapshots for six primary events; 5/6 Daily zones ahead, 4/6 positive overlap with proxy path, 5/6 HTF directional points strictly before proxy, 1/6 previously touched proxy. Preserve all same-price reference provenance. Lifecycle, untaken status of HTF pivots, external/protected range and target selection unresolved. No OHLC recomputation or automatic ranking. See Fede_Liquidity_Hierarchy_Inventory_v1_2026-12-08.md. F01-01/F01-02/F01-06 PARTIAL.

## 105. Frozen swing confirmation reconciliation

Frozen swing reconciliation: 151 existing rows -> 116 event-variant/pivot references across seven variants/six sweeps; 35 shared widths with distinct confirmation times, zero observed transition disagreements, 15 changes after freeze. Historical Protected High and Low remain non-symmetric examples; SMT expiry separate. No OHLC recomputation, causal/protected swing selection, structure labels or execution. See Fede_Swing_Confirmation_Reconciliation_v1_2026-12-08.md. F01-01/F01-04 PARTIAL.

## 106. CISD anchor sensitivity and chronology

CISD anchor sensitivity: 56 existing observations across 14 event/TF groups, seven variants/six sweeps; last close vs next open differ 12/13 available groups; eight groups differ in first postfreeze close presence/time. 12 first closes by freeze; postfreeze 12 same reclaim availability, 21 after, 22 absent, one unavailable. Same timestamp does not establish intrabar order; no fresh CISD or causal linkage inferred. No canonical anchor/expiry or 2026 promotion. See Fede_CISD_Anchor_Sensitivity_v1_2026-12-08.md.

## 107. Risk and execution cost reconciliation

Management reconciliation separates the two historical 2024 plans, 2025 Day15/17/19/31/38 and definitive 2026. Fixed exact contract budget floor (old epsilon could oversize); preserve decimal inputs. Fixed next-date manual BE trigger validation. Added separate cost-arithmetic review of nominal entry stop vs theoretical cost-covering reference, no stop amendment. 62 focused tests passed. SL/TP/BE/partials source geometry and 2026 sizing base remain unresolved; no historical replay or B-2026 promotion. See Fede_Management_Cost_Contract_Reconciliation_v1_2026-12-08.md.

## 108. Asia evening window visual resolution

Source visual correction: existing 07:47 and 08:30 primary frames directly inspected; 08:30 explicitly shows 20:00-21:30 ASIA and 09:30-11:00 NY AM in New York time. AM/PM source ambiguity RESOLVED. Legacy 08:00-09:30 morning labels not source Asia; 167/423 execution rows, 1/7 priority variants, 132/264 context rows affected (overlapping tables). Added source-scoped schedule, preparation and DST tests, hash-verified impact report. Legacy gate unchanged and evening pipeline/data/trading-date migration pending; no relabeling, signal or replay. Historical Daily Bias not promoted. See Fede_2026_Asia_PM_Visual_Resolution_v1_2026-12-08.md. 77 focused tests passed.

## 109. Asia PM coverage and HTF availability

Asia PM raw timestamp coverage verified: 132/132 observed dates (May26-Nov25) each MNQ/NQ/ES, all 15 prep and 90 operation minutes; no duplicates. 15m at opening complete 132 each, 1H MNQ/NQ 132 and ES 125, current-session 4H unavailable at 20:00, prior observed 10-14 4H candidate complete 128 each. Offline coverage only; observed date convention is not exchange calendar validation. No raw prices published, no trend/target/entry promotion. See Fede_Asia_PM_Coverage_and_HTF_Availability_v1_2026-12-08.md.

## 110. Asia PM liquidity and IFVG inventory

Asia PM separate MNQ geometry inventory from original 1m data: 132 contiguous 18:00-21:30 prefixes, 128 full previous observed references, 520 named levels; 152 in-window first reclaims / 151 distinct directional clocks, 1,174 pairs / 1,065 distinct inversions, 35 same-availability pairs. Historical strict-close proxy only. No weekly/swing/SMT/POI/target or execution adjudication; detailed prices remain Git-ignored locally. See Fede_Asia_PM_Liquidity_IFVG_Inventory_v1_2026-12-08.md.

## 111. Asia PM cross-market SMT inventory

Asia PM fixed-reference SMT sensitivity: 152 MNQ reclaim references and 1,174 IFVG associations, NQ/ES one-sided at 74 reclaims and 360 associations; nine reclaim references unavailable, 73 associations unavailable. 125/132 common contiguous prefixes, 121 full prior sessions in common; offline cohort filter. Compare own-market corresponding levels at causal cutoffs, no future breach promotion. MNQ/NQ not independent. No swing matching, direction, expiry or source confirmation. Detailed data local only. See Fede_Asia_PM_SMT_Cross_Market_Inventory_v1_2026-12-08.md.

## 112. Asia PM causal swing SMT sensitivity

Asia PM causal swing SMT sensitivity: 9 TF/width configurations, 1174 associations; 1028 with same-side prior one-sided observation in any config, 0 all configs, 15 same-only anywhere/no prior, 73 none observed, 58 unavailable. 125 complete prefixes. No prior-session pivot carryover; 15m width5 sparse context. No source matching, expiry, directional or execution promotion; local details only. See Fede_Asia_PM_SMT_Causal_Swing_Sensitivity_v1_2026-12-08.md.

## 113. Asia PM causal POI and target geometry

Asia PM POI/target geometry: 1174 associations, 527 preexisting directional POI intersections (519 5m, 163 15m, 0 60m), 14 first touches during event, 0 first-touch+decision-close beyond near edge under engineering definition. 3435 grouped target-price/association references, 3066 unreached, all associations have at least one unreached reference. Single path gap on IFVG TF 144/661/592 for geometry/untouched/far-edge-not-reached. No prior-session FVGs, ranking, visual adjudication or execution; local details only. See Fede_Asia_PM_POI_Target_Inventory_v1_2026-12-08.md.

## 114. Asia PM prior-session HTF inventory

Asia PM prior HTF: 1174 associations; 1006 prior POI contacts, 215 first observed contacts, 196 first contact plus close beyond near edge, 504 with far edge not previously observed reached. 31 Daily geometries in full sample. 1153 directional prior target associations, 1114 with unreached observed target; 5229 grouped prices, 3017 unreached. Strict full-session/weekly proxies, no calendar or missing-history validation. Previous session intraday zones plus available Daily geometry; no source adjudication, target selection or execution. 17 focused tests passed. See Fede_Asia_PM_Prior_HTF_Inventory_v1_2026-12-08.md.

## 115. Asia PM exact evidence consolidation

Asia PM consolidated five local inventories by exact association identity: 1174 associations, 1065 inversions, 150 paired sweep clocks, 21 tied earliest groups. 1071 current/prior POI contacts; 7694 merged target price associations, 5189 observed unreached, 970 shared and seven reach disagreements, 2130 prior-only without path. 940 descriptive POI+target+prior swing overlaps, 318 also fixed and 260 alternative path subset. No source promotion; all M1/M2/M3 unresolved, no execution. 15 focused tests pass. See Fede_Asia_PM_Evidence_Consolidation_v1_2026-12-08.md.

## 116. Asia PM chronological scenario review universe

Asia PM independent scenario review universe: 2573 historical strict-close inversions in 132 dates, 1065 archived linked and 1508 unlinked, all 1174 prior associations recovered. 2135 decision batches, 353 multi-candidate, seven mixed directions; 887 unlinked without post-open fixed-range breach at decision. No NY timing transplant or model classification by geometry/absence; all model and session annotations unresolved. 23 focused tests passed. See Fede_Asia_PM_Scenario_Review_Universe_v1_2026-12-08.md.

## 117. Asia PM unfiltered common context

Asia PM common context for all 2573 distinct inversions; 1508 unlinked, 770 frozen-reference reclaims, 1370 POI contacts, 987 prior swing observations, 1486 observed-unreached targets; 699 reclaim+POI+target, 513 also prior swing. 1065 linked compared on identical definitions. Formation-to-decision scope differs from old sweep anchor, no source promotion or path audit. 14 focused tests passed. See Fede_Asia_PM_Unfiltered_Context_v1_2026-12-08.md.

## 118. Asia PM expansion/pullback structure sensitivity

Asia PM 2573 inversion structure sensitivity, six 1m/5m/15m width1/2 configs; 675 aligned, 533 opposed, 92 both, 1457 neither; 296 aligned post-confirmation 1m close, 259 same-TF close, 606 aligned+POI+observed-unreached target. Prior single-session 4H insufficient 2493/unavailable 80. Ambiguous same-bar pivots rejected including selection boundary; no source or scenario promotion. 23 focused tests passed. See Fede_Asia_PM_Expansion_Pullback_Structure_v1_2026-12-08.md.

## 119. Asia PM multi-session HTF sensitivity

Asia PM multi-session HTF: up to ten prior observed full sessions, 92/132 dates at full depth. 2283/2573 sufficient 4H in some config, 1213 aligned, 1147 opposed, 319 both; width1 boundary policy differs 991 (57 opposed), width2 differs 2034. No cross-gap continuous-clock claim, no calendar or chart alignment certification, no source direction or execution promotion. See Fede_Asia_PM_Multisession_HTF_v1_2026-12-08.md.

## 120. Asia PM expanded target-path sensitivity

Asia PM expanded path: all 2573 inversions, 14819 archived price/inversion targets, 9860 observed-unreached, 9728 paired with prior full session. 1/2/3/5/15m paths, three lifecycle definitions, same-TF counts change 9190/4454/5348 under extended history. No visual clarity, target/timeframe selection, source rule promotion or execution. 15 targeted tests passed. See Fede_Asia_PM_Expanded_Target_Path_v1_2026-12-08.md.


121. Asia PM source-scoped adjudication: 2,573 chronological templates / 14 null review fields each; exact five-inventory join; every post-confirmation same-TF single FVG is another zone (trigger excluded by construction); HTF conflict 1,771, both structure and HTF conflict 65; no models or trades adjudicated. 19 targeted tests passed. Next: causal trigger-inclusive pre-inversion path sensitivity.

## 122. Asia PM pre-inversion trigger path

Asia PM pre-inversion trigger path: 2573 identities; independent frozen target snapshots at formation/candle start/last minute. Full-zone geometric unique trigger on current prefix 123/86/41 inversions, extended 15/18/4; lifecycle sensitivities preserved. Future inversion conditions cohort, decision reach retrospective only. No source rule or execution promotion. See Fede_Asia_PM_Preinversion_Trigger_Path_v1_2026-12-08.md.

## 123. Definitive source example path crosscheck

Definitive 2026 source example path crosscheck: 5 new full-frame observations; approximate close-y alignment NQ/MNQ vs ES on M1 and M2. M1 09:32 two historical bullish FVG inversions in bounded NQ/MNQ sample, one after illustrative 09:29 leg restriction; M2 09:44 formation, 09:45 wick, 09:46 strict close with marked rectangle compatible. Exact feed, selected M1 FVG, path anchor and universal 2026 rule unresolved. No execution promotion. See Fede_2026_Source_Example_Path_Crosscheck_v1_2026-12-08.md.

## 124. Asia PM causal local-leg path sensitivity

Asia PM causal local-leg sensitivity: 2573 inversions, eight anchors at formation and inversion candle start. Any full-trigger geometric unique 1697/732; last 1m width1 low before M1 excludes both historical triplets, width2 unavailable in bounded sample; M2 both widths retain single inversion. No source leg adjudicated, no signals or trades. See Fede_Asia_PM_Causal_Local_Leg_Path_v1_2026-12-08.md.

## 125. Asia PM delivery origin and CISD sensitivity

Asia PM delivery-origin sensitivity: 2573 inversions; full trigger unique geometric run vs preceding candle 1227/1758 at formation, 309/442 at inversion start. Four CISD levels, next open vs last close differs 574/1499; different confirmation states 2491/1469. Bounded MNQ M1 retains 0/1, M2 1/1 same-close triplets. No source-selected origin or mandatory CISD, no signals/backtest. See Fede_Asia_PM_Delivery_Origin_CISD_Sensitivity_v1_2026-12-08.md.

## 126. Asia PM delivery chronology and closure queue

Asia PM delivery chronology: 2573 inversions; 2348 run-to-decision POI contacts, 2193 strictly before formation, 654 with additional preformation-only zone contact; 1574 both recovery/contact strictly before decision, 818 ordered recovery/contact/prior CISD-level proxy close. No source selection; closure ledger separates source-supported boundaries from blockers. See Fede_Asia_PM_Delivery_Chronology_and_Closure_v1_2026-12-08.md.

## 127. M2 source POI and target identity

M2 original case 2026-08-19: approximate target 07:45 5m low, intermediate 09:42 1m low; known 07:55/08:00 and 09:44/09:45; later hit bars 09:49/09:48. 5m POI compatible with 09:40 bearish gap available 09:45, simultaneous 1m FVG formation; first subsequent contact 09:45 bar, strict inversion 09:46 available 09:47. Lower POI edge differs ~3 points in 1m views; tool target ~3.1 below line. 8 targeted tests pass; no exact source rule or execution promotion. See Fede_2026_M2_POI_Target_Identity_Review_v1_2026-12-08.md.

## 128. M1 source POI and target identity

M1 original case 2026-08-17: 30m bearish POI compatible with 08:30 gap available 09:00, contact 09:30 and close below 09:31; target 08:49 1m low, known 08:51/52, later hit 09:38. Illustrative highs 09:10/09:27 first breached 09:25/09:30, not source-selected; two same-close inversions. Tool entry ~19.28 above strict close and target ~3.78 below line. Six focused tests passed; no definitive selection or execution. See Fede_2026_M1_POI_Target_Identity_Review_v1_2026-12-08.md.

## 129. M3 source POI and target identity

M3 original case 2026-08-20: compatible 5m bullish POI 08:50 available 08:55, contact 09:53; 09:20 low breached 09:52 with 1m close below, recovered 09:53, completed 5m closes stay above; upper reference 09:48 high confirmed width1 09:50, width2 not confirmed, later hit 09:55. 30s trigger shown but no verified subminute OHLC; no 1m substitution. Eight focused tests passed. See Fede_2026_M3_POI_Target_Identity_Review_v1_2026-12-08.md.

## 130. Subminute coverage and model constraints

Subminute coverage: 519825 actual 10s bars -> 173207 complete 30s, 105 partial discarded; 82370/85102 common minutes mapped OHLCV. Asia 62 complete operating windows, 55 full prefixes, 1082/2573 inversion prefixes with 30s, 942 fully reconciled. Tick sample only Nov9 UTC; no Aug original examples. Cross-model constraints consolidated without selecting rules; ten targeted tests. See Fede_2026_Subminute_Coverage_and_Model_Constraints_v1_2026-12-08.md.

## 131. Model decision and abstention contract

Manual decision/abstention contract: source clock and precedence, explicit timestamped evidence, shared/model-specific review conditions, coverage assertion, session/day status, conservative missed/multiple-opportunity blockers. All 2573 archived null-manual packets remain abstain_or_review; no automatic model labels or execution. 21 focused tests passed. See Fede_2026_Model_Decision_Abstention_Contract_v1_2026-12-08.md.

## 132. Source case review matrix

Source case review matrix: 23 fields across M1/M2/M3; 8 example supported, 9 approximate local matches, 6 unresolved. All 23 actual decision-time assertions null; three cases abstain_or_review. M2 source mentions poor prior M1 trade: possible session budget conflict, no verified fill or earlier opportunity status. Missing 30m POI research coverage identified; original 30s M3 data still unavailable. See Fede_2026_Source_Case_Review_Matrix_v1_2026-12-08.md.

## 133. Asia PM 30m POI coverage

30m POI coverage supplement: 2573 inversions, 1191 with same-direction run contact (1933 associations), 1104 postformation, 6/10 new run/postformation coverage, 26 separate late-formed contacts. Current/prior completed 30m buckets; no source selection or execution. See Fede_Asia_PM_30m_POI_Coverage_v1_2026-12-08.md.

## 134. Asia PM 1m target and intermediate references

1m target supplement: 2573 inversions, 2490 with unreached 1m prices, 2281 with new unreached price refs; merged coverage 2551->2571, 104 same-price disagreements preserved. 2456 with distinct intermediate/final pairs (45794 price pairs). No source selection or BE authorization. See Fede_Asia_PM_1m_Target_and_Intermediate_References_v1_2026-12-08.md.

## 135. Management event review and BE chronology

Management event review: separates observed touch, discretionary move, request, acknowledgement and exit, with causal clocks and supplied fee/fill arithmetic. M2 market clocks 09:49/09:50 availability; actual event slots null. 54 focused tests passed. No source stop destination, partial schedule or execution authorization. See Fede_2026_Management_Event_Review_v1_2026-12-08.md.

## 136. Day17/19 execution tool coverage

Day17/19 execution tool coverage: manual structural SL/TP geometry for swing/IFVG creator/POI, explicit buffer; supplied market/limit full entry and partial exits with exact fee allocation. Eight coverage rows; 60 focused tests passed. Historical source versions preserved; selection, Forex sizing/tool identity, partial entry, multiple amendments and protective quantity synchronization unresolved. No B-2026 promotion. See Fede_Day17_19_Execution_Tool_Coverage_v1_2026-12-09.md.

## 137. Reconciliaci?n maestra y regresi?n completa

Reconciliaci?n maestra vigente v45 y fuentes v41: 50 informes individuales, 27/27 revisiones ASR de playlist, horario Asia PM confirmado; 28 categor?as con estados separados de fuente, herramienta e integraci?n. Regresi?n del c?digo en 54d686953c8d5adc3cd85dfd832e7b61f20be043: 1650 pruebas ra?z (253 m?dulos) y 151 pruebas v14 (4 m?dulos), 1801 ?nicas aprobadas, 0 fallos, 0 errores, 0 omitidas. Un lote agot? 150 s; los 15 m?dulos se repitieron individualmente y aprobaron. Sin doble conteo. Entorno .venv existente; no nueva restauraci?n independiente. Se excluyen copias hist?ricas y duplicadas, no m?dulos activos. Reporte: reports/fede_full_regression_2026-12-09.json. B-2026 sigue bloqueado; no nuevas se?ales/backtests. Fabio pausado.

## 138. M2 IFVG annotation chronology correction

M2 IFVG annotation chronology correction: 10 newly inspected samples, IFVG label visible 17:43, first sampled short tool 17:50/51 while body remains above edge, later visible body beyond 17:52. Supersedes inference tool followed body close; neither wick acceptance nor universal body-close confirmed. 23 focused tests passed; gates unchanged. See Fede_2026_M2_IFVG_Annotation_Sequence_v1_2026-12-09.md.

## 139. Day28 historical IFVG primary visual reconciliation

Day28 original 1080p video recovered; 16 inspected samples. Written historical close-beyond definition visible at 02:44/49; March12 15m wick beyond far edge with body inside marked zone (6 readings, one event). Caption referent/audio unresolved; no universal tolerance or rule transfer to 2026. Historical full human-verification and 2026 gate unchanged. 20 focused existing tests passed. See Fede_Day28_IFVG_Primary_Visual_Reconciliation_v2_2026-12-09.md.

## 140. Day28 pre-sweep path primary visual review

Day28 primary path review: 17 sampled frames, March13 short example one marked gap before upper sweep; March12 3m rejection with two zones before lower sweep, retained rectangles in 5m not proof of native gaps or accepted alternative. Supports prior-leg vs post-entry path distinction already identified section 121. Exact origin, one-or-two caption/audio, lifecycle and selection pending. 20 existing focused tests passed; no source promotion. See Fede_Day28_Pre_Sweep_Path_Primary_Visual_Review_v1_2026-12-09.md.

## 141. Day28 pre-sweep structural review contract

Historical Day28 pre-sweep structural review contract: manually selected origin, swept level, exact trigger, full pre-sweep triplets, separate sweep-bar/post-sweep formations, separate target roles, causal cutoff and clarity. Eight new tests, 28 focused tests passed. Both original source case assertions remain null. Conservative engineering conventions only; no B-2026 integration. See Fede_Day28_Pre_Sweep_Structural_Review_Contract_v1_2026-12-09.md.

## 142. M1 swing identity and approach boundaries

M1 swing identity review: 4 new frames and 6 rechecked. 09:27 cursor vicinity supports candidate not explicit selection; 09:10 first breach 09:25, 09:27 first breach 09:30, 09:30 extreme first breach 09:31 without confirmed high pivot. Historical 09:26/31 gap formations before/after/on candidate first breaches; strict pre-sweep-only convention cannot be transferred as source rule. 16 focused tests passed (2 new). See Fede_2026_M1_Swing_Identity_and_Approach_Boundaries_v1_2026-12-09.md.

## 143. Day13 liquidity sweep primary visual reconciliation

Day13 primary visual reconciliation: recovered original 1080p video; 14 inspected samples (12 usable, 2 transitions). Written wick definition and broader caption discussion distinguished; marked 4h MSS wick before body break, Feb20-21 15m body beyond and 1h wick beyond, inducement/POI relational evidence. Exact timeframe mapping and audio unresolved; existing reclaim proxy not universal. 26 existing focused tests passed. No detector changes or 2026 promotion. See Fede_Day13_Liquidity_Sweep_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## 144. Day09 structural breaks primary visual reconciliation

Day09 primary visual reconciliation: 13 samples; written close criterion and conflicting BOS terminology distinguished from continuation/MSS drawing. February 4H wick-before-close MSS visually compatible with Day13 (not independent). Creator-low role supported by ASR, internal/external schematic and unusual-displacement exception documented; exact selection and thresholds unresolved. 30 existing focused tests passed. No detector change or 2026 promotion. See Fede_Day09_Structure_Breaks_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## 145. Integrated historical structural review contract

Historical Day09/13/28 integrated structural review: selected creator/extreme geometry, frozen external range, internal reference, strict penetration/close, manual displacement, existing pre-sweep IFVG review and comparison of availability clocks. Nine new tests; 58 focused tests passed. Source labels/actual case assertions null, no internal promotion or verified common feed; B-2026 unchanged. See Fede_Day09_13_28_Integrated_Structural_Review_v1_2026-12-09.md.

## 146. Day26 SMT and protected-high primary visual reconciliation

Day26 primary visual reconciliation: original 1080p recovered, 17 inspected samples (16 usable). MNQ/MES micro families visible; Feb21 MNQ 3m protected-high context, two SMT endpoints, local break, second POI and target crossed. Feb21 MNQ vs March7 MES at 17:15/20 explicitly unsynchronized viewport/TF. Objective expiry supported by ASR plus visible target crossing; protected-swing lifecycle, exact endpoint and pairing still unresolved. 53 focused tests passed; no detector change or 2026 promotion. See Fede_Day26_SMT_Protected_High_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## 147. Day26 selected SMT lifecycle review

Historical Day26 SMT lifecycle contract: aligned selected cross-index references; prior penetration guard; separate first/second penetration, objective-touch candidate, protected reference penetration/close and comparison objective. Same-clock ordering unresolved. Nine new tests; 48 focused tests passed. Original source case and protected lifecycle remain unadjudicated; no execution integration. See Fede_Day26_SMT_Lifecycle_Review_Contract_v1_2026-12-09.md.

## 148. July checklist Protected Low and journal-tool reconciliation

July checklist protected-low visual reconciliation: 21 nominal samples, positive July3 1m sweep and 5m marked POI; negative July11 hypothetical buy rejection during short context, not independent long trade. Four written checklist items vs five with DOL in July11; SMT management context. TradePath journal UI directly visible, DOCUMENTED_ONLY, exact integration unverified. Protection timing/symmetry/lifecycle unresolved; H264 seek warnings/no exact PTS. 39 existing focused tests passed. See Fede_2025_Checklist_Protected_Low_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## 149. Historical journal and checklist reconciliation

Historical journal/TradePath coverage: eight observed functions audited; local MNQ day/trade record validation, no-trade reason, separate ideal trade, exact supplied fill accounting and final net R only for fully closed position with supplied risk. Versioned protected-low/DOL addendum preserves six pending cases. Seven new tests; 35 focused tests passed. Persistence/UI/vendor integration and other instruments pending; no source promotion. See Fede_Historical_Journal_and_Checklist_Review_v1_2026-12-09.md.

## 150. Local journal SQLite persistence

SQLite local journal persistence v1: validated inputs and review snapshots, append-only revisions, explicit reasons, optimistic conflict checks, reserved trade IDs, atomic rollback, history and integrity checks. Nine new tests; 29 focused tests passed. Two initial test cleanup errors corrected via explicit closure of auxiliary connections. No actual journal DB created; default path ignored. UI, account namespaces, migration, encryption/backup and source fidelity pending; no B-2026 promotion. See Fede_Local_Journal_Persistence_v1_2026-12-09.md.

## 151. Offline journal interface v1

Offline Tk journal UI v1: four tabs, day/context form, technical JSON supplied MNQ trades, preview, explicit save, correction reason/history and listing. Six new tests; 35 focused passed; separate native Windows Tk9 smoke passed on temporary synthetic data, hidden root. Fixed initial syntax and absent-vs-null roundtrip. No actual DB created, visual layout not human-reviewed; guided fill form, backup, source fidelity pending. See Fede_Local_Journal_Offline_Interface_v1_2026-12-09.md.

## 152. Day33 original journal visual reconciliation

Day33 original Notion journal recovered at 720p after 1080p HTTP403, 12 sampled frames. 17 visible properties mapped (6 covered/11 partial), calendar pending. March10 no-trade A+/RRR and March12 loss A+/RRR prove separation from realized R; March13 IFVG tag conflicts with correction mentioning absent IFVG/CISD, trigger unresolved. 35 existing focused tests passed. No schema change or source promotion. See Fede_Day33_Journal_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## 153. Day33 independent opportunity review

Day33 independent opportunity review: source/simulation/personal origin, reported disposition, field evidence clocks, grade, reported vs planned RRR, risk percent, time, typed chart refs and ideal/trigger review. No actual fill or P&L inference. Four documentary source summaries remain unadjudicated. Nine new tests; 44 focused passed. SQLite/UI v1 unchanged; persistence pending. See Fede_Day33_Independent_Opportunity_Review_v1_2026-12-09.md.

## 154. Day32 DOL primary visual reconciliation

Day32 DOL review: 14 sampled frames supplement earlier 20-frame review. Original written daily IRL/ERL and intraday subset, local Jan14 nearby target drawing, Feb daily expectation even without full high reach; nine-item historical A+ overlay visually corroborated. Daily/context and local targets separate; exact selection, ranking, audio and OHLC mapping unresolved. 24 existing focused tests passed. No 2026 promotion. See Fede_Day32_DOL_Primary_Visual_Reconciliation_v1_2026-12-09.md.

## 155. Contextual DOL and local objective review contract

Contextual objective review: separate manual DOL point/zone, intermediate and final point roles, identities, formation/availability/selection clocks, late-evidence flags, directional thresholds vs OHLC overlap, completeness and local geometry. Ten new tests; 34 focused tests passed. No target rank or mandatory DOL, five source-case assertions null, no 2026 execution promotion. See Fede_Contextual_Objective_Review_Contract_v1_2026-12-09.md.

## 156. Day22 PDCC and DOL replay identity reconciliation

Day22 PDCC/DOL replay review: 20 additional samples supplement 26 prior. Feb10 21415 and Feb4 21240.75 levels retained before advance; Feb12 penetrates Feb11 21669.50, not earlier lows; Feb11 annotation first observed after advance/rewind. Exact ex-ante target unresolved. March optional PDH sweep example visually supported; PDCC component not full bias. 57 existing focused tests passed. No detector changes or 2026 promotion. See Fede_Day22_PDCC_DOL_Replay_Identity_Reconciliation_v1_2026-12-09.md.

## 157. Definitive 2026 target drawing and role reconciliation

Definitive 2026 target drawing reconciliation: 12 reused samples, seven drawing states. M1 target changes from beyond to before marked low; M2 distances revised and separate intermediate visible; M3 native 30s drawing revised relative to upper line, narration aims at unreached POI/FVG. Local touch availability 09:39 M1, 09:49 intermediate/09:50 final M2, 09:56 M3 upper. No exact decision selections, daily DOL, orders or fills inferred. Four new tests; 27 focused passed. See Fede_2026_Target_Drawing_Role_Reconciliation_v1_2026-12-09.md.

## 158. M3 destination POI review

M3 destination POI review: 955-minute session and nested 115-minute morning prefixes, NQ 16/MNQ 14 unreached-ahead TF identities vs 3 each in morning. Unique containing candidate bearish 3m available 09:51 at 09:48 local high in both, source identity null. Separate manual reaction/destination roles and completed reach/overlap clocks. Seven new tests; 28 focused passed. No 30s synthesis, raw prices, ranking or 2026 promotion. See Fede_2026_M3_Destination_POI_Review_v1_2026-12-09.md.

## 159. M3 destination visual annotation reconciliation

M3 destination visual reconciliation: 18 new cached-video samples reveal actual 30s?3m?1m?30s transition, 3m line moved near candidate lower edge (MNQ estimated +0.137pt, max fit residual 0.95px). 09:48 minute high equals candidate lower edge in both local Nasdaq datasets; first overlap known 09:56, far edge not observed through 10:05. Retrospective annotation, no ex-ante selection or mandatory 3m rule. Three new tests; 26 focused passed. See Fede_2026_M3_Destination_Visual_Reconciliation_v1_2026-12-09.md.

## 160. Consolidated methodology blocker queue

v46 reconciles sections 138-159 with 28-category matrix: 18 partial, 5 manual review, 1 source clock, 1 blocked source, 2 blocked integration, 1 documented only. Journal coverage now partial (not full parity). P0/P1/P2 closure evidence separated. Archived 2573 cases and original decision assertions unchanged; last full regression tied to original tested commit. Documentation checks only, no new tests or backtests. See Fede_Methodology_Status_Matrix_v46_2026-12-09.md.

## 161-166. Precedence, opportunity ledger and session budget integration

Sections 161-166 integrated: source/engineering precedence reconciliation, chronological opportunity ledger, declared execution budget including unidentified model, adapter, timestamped provenance, exact transfer and AST compatibility checks. Six tested modules/test files; 78 real repository focused tests passed (7 suites, 0 failures/errors/skips). Original 2573 archived abstain_or_review and zero source decision-time assertions unchanged. Existing contract unchanged; no full regression or backtest. See Fede_2026_Opportunity_Ledger_and_Budget_Integration_v1_2026-12-09.md.

## 167. Source-case opportunity ledger review

Section 167: all 3 documentary cases reviewed via integrated ledger/budget adapter; archived direct comparator reproduced exactly. Zero events/coverage assertions or source decisions added; 3 abstain_or_review, 0 ready. Explicit closure requirements and documentary evidence kept separate. 13 focused tests passed (4 new); original 2573 cohort unchanged. See Fede_2026_Source_Case_Ledger_Review_v1_2026-12-09.md.

## 168. Local opportunity persistence

Section 168: separate Day33 OpportunityStore SQLite v1 with application identity, required origin namespace, immutable date/session per origin ID, append-only revisions, evidence validation and original event offset. Existing supplied-fill DB unchanged. 27 focused tests passed (9 new), synthetic temp DB only. No auto import, P&L, causal ledger bridge, backup or UI. See Fede_Local_Opportunity_Store_v1_2026-12-09.md.

## 169. Offline opportunity journal interface

Section 169: offline Tk opportunity UI, 4 tabs and 18 evidence-stamped properties, explicit origin filter, validated preview and confirmed revisions. 31 focused tests passed (7 new) and hidden native Tk9.0 smoke passed. No actual user DB created, human layout verification, backup or guided chart upload. Existing supplied-fill journal unchanged. See Fede_Local_Opportunity_Offline_Interface_v1_2026-12-09.md.

## 170. Local journal backup, export and restore

Section 170: local single-store SQLite backup/verify/restore, exact checked histories, explicit origin-scoped JSON export, non-overwriting restore including sidecar guard. 28 focused tests passed (10 new), synthetic temporary DBs only. No user DB, encryption, off-device copy, scheduling, GUI or full regression. See Fede_Local_Journal_Backup_Export_Restore_v1_2026-12-09.md.

## 171. Local chart assets

Section 171: local scoped content-addressed PNG store, exact bytes, SHA256, structural validation, no overwrite of corrupted asset. 14 focused tests passed (5 new). No real user assets, UI, pixel-decoding verification or chart backups yet. Existing DBs untouched. See Fede_Local_Chart_Assets_v1_2026-12-09.md.

## 172. Local chart journal interface

Section 172: optional native PNG chart menus in both existing journal editors, before/after, five timeframe groups and ideal references, explicit scoped attach, decoder preview and evidence reset. 23 focused tests passed (5 new); native Tk9.0 hidden smoke passed for both editors. Existing DBs and original UI modules unchanged; no user assets, human layout review or asset backup yet. See Fede_Local_Chart_Journal_Interface_v1_2026-12-09.md.

## 173. Journal chart bundle

Section 173: verified single-store SQLite + all revision-linked PNG bundle, strict scope/hash/membership checks, external references text only, orphan assets untouched, restore new directory. 26 focused tests passed (11 new); synthetic only. No encryption, scheduled or off-device copy. Existing stores unchanged. See Fede_Local_Journal_Chart_Bundle_v1_2026-12-09.md.

## 174. Historical journal source parity review

Section 174: bounded Day33/TradePath journal parity review, 17 visible properties (15 represented, 2 partial), 9 workflows (4 represented, 3 partial, 2 missing), 8 historical TradePath functions (4 represented, 4 partial). 31 focused tests passed (4 new); exact vendor parity unverified. Calendar and recurring-error review remain source-supported gaps. No new media, user records, execution or backtest. See Fede_Journal_Source_Parity_Review_v1_2026-12-09.md.

## 175. Local opportunity calendar

Section 175: historical opportunity calendar with explicit origin, multiple civil-date entries, latest revisions, reported statuses and no-record distinction, month navigation and editor integration. 27 focused tests passed (6 new), hidden native Tk9.0 smoke passed. Calendar source workflow now has a local counterpart; no exact Notion parity or real trade inference. No user data or backtest. See Fede_Local_Opportunity_Calendar_v1_2026-12-09.md.

## 176. Source clock and v14 guard alignment

Section 176: v14 timing corrected to canonical evening Asia and NY AM source windows; legacy ASIA morning outside, evening active requests fail closed with ASIA_INTEGRATION_BLOCKED before reservation. 187 tests passed (152 v14 +35 root, 4 new), 23,040 session-clock comparisons across DST. IFVG source ambiguity remains; no ledger relabel, execution or full root regression. See Fede_2026_Guard_Clock_Alignment_v1_2026-12-09.md.

## 177. Legacy schema compatibility review

Section 177: read-only v14 adjudication and reservation compatibility diagnostics, canonical session/clock and provenance, null root assertions, no inferred execution or budget, 3 archived tables hash/count verified without relabel. 45 focused tests passed (10 new). Zero conversions, private ledger access or causal promotions. See Fede_2026_Legacy_Schema_Compatibility_Review_v1_2026-12-09.md.

## 178. Bound operational review context

Section 178: common identity-bound manual review context for model/opportunity/account scope/instrument/feed/session/cutoff/duration; explicit account budget snapshot and condition bindings, no cross-context promotion. 51 focused tests passed (10 new), six synthetic model/session combinations. Three original cases abstain, zero source assertions. No legacy guard activation or authenticated account data. See Fede_2026_Bound_Operational_Review_Context_v1_2026-12-09.md.

## 179. M3 subminute acquisition and intake

Section 179: original M3 subminute acquisition specification, 9 repository Parquet ranges/hashes verified (0 overlap), provider availability review and strict 1/10/30s raw-contract CSV intake with observed aggregation and minute OHLCV comparison. 23 tests passed (9 new). No purchase, new Aug 20 delivery, source trigger adjudication or backtest. See Fede_2026_M3_Subminute_Data_Intake_v1_2026-12-10.md.

## 180. M1/M2 joint geometry

Section 180: joint M1/M2 POI, sweep, trigger and target chronology on bounded NQ/MNQ prefixes with matching prior hashes. 12 M1 combinations across feeds, only one per feed has both pre-breach gap availability and pivot confirmation under comparator convention; M2 wick observable 09:46 vs close 09:47, targets ahead and ordered. 21 tests passed (6 new). No source selection, trigger rule or actual trades inferred. See Fede_2026_M1_M2_Joint_Geometry_v1_2026-12-10.md.

## 181. Position management integration

Section 181: optional management chain integrated with supplied MNQ partial/full fill accounting, remaining quantities, plan evidence, same-clock and late-fill guards, no automatic amendment or inferred broker protection. 26 focused tests passed (9 new). Source stop destination/partial schedule unknown, zero actual source trades or new backtests. See Fede_2026_Position_Management_Integration_v1_2026-12-10.md.

## 182. Risk and position integration

Section 182: exact MNQ monetary risk cap and whole-contract sizing linked to pre-entry opportunity/budget review, explicit costs/equity, supplied entry risk reconciliation without double counting entry estimates. 50 focused tests passed (9 new). No authenticated equity, margin or reservations, source cost policy, execution or backtest. See Fede_2026_Risk_Position_Integration_v1_2026-12-10.md.
