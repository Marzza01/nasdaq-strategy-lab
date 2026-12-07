# Fede — matriz maestra de estado metodológico y de herramientas
**Corte:** 6 de diciembre de 2026 (revisión v8: metadatos oficiales y consistencia documental)  
**Alcance:** exclusivamente Fede. Fabio y Mixta continúan fuera de alcance.

## 1. Convención de lectura
Esta matriz separa tres estados que no deben confundirse:
- **Fuente:** qué tan directamente está respaldado el contenido por audio/transcripción.
- **Regla:** qué tan precisa es la regla para convertirla en una decisión reproducible.
- **Implementación:** si el código real fue inspeccionado y probado.

`VERIFIED` solo puede asignarse cuando fuente primaria, especificación, implementación y pruebas relevantes coinciden. Un audio que describe una regla no demuestra que el código ya la implemente.

**Separación de entornos:** el paquete local contiene herramientas probadas (`LOCAL_TESTED`); esto no cambia que el código del repositorio original permanezca `NOT_AUDITED_IN_REPOSITORY` / `BLOCKED_REPOSITORY` hasta recuperar el acceso correcto.

## 2. Estrategia definitiva 2026 — fuente primaria

| Componente | Evidencia de la fuente 2026 | Estado de la regla | Implementación |
|---|---|---|---|
| M1 — Manipulación en apertura | Apertura → toma de liquidez/manipulación → reacción a POI/FVG → IFVG → objetivo claro; variable preferida por Fede; ejemplo temprano en NY AM. Fuente 09:32–10:43; ejemplo 19:11–20:05. | `SOURCE_CONFIRMED; DETAILS_PARTIAL; TRANSCRIPT_TERMINOLOGY_REVIEW_PENDING` | `NOT_AUDITED_IN_REPOSITORY` |
| M2 — Continuación | Sin buena oportunidad temprana M1 → expansión → retroceso a POI → IFVG para continuar; ejemplo 17:00–17:51. La frase del POI “4H de cinco minutos” es ambigua y no se convierte en requisito de temporalidad. | `SOURCE_CONFIRMED; THRESHOLDS_PARTIAL; TRANSCRIPT_TERMINOLOGY_REVIEW_PENDING` | `NOT_AUDITED_IN_REPOSITORY` |
| M3 — Retroceso | Expansión sin buena entrada de continuación → esperar retroceso a área de interés; ejemplo combina sweep, reacción a POI, IFVG y objetivo FVG pendiente. Fuente 11:32–12:55 y 14:32–16:02. No se define si siempre es contra tendencia. | `SOURCE_CONFIRMED; SPECIFICATION_PARTIAL; TRANSCRIPT_TERMINOLOGY_REVIEW_PENDING` | `NOT_AUDITED_IN_REPOSITORY` |
| Ventana Asia | El audio dice 08:00–09:30 ET, pero omite AM/PM; 20:00–21:30 ET es plausible, no confirmado por fuente primaria. | `CLOCK_VALUES_SOURCE_CONFIRMED; AM_PM_UNRESOLVED` | `LOCAL_GUARD_FAIL_CLOSED; ASIA_DISABLED_PENDING_SOURCE` |
| Ventana NY AM | 09:30–11:00 ET. | `SOURCE_CONFIRMED` | `BLOCKED_REPOSITORY` |
| Preparación | Entrar 15 minutos antes y cerrar gráficos al terminar la ventana. | `SOURCE_CONFIRMED` | `BLOCKED_REPOSITORY` |
| Contexto HTF | Al ejecutar en 1m, comprender la tendencia de 1H, 4H y 15m; análisis de mayor a menor. | `SOURCE_CONFIRMED; NO_DAILY_BIAS_FORMULA` | `BLOCKED_REPOSITORY` |
| Toma de liquidez | Fede la describe como fallo de desplazamiento más allá del mínimo/máximo relevante; la vela no cierra más allá del nivel. | `PARTIAL; EDGE_CASES_PENDING` | `BLOCKED_REPOSITORY` |
| FVG | Patrón de tres velas; el ejemplo explica el vacío entre primera y tercera vela. | `SOURCE_CONFIRMED; IMPLEMENTATION_DETAILS_PENDING` | `BLOCKED_REPOSITORY` |
| IFVG | FVG invalidado que se utiliza como entrada después de la reacción al POI. | `PARTIAL; BODY_VS_WICK_UNRESOLVED_FOR_2026` | `BLOCKED_REPOSITORY` |
| POI / reacción | Se requiere reacción a un POI/FVG; la selección concreta depende de la lectura del gráfico. | `PARTIAL; VISUAL_ADJUDICATION_REQUIRED` | `BLOCKED_REPOSITORY` |
| Objetivo | Debe existir un objetivo claro; los ejemplos usan POI/FVG todavía no alcanzados. | `SOURCE_CONFIRMED; NO_UNIVERSAL_DISTANCE_OR_RR` | `BLOCKED_REPOSITORY` |
| Riesgo por trade | 0.5%–0.7% por operación. | `SOURCE_CONFIRMED` | `BLOCKED_REPOSITORY; POSITION_SIZE_FORMULA_PENDING` |
| Frecuencia | Un trade por día; si se operan ambas sesiones, uno por sesión. | `SOURCE_CONFIRMED; NO_EXTRA_AGGREGATE_CAP_INFERRED` | `BLOCKED_REPOSITORY` |
| Salida | Un TP y se retira; o un SL y se retira. No se busca otra variable en esa sesión. | `SOURCE_CONFIRMED` | `BLOCKED_REPOSITORY` |
| Break-even | Suele mover el SL al primer máximo/mínimo intermedio que no es el objetivo final. | `PARTIAL; EXACT_NEW_SL_PRICE_UNSPECIFIED` | `BLOCKED_REPOSITORY` |
| Stop loss | En un ejemplo bajista aparece por encima del máximo; es un ejemplo, no una regla universal. | `EXAMPLE_ONLY; UNIVERSAL_FORMULA_PENDING` | `BLOCKED_REPOSITORY` |
| RR | Los ejemplos incluyen 1:1 y 1:1.3. | `EXAMPLE_ONLY; NO_FIXED_RR` | `BLOCKED_REPOSITORY` |
| Abstención | Si las condiciones generales del día son malas, Fede no opera. | `SOURCE_CONFIRMED; TECHNICAL_FILTERS_UNSPECIFIED` | `BLOCKED_REPOSITORY` |

**Regla de protección:** no convertir los horarios típicos de M1/M2/M3 en límites rígidos, ni inventar una edad máxima de FVG, un timeout del reclaim, un veto a sweeps previos a la sesión o una regla cuerpo/mecha que la fuente 2026 no formule expresamente.

### Adjudicación de modelos 2026 — nueva herramienta local

| Bloque | Estado | Alcance |
|---|---|---|
| Especificación fuente M1/M2/M3 | `SOURCE_DOCUMENTED` | Transcripción primaria exportada desde Descript y mapeada con timecodes. |
| Precisión operativa M1/M2/M3 | `PARTIAL` | Faltan umbrales de expansión, retroceso, POI, sweep e invalidación IFVG. |
| Validador de adjudicación manual | `TESTED_LOCALLY` | 27/27 pruebas; valida completitud de evidencia, no clasifica mercado. |
| Integración al repositorio | `BLOCKED_REPOSITORY` | No hay repositorio Fede/Nasdaq accesible en GitHub conectado. |

## 3. Bootcamp histórico 2025 — Day 22

| Herramienta / método | Evidencia histórica disponible | Estado |
|---|---|---|
| Weekly y Daily Bias | Weekly como contexto general; ante divergencia, Fede indica basar la operación en Daily y 4H. | `HISTORICAL_ONLY; SOURCE_DOCUMENTED` |
| PDH / PDL / PDCC | PDH/PDL son el high/low de la vela diaria anterior; PDCC se presenta como lectura del cierre/desplazamiento de esa vela, pero su semántica operacional no queda inequívoca. | `HISTORICAL_ONLY; PDCC_SEMANTICS_PARTIAL` |
| 4H / 1H / 15m / 5m / 3m / 1m | 4H/1H como estructura principal; 15m para Order Flow; 5m/3m/1m solo tras claridad en HTF/15m. Si 4H/1H no son claros, no bajar para forzar entrada. | `HISTORICAL_ONLY; SOURCE_DOCUMENTED` |
| BOS / MSS | Lectura estructural; un BOS inferior contrario puede ser retroceso de la estructura superior y no implica reversión automática. | `HISTORICAL_ONLY; SOURCE_DOCUMENTED` |
| OB / FVG / IFVG | POIs y ejemplos de reacción/entrada; FVG descrito como patrón de tres velas; IFVG aparece en un ejemplo de continuación. | `HISTORICAL_ONLY; IFVG_GENERAL_RULE_PARTIAL` |
| EQH / EQL / BSL / SSL | Pools de liquidez. | `HISTORICAL_ONLY` |
| Fibonacci / Equilibrium / Discount | Fibonacci/Equilibrium para localizar Discount en Daily/4H y combinarlo con FVG u OB; parámetros exactos no especificados. | `HISTORICAL_ONLY; PARAMETERS_PARTIAL` |
| SMT Nasdaq / S&P 500 | Mencionado como tema de un capítulo posterior; Day 22 no desarrolla la regla. | `HISTORICAL_ONLY; MENTIONED_ONLY` |
| Trendline liquidity | Liquidez alrededor de líneas de tendencia. | `HISTORICAL_ONLY` |
| Filtro de noticias | La revisión directa de Day 22 no confirma una regla de noticias; el tramo 10:13–10:58 trata Daily/PDH/PDL y cierre/desplazamiento de la vela previa, no noticias. | `HISTORICAL_ONLY; NOT_TAUGHT` |

No promover ninguno de estos elementos a filtro obligatorio de 2026 sin confirmación explícita en una fuente 2026.

## 4. Bootcamp histórico 2025 — Day 37

| Componente | Evidencia disponible | Estado |
|---|---|---|
| Cinco puntos | Daily Bias; continuación/retroceso; contexto HTF; POI; Order Flow. | `HISTORICAL_ONLY; ASR_REVIEW_REQUIRED` |
| Tres pilares | Superior 1D/4H/1H; intermedio 15m/30m; inferior 5m/3m/1m. | `HISTORICAL_ONLY; ASR_REVIEW_REQUIRED` |
| Abstención por falta de claridad HTF | No descender para fabricar una entrada si HTF no es claro. | `HISTORICAL_ONLY; ASR_REVIEW_REQUIRED` |
| Acumulación / lateralización | Day 37 lo identifica como mal contexto para operar. | `HISTORICAL_ONLY; ASR_REVIEW_REQUIRED` |

La transcripción exportada de Day 37 aparece en inglés y contiene errores en términos técnicos. Los timestamps son pistas para escuchar el audio, no una certificación literal. No automatizar sus términos hasta corregir la transcripción.

## 5. Fuentes primarias de riesgo pendientes

| Lección | Tema según metadatos | Fuente / ID | Estado |
|---|---|---|---|
| Day 15 | Risk Management | `pYtvoK5y_Uk` · Fede Esses, 03-mar-2025 | `OFFICIAL_VIDEO_METADATA_RECONFIRMED; PENDING_PRIMARY_TRANSCRIPT` |
| Day 17 | Where to Place Your Stop Loss and Take Profit | `nDY8aNVU0mA` · Fede Esses, 05-mar-2025 | `OFFICIAL_VIDEO_METADATA_RECONFIRMED; PENDING_PRIMARY_TRANSCRIPT` |
| Day 19 | Calculate Risk and Entry Types | `-FO1uJdtWPU` · Fede Esses, 07-mar-2025 | `OFFICIAL_VIDEO_METADATA_RECONFIRMED; PENDING_PRIMARY_TRANSCRIPT` |

La referencia alternativa `q-tkd0tBfeg` corresponde a otro Order Flow Bootcamp/canal y queda excluida como fuente de Fede.

## 6. Herramientas de software, datos y validación

| Bloque | Estado actual | Condición para cerrar |
|---|---|---|
| Risk Guard (`fede_2026_risk_guard.py`) | `LOCAL_TESTED` · 35/35 | Integración y suite en el repositorio original; recuperar fuente primaria Day 15/17/19 para completar reglas históricas de sizing/SL/TP. |
| Strategy Guard (`fede_2026_strategy_guard.py`) | `LOCAL_TESTED` · 29/29; bloquea Asia con `ASIA_WINDOW_UNRESOLVED` hasta confirmar AM/PM. | Integración en el repositorio original; confirmar visualmente horario Asia; no calcula contratos ni ejecuta órdenes. |
| Adjudicación M1/M2/M3 (`fede_2026_model_adjudication.py`) | `LOCAL_TESTED` · 52/52 | Adjudicación humana con evidencia causal; el validador no clasifica gráficos. |
| Comparador HFD 10s / MultiAlphas 1m | `LOCAL_TESTED` · 35/35 sintéticas | Recuperar ambos Parquet originales, comprobar hashes/cobertura y ejecutar reconciliación real. |
| Regresión del paquete local | `151/151` unittest y `151/151` pytest (`-W error`); `py_compile` y JSON válidos en extracción limpia. | No equivale a integración, suite completa del repo ni validación de mercado. |
| Suite completa del repositorio original | `BLOCKED`; checkpoint registra diez fallos conocidos sin diagnóstico reproducible aquí. | Recuperar repo/host correcto y reproducir logs/código de salida. |
| Datos B-2026 | 11/11 variantes reconciliadas; 6/6 contextos HTF reconstruidos; 48/48 controles visuales previos aprobados. | Resolver discrepancias de fuentes y adjudicar manualmente seis eventos. |
| Cohorte adjudicada | 0/6 eventos; 0/35 campos manuales del 25-sep. | Completar ficha original y evidencia gráfica/source-linked; no inferir campos. |
| P&L / backtest / trading real | 0 señales; 0 trades; P&L no validado; trading real deshabilitado. | Solo después de adjudicación y backtest reproducible. |
| Inventario de software | TradingView/FX Replay/Forex Factory/Notion/MetaTrader/NinjaTrader permanecen candidatos de ASR o resumen secundario; ICT Killzone & Pivots y Tradesyncer son pistas públicas secundarias. | Cotejar menciones en audio/descripciones originales; ninguna herramienta de trading está `VERIFIED` por estas pistas. |

**Distinción de implementación:** `LOCAL_TESTED` describe el paquete de trabajo y sus pruebas. `BLOCKED_REPOSITORY` / `NOT_AUDITED_IN_REPOSITORY` describe el repositorio original de Fede, que todavía no se ha inspeccionado ni actualizado. No son estados contradictorios.

## 7. Bloqueos vigentes
- `DESKTOP-VA9BGV3`, host conocido del repositorio, permanece offline.
- No se debe tratar `DESKTOP-NE02F0F` como sustituto sin verificar que contiene el proyecto.
- No aparece un repositorio propio `nasdaq-strategy-lab` en la cuenta GitHub conectada; el repositorio homónimo encontrado pertenece a otro propietario y es de solo lectura.
- No se recuperó el paquete original con los 35 campos manuales; no reconstruir sus nombres por inferencia.
- Los datos reales HFD/MultiAlphas no están disponibles en la Library consultada.

## 8. Orden de trabajo recomendado
1. Corregir/revisar el texto de Day 37 contra el audio original.
2. Recuperar las transcripciones primarias Day 15/17/19.
3. Recuperar el paquete original de 35 campos y preparar la revisión manual de los seis eventos.
4. Ejecutar reconciliación real de datos 25-sep.
5. Recuperar el repositorio original, auditar código y diagnosticar los diez fallos.
6. Implementar solo reglas 2026 con especificación suficiente y pruebas de regresión.
7. Mantener Fabio y Mixta pausados hasta completar Fede.

## 9. Criterio de cierre
Ninguna herramienta queda `VERIFIED` solo por existir un detector o pasar pruebas sintéticas. Se requiere fuente primaria, regla suficientemente precisa, implementación real, pruebas relevantes y evidencia de que el sistema conserva timestamps, procedencia y causalidad. No declarar ventaja estadística, P&L o trading real validado sin evidencia independiente.


## Actualización técnica — 6 de diciembre de 2026

La versión local v3 incorpora controles de integridad de OHLC, volumen y `trade_count`. Se conserva separada de v2 y del repositorio real. Resultado: 26/26 pruebas con unittest y pytest (plugin asyncio excluido), compilación sintáctica aprobada y patch aplicado a copia limpia.

**Límite:** no existen Parquet/CSV/Feather/Arrow originales en el contenedor consultado; `pyarrow` no está instalado. No se ejecutó comparación real. No promover el comparador a `VERIFIED` para producción hasta probar los datasets originales y revisar procedencia/contrato.

Day 37: la exportación actual sigue en inglés con errores ASR. Agent Underlord no puede duplicar el proyecto completo; se detuvo sin alterar el original. La duplicación completa debe hacerse desde Descript Home/Drive antes de re-transcribir en Spanish.


## Actualización técnica — especificación y adjudicación M1/M2/M3

La transcripción primaria de la estrategia definitiva 2026 se reexportó desde Descript (22:25.94). Se creó `Fede_2026_M1_M2_M3_Source_Spec_v1.md` y `fede_2026_model_adjudication.py`. El validador exige evidencia primaria y evidencia de gráfico con revisión humana para aceptar un registro `CONFIRMED`; no genera señales ni infiere reglas. Resultado: 27/27 pruebas del validador y 79/79 en la regresión combinada (comparador v3 + guardrail de riesgo + validador), tanto con unittest como pytest. `py_compile` aprobado.

M3 queda documentado por la fuente, pero su especificación es parcial: no se cuantifica el fallo de continuación, la magnitud del retroceso ni la direccionalidad contra tendencia. No se han adjudicado eventos reales.


**Integridad de transcripción 2026:** la exportación en español contiene artefactos ASR en términos como IFVG/FVG (“IFBG”, “fair value up”). La normalización de términos se usa solo para lectura contextual; no se considera revisión auditiva literal.


### Actualización Day 22 — auditoría directa de fuente primaria

- Se recuperó y exportó desde Descript el audio primario de Day 22 (`Day 22 - Daily Bias`, 35:01.17), con transcripción en español y timecodes por párrafo. Proyecto: https://web.descript.com/82f9f438-f218-42a7-8fc7-8541c79b09e0.
- Se creó `Fede_Day22_Daily_Bias_Source_Spec_v1.md` con el paso a paso Weekly → Daily → 4H/1H → 15m → 5m/3m/1m y sus límites.
- Se creó `Fede_Day22_Daily_Bias_Review_Template_v1.md` como hoja manual de documentación; no clasifica el mercado ni genera señales.
- Day 22 desarrolla que Weekly es contexto; si Weekly y Daily difieren, Fede prioriza Daily y 4H para la operación. 4H/1H son el marco estructural; 15m se usa para Order Flow; la ejecución en 5m/3m/1m requiere claridad previa.
- PDH/PDL quedan definidos como high/low de la vela diaria anterior. PDCC queda con semántica operacional parcial: la fuente relaciona el cierre de la vela anterior con desplazamiento/fallo de desplazamiento respecto del rango previo, pero no permite fijar con seguridad una fórmula única.
- Se documentó la relación Daily de liquidez externa (highs/lows) e interna (FVG/ineficiencias), y la lectura de swings externos/internos en 4H.
- FVG se describe como patrón de tres velas; un FVG semanal no está completo hasta el cierre de la vela semanal. IFVG aparece en un ejemplo de continuación; la regla general cuerpo/mecha no queda especificada.
- La clase no enumera por completo “tres pilares” ni “cinco puntos”; no se completa esa lista por inferencia. SMT Nasdaq/S&P 500 solo se menciona como tema futuro.
- Todo lo anterior permanece `HISTORICAL_2025_ONLY`; no se traslada automáticamente al modelo definitivo 2026. La implementación real continúa `NOT_AUDITED_IN_REPOSITORY`.
- Búsqueda actual en el Drive conectado de Descript y enumeración de proyectos: solo están accesibles Day 22, Day 37 y la fuente Strategy Definitive 2026. Day 15/17/19 no aparecen como proyectos ni transcripciones recuperables en este Drive.


## 9. Cobertura del Bootcamp completo — 50 lecciones

- Se recuperó de la Library el catálogo secundario `Fede_Source_Catalog_50_Lessons_and_Recovery_Status_2026-12-06.md`, que lista 50 lecciones y 19.5 horas. Se usa solo como índice de cobertura, no como evidencia de reglas.
- Se creó `Fede_Source_Coverage_Matrix_50_Lessons_v1.md`, con las 50 lecciones, dominio candidato por título, estado de fuente primaria y prioridad de recuperación.
- En el Drive conectado de Descript solo están accesibles Day 22, Day 37 y la estrategia definitiva 2026. Day 22 tiene transcripción española exportada; Day 37 requiere revisión de idioma/ASR. Las otras 48 lecciones no tienen audio/transcripción primaria recuperada en ese Drive.
- Se priorizan Day 15/17/19 por riesgo y SL/TP; Day 38 por posible estrategia integrada; Day 41/42/45 por backtesting/ejecuciones; y Day 47 por análisis top-down. Los títulos no se tratan como prueba de contenido.
- La cobertura de las 50 lecciones queda `INVENTORIED`, no `SOURCE_REVIEWED`. No declarar la auditoría completa hasta recuperar y revisar las fuentes primarias pertinentes.


## 10. Correcciones de precisión — Day 22 y Day 28

- Day 22: se creó `Fede_Day22_Daily_Bias_Source_Spec_v2.md` a partir de la exportación directa. Añade 30m como temporalidad presente en ejemplos, no obligatoria; corrige que SMT solo se anuncia como tema futuro (26:49–27:15 y 33:58–34:21); corrige la referencia anterior de noticias: 10:13–10:58 trata Daily/PDH/PDL, no un filtro de noticias; y documenta que Fede se abstuvo de un trade por riesgo-beneficio poco atractivo en 34:21–34:39, sin fijar RR mínimo universal.
- Day 28: se identificó el video oficial `NTnjdu_rwWI` (16-mar-2025), pero no se recuperó audio/transcripción primaria en el Drive actual. El criterio de cierre corporal que consta en un checkpoint anterior queda `PRIOR_AUDIT_REFERENCE_ONLY; BODY_CLOSE_RULE_PENDING_RECHECK`. No se impone a 2026.
- Day 37: se preparó un glosario de re-transcripción en español basado solo en términos conocidos. Las expresiones ASR dudosas (“split fence”, “amphibious reaction”, etc.) se mantienen sin corregir.

- La plantilla manual Day 22 también se actualizó a `Fede_Day22_Daily_Bias_Review_Template_v2.md` para reflejar 30m como uso ejemplificativo y la abstención por RR poco atractivo sin umbral universal.


## 10. Revisión de integridad de herramientas — 6 de diciembre de 2026

- Comparador HFD/MultiAlphas v3: 26/26 pruebas sintéticas.
- Guardrail de riesgo: 29/29 pruebas sintéticas tras validación adicional de tipos de fecha y de entradas al registrar resultados.
- Validador manual M1/M2/M3: 30/30 pruebas sintéticas tras exigir timestamps ISO-8601 con zona horaria y rangos de timecodes ordenados.
- Regresión conjunta: 85/85 con unittest y 85/85 con pytest; compilación sintáctica aprobada.
- Estos resultados no modifican los estados de implementación del repositorio: siguen `NOT_AUDITED_IN_REPOSITORY` / `BLOCKED_REPOSITORY`. No se ejecutaron Parquet reales.


## 11. Investigación adicional — fuentes y reglas históricas (6-dic-2026)

**Esta sección no eleva ninguna regla a `VERIFIED`.** Separa las fuentes oficiales localizadas de las transcripciones de terceros y de los temas todavía sin especificación.

### 11.1 Estrategia histórica 2025 — transcripción secundaria pendiente de cotejo

Se localizó una transcripción extensa de terceros del video `La Mejor Estrategia Para Hacer Day Trading En 2025` (22-dic-2024): https://lilys.ai/es/notes/day-trading-strategy-20251030/best-day-trading-strategy-2025. El video original de estrategia 2024 está identificado en https://www.youtube.com/watch?v=rg6Pk9doyAU.

Reglas candidatas descritas por esa transcripción:
- Daily Bias desde Daily; estructura HH/HL o LH/LL.
- Contexto 4H y 1H si 4H no es claro.
- Marcar pools de liquidez en máximos/mínimos relevantes.
- Esperar reacción en POI (FVG; también menciona OB y Breaker Block).
- IFVG como modelo de continuación; en esa versión Fede dice que no quiere tomar el retroceso como modelo principal.
- Un solo FVG en el camino hacia la liquidez; dos FVG invalidan ese escenario y se escala temporalidad.
- SL actualizado en 2025 bajo la vela que creó el IFVG; una práctica anterior usaba el swing low.
- TP en el primer swing relevante; RR 1:2.59 aparece como ejemplo, no mínimo universal.
- Si el IFVG no ofrece buen RR, la transcripción menciona esperar retroceso al FVG.
- Journal y backtesting forman parte del proceso.

**Estado:** `SECONDARY_TRANSCRIPT_LEAD / REVIEW_REQUIRED_AGAINST_OFFICIAL_VIDEO`. No promover a reglas 2026 ni a reglas históricas definitivas sin revisar el video original. El resumen de la página anuncia cinco pasos, pero la numeración exacta de los cinco pasos aún debe cotejarse; no inventar el paso faltante.

### 11.2 Pistas secundarias de precisión IFVG y gestión

Otra copia secundaria de Scribd/Studocu (procedencia y fecha no verificadas) añade:
- esperar el cierre de confirmación en la misma temporalidad del FVG;
- IFVG por cierre corporal completo a través del FVG;
- usar MSS 1m si no aparece IFVG en un ejemplo;
- SMT NQ/SP como confluencia adicional;
- Quarterly Theory, AMD, MMXM, BSL/SSL y EQH/EQL;
- posible entrada escalonada: 0.5% en IFVG y otro 0.5% al aparecer MSS o retroceso a FVG, promediando la entrada.

**Estado:** `SECONDARY_TRANSCRIPT_LEAD / HIGH_PRIORITY_CONFLICT`. El supuesto scaling-in puede contradecir o matizar el riesgo primario 2026 de 0.5%–0.7% por operación. No sumar porcentajes ni programar entradas parciales hasta aclarar si el porcentaje es por fill o por operación completa, cómo se ajusta el SL y si la regla fue sustituida en 2026.

### 11.3 Control de atribución de indicadores

Una transcripción OpenTools titulada `ICT Killzones & Indicator Settings` fue atribuida explícitamente a TTrades, no a Fede. No usar sus sesiones, colores, horarios ni inputs como evidencia de configuración personal de Fede.

El video propio de Fede `ICT Killzone & Pivots - The ONLY Indicator I Use (and Why)` está confirmado por metadata en https://www.youtube.com/watch?v=rYrrDLdnge4 (22-jun-2025), pero su contenido visual y configuración exacta siguen `PRIMARY_PUBLIC_METADATA / FULL_CONTENT_NOT_REVIEWED`.

### 11.4 Fuentes oficiales adicionales de Fede — metadata solamente

| Fuente | URL | Estado y tema a revisar |
|---|---|---|
| Day 38 — My Lifelong Strategy | https://www.youtube.com/watch?v=VYPi2B-B7aw | `PRIMARY_PUBLIC_METADATA`; estrategia integrada, contenido pendiente |
| Day 41 — Backtesting futures | https://www.youtube.com/watch?v=3k8A7c29MmE | `PRIMARY_PUBLIC_METADATA`; metodología, muestra y métricas pendientes |
| Day 42 — Live winning trade | https://www.youtube.com/watch?v=WIG9k3CYhpY | `PRIMARY_PUBLIC_METADATA`; ejecución, SL/TP y gestión pendientes |
| Day 45 — Losing trade + Weekly Recap | https://www.youtube.com/watch?v=R1bwwyZnets | `PRIMARY_PUBLIC_METADATA`; ejecución perdedora y revisión semanal pendientes |
| Day 47 — Top-down analysis | https://www.youtube.com/watch?v=IBQs-wdBQ6g | `PRIMARY_PUBLIC_METADATA`; jerarquía temporal pendiente |
| Turtle Soup (12-ago-2024) | https://www.youtube.com/watch?v=wlsa-_ef7vI | `PRIMARY_PUBLIC_METADATA`; setup y relación con IFVG pendientes |
| Masterclass 6 pasos (16-oct-2026) | https://www.youtube.com/watch?v=yXh5EhnxCfo | `PRIMARY_PUBLIC_METADATA`; proceso actual y consistencia de retiros pendientes |
| Mítico Podcast (24-sep-2026) | https://www.youtube.com/watch?v=W_x4Zg1RBVM | `PRIMARY_PUBLIC_METADATA`; 06:22 sesiones Nasdaq, 43:39 replicación 47 cuentas, 48:27 cuentas live, 51:27 IA vs instinto |
| Asian Session Live Session 6 | https://www.youtube.com/watch?v=oDHku7ivJWM | `PRIMARY_PUBLIC_METADATA`; sesión Asia; clase completa anunciada para 01-jun-2026 no localizada |
| Live loss $13,800 | https://www.youtube.com/watch?v=sWvYbPwLZJY | `PRIMARY_PUBLIC_METADATA`; riesgo y respuesta a pérdida pendientes |
| Live Session 5 — +$1,247 across 30 accounts | https://www.youtube.com/watch?v=EYw9RE4z4pQ | `PRIMARY_PUBLIC_METADATA`; replicación, sizing y exposición agregada pendientes |

La masterclass, Day 38/41/42/45/47, Turtle Soup, el indicador y los lives no se han transcrito íntegramente en esta revisión. Las cifras de los títulos son afirmaciones/promoción del creador, no P&L auditado.

### 11.5 Estado del acceso a medios

- El Drive conectado de Descript sigue mostrando solo tres proyectos: estrategia definitiva 2026, Day 22 y Day 37.
- Las búsquedas por IFVG, Day 15, masterclass, Mítico y el indicador no devolvieron medios adicionales en ese Drive.
- Se intentó importar la URL de YouTube de la masterclass en Descript; falló porque devolvió HTML y no un archivo de medios descargable. No se creó proyecto ni se alteró el Drive.
- El portal oficial del Bootcamp anuncia 50 clases en cinco módulos, pero requiere registro mediante nueve preguntas para desbloquear el contenido. No se ha completado el registro ni enviado información en nombre del usuario.

### 11.6 Prioridades P0 resultantes

1. Resolver el conflicto `0.5%–0.7% por trade 2026` vs posible `0.5% + 0.5%` escalonado histórico.
2. Recuperar Day 15/17/19 para position sizing, tipos de orden, SL y TP.
3. Obtener el contenido primario de Day 38/41/42/45/47.
4. Revisar la entrevista Mítico para sesiones horarias y gestión de cuentas.
5. Recuperar la clase completa anunciada para 1-jun-2026.
6. Revisar el indicador propio de Fede sin confundirlo con el tutorial de TTrades.
7. Mapear las tres variantes históricas IFVG mencionadas por fuentes editoriales y localizar sus videos oficiales.

**Guardrail:** todo lo anterior sigue siendo investigación. No cambiar los estados de implementación ni trasladar reglas históricas al modelo definitivo 2026 hasta que la fuente primaria las confirme.


## 12. Protección de horario Asia — 6 de diciembre de 2026

La transcripción primaria 2026 dice que la sesión Asia ocurre de “ocho a nueve y media” en horario de Nueva York, pero no pronuncia AM/PM. Interpretar 08:00–09:30 AM produciría una ventana previa a NY AM, no una sesión asiática; 20:00–21:30 ET es la lectura contextual más plausible, pero sigue siendo inferencia hasta verificar la etiqueta del gráfico o una fuente primaria adicional.

Se modificó la copia local de `fede_2026_strategy_guard.py` para fallar de forma cerrada:
- `Session.ASIA` devuelve `SessionPhase.UNRESOLVED`.
- Una solicitud Asia devuelve `ASIA_WINDOW_UNRESOLVED`.
- No se autoriza ni 08:00 AM ni 08:00 PM por inferencia.
- NY AM conserva 09:30–11:00 ET y sus controles siguen activos.
- Los registros de resultados/snapshots siguen pudiendo consultarse por fecha/sesión; no se borra historial.

Se actualizaron las pruebas de horario para verificar que ninguna de las dos interpretaciones plausibles autoriza Asia. La suite total se mantiene en **151/151 unittest y 151/151 pytest (`-W error`)**, con `py_compile` aprobado.

**Estado:** `SAFE_LOCAL_PATCH; ASIA_WINDOW_UNRESOLVED; NY_AM_GUARD_ACTIVE`. No hay integración en el repositorio original ni validación de mercado.

## 13. Cobertura adicional de la metodología IFVG — fuentes oficiales fuera del Bootcamp

La metadata del canal oficial muestra una playlist IFVG independiente de 27 videos. Esta matriz no la considera revisada; solo registra las fuentes oficiales identificadas para su recuperación.

| Elemento | Evidencia/alcance | Estado metodológico | Estado de revisión |
|---|---|---|---|
| Estrategia 2024 ICT x SMC | Video oficial 27-dic-2023; modelo IFVG inicial | `HISTORICAL_VERSION; RULES_UNRECONCILED` | `PRIMARY_PUBLIC_METADATA; CONTENT_PENDING` |
| Secrets of My IFVG Strategy | Video oficial 26-feb-2024 | `HISTORICAL_VARIANTS_PENDING` | `PRIMARY_PUBLIC_METADATA; CONTENT_PENDING` |
| IFVG Leaked Class #2 | Video oficial 03-abr-2024 | `HISTORICAL_VARIANTS_PENDING` | `PRIMARY_PUBLIC_METADATA; CONTENT_PENDING` |
| Day 28 IFVG | Video oficial 16-mar-2025 | `HISTORICAL_IFVG_RULES_PENDING_RECHECK` | `PRIMARY_PUBLIC_METADATA; CONTENT_PENDING` |
| Tres variantes 2024 / dos preferidas 2025 | Afirmación de perfil editorial no avalado por Fede | `EDITORIAL_LEAD; NOT_VERIFIED` | `PRIMARY_VIDEO_ID_FOR_2025_EXPLAINER_UNRESOLVED` |
| Playlist IFVG | Canal oficial muestra 27 videos; no se recuperó ID/listado | `CORPUS_SCOPE_CONFIRMED` | `ITEM_LEVEL_COVERAGE_NOT_STARTED` |

**Regla de no contaminación:** no trasladar ninguna variante histórica al modelo 2026 ni al Strategy Guard. La estrategia primaria 2026 M1/M2/M3 sigue siendo el baseline actual; las diferencias se documentan como evolución cronológica hasta revisar fuentes originales.


## 8. Revisión adicional de corpus IFVG — metadata oficial (6-dic-2026)

| Fuente | Fecha | ID | Estado |
|---|---:|---|---|
| The 3 Types of IFVG Entries Strategy | 10-abr-2024 | `g_2-xiQZVOs` | `OFFICIAL_VIDEO_METADATA_CONFIRMED; CONTENT_REVIEW_PENDING` |

La metadata pública confirma que Fede publicó una clase dedicada a tres tipos de entrada IFVG. No se ha recuperado el contenido hablado ni se han identificado los nombres/reglas de las variantes. Un perfil editorial independiente afirma que en 2025 Fede volvió sobre el tema y priorizó dos variantes; se conserva como `EDITORIAL_LEAD`, no como regla primaria. El ID del explicador 2025 citado por ese perfil continúa sin resolver.

La playlist oficial `Estrategia IFVG - ICT x SMC` muestra 27 videos, pero no se ha recuperado su ID ni el listado completo. El corpus permanece `ITEM_LEVEL_COVERAGE_NOT_STARTED`.


## Addendum de procedencia — captions oficiales del Bootcamp (7-dic-2026)

Se verifica una fuente adicional distinta del Drive de Descript: el corpus de 50 captions automáticos de YouTube en español, archivado y validado en `Fede/Bootcamp_50_Lessons/`. Cobertura: 50/50 lecciones, 65,814 segmentos; los 50 VTT coinciden en hash/tamaño/cue count con el índice.

En consecuencia:
- Day 15/17/19 pasan de “sin texto disponible” a `OFFICIAL_YOUTUBE_AUTO_CAPTIONS_AVAILABLE; ASR_REVIEW_REQUIRED`.
- La ausencia de sus medios/proyectos en Descript sigue vigente y debe registrarse por separado.
- Day 22/37 mantienen su estado específico de audio/transcripción en Descript.
- La disponibilidad de captions no equivale a revisión humana, precisión terminológica, regla completa ni implementación. Todo el contenido del Bootcamp 2025 permanece separado de la estrategia definitiva 2026.

No cambia el estado de implementación ni se marcan metodologías como `VERIFIED`. Los porcentajes ambiguos de Day 15 y las ubicaciones visuales de SL/TP de Day 17 requieren cotejo audiovisual; Day 19 requiere comprobar valores de punto/tick, contratos y herramientas mostradas.
