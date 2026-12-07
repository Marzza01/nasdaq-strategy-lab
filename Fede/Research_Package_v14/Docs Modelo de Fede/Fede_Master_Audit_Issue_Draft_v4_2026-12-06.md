# Issue draft v4 — Fede: auditoría maestra de metodología, herramientas y validación

**Scope:** únicamente Fede. Fabio y cualquier modelo híbrido permanecen fuera de alcance.

## Objetivo

Cerrar la auditoría de Fede con trazabilidad desde sus fuentes originales hasta la implementación y la validación. No marcar una metodología o herramienta como terminada solo porque exista un detector o porque pasen pruebas sintéticas.

## Convención de estados

- [ ] `VERIFIED` — la regla está respaldada por una fuente primaria identificada, la implementación coincide con la regla y las pruebas relevantes pasan.
- [ ] `PARTIAL` — existe evidencia o implementación, pero falta una parte de la regla, la procedencia, la revisión o la validación.
- [ ] `HISTORICAL_ONLY` — aparece en material histórico (2025) y no está confirmado como regla vigente de la estrategia definitiva 2026.
- [ ] `NOT_IMPLEMENTED` — la auditoría de código confirma que la herramienta/regla todavía no existe.
- [ ] `BLOCKED` — no puede verificarse por falta de acceso, datos, fuente primaria o decisión manual.

## Auditoría maestra

### A. Fuentes y metodología

- [ ] Inventariar todas las clases, audios, videos, transcripciones y revisiones de Fede.
- [ ] Registrar ID/URL, título, fecha, duración, versión, idioma, transcripción, timestamps y calidad de reconocimiento.
- [ ] Separar estrategia definitiva 2026 de Bootcamp 2025.
- [ ] Reconciliar Day 22 (Daily Bias), Day 37 (no-trade), Day 15 (risk), Day 17 (SL/TP) y Day 19 (risk/entry types).
- [ ] Identificar reglas que cambiaron entre versiones y no fusionarlas por inferencia.

### B. Metodologías y variantes

- [ ] M1 — manipulación en apertura.
- [ ] M2 — continuación.
- [ ] M3 — retroceso.
- [ ] Reglas comunes: toma de liquidez, POI/FVG, IFVG y objetivo claro.
- [ ] Variantes de entrada y confirmación que aparezcan en las fuentes.
- [ ] Reglas de selección de una sola variable por sesión y finalización tras TP/SL.
- [ ] Condiciones de abstención y escenarios sin claridad.

### C. Indicadores, herramientas y componentes

- [ ] FVG e IFVG, incluyendo criterio cuerpo/mecha y disponibilidad temporal.
- [ ] POI, OB, liquidez interna/externa y pools BSL/SSL.
- [ ] Swing highs/lows, EQH/EQL, PDH/PDL/PDCC y trendline liquidity.
- [ ] BOS/MSS, estructura y order flow.
- [ ] Fibonacci/Equilibrium y discount/premium, si corresponde a la versión aplicable.
- [ ] SMT y relación Nasdaq/S&P 500.
- [ ] Cualquier indicador, panel, herramienta propietaria o software mencionado por Fede.

### D. Temporalidades y relaciones

- [ ] Inventariar todas las temporalidades mencionadas por cada fuente.
- [ ] Documentar la jerarquía y relaciones entre temporalidades.
- [ ] Distinguir requisitos 2026 de pilares históricos Day 37.
- [ ] Definir cómo se evita que una ruptura inferior contradiga indebidamente el sesgo superior.

### E. Reglas operativas

- [ ] Condiciones de entrada por cada modelo.
- [ ] Confirmaciones requeridas y orden causal.
- [ ] Invalidación de POI, IFVG y tesis.
- [ ] Objetivos y condiciones de salida.
- [ ] Break-even y movimiento del stop.
- [ ] Condiciones de abstención y ventanas de sesión.
- [ ] Evitar límites horarios, antigüedad de FVG o reglas de sweep que Fede no haya establecido.

### F. Gestión de riesgo

- [ ] Riesgo porcentual por operación y por sesión.
- [ ] Frecuencia máxima y reglas tras TP/SL.
- [ ] Fórmula de tamaño de posición por instrumento/contrato.
- [ ] Ubicación inicial del SL y buffer.
- [ ] Movimiento a BE y gestión de parciales.
- [ ] Objetivo/TP y reglas de RR, distinguiendo ejemplos de reglas universales.
- [ ] Costes, comisiones, slippage y límites de cuenta cuando proceda.

### G. Herramientas de software y datos

- [ ] Auditar detectores, parsers, indicadores, generadores de gráficos y validadores.
- [ ] Auditar contratos de datos, timezone, continuous contract/roll y provenance.
- [ ] Verificar que las salidas conservan timestamps, fuentes y razones de decisión.
- [ ] Confirmar que ninguna reconstrucción MNQ se presenta como una operación original de Fede.
- [ ] Ejecutar reconciliación real HFD 10s vs MultiAlphas 1m del 25-sep.
- [ ] Diagnosticar los fallos conocidos de la suite completa.
- [ ] Ejecutar pruebas focalizadas y regresión completa.

### H. Cohorte B-2026 — seis eventos

- [ ] 03-06-2026 — adjudicación manual.
- [ ] 31-07-2026 — adjudicación manual.
- [ ] 07-08-2026 — adjudicación manual.
- [ ] 25-09-2026 — resolver sweep fuera de ventana, POI HTF, IFVG y causalidad.
- [ ] 07-10-2026 — adjudicación manual.
- [ ] 14-10-2026 — adjudicación manual.

Cada evento debe completar sus 35 campos con evidencia, timestamp, fuente y justificación. No crear señales ni trades de backtest antes de completar la adjudicación.

## Estado inicial conocido

- 11/11 variantes reconciliadas.
- 6/6 contextos HTF reconstruidos.
- 48/48 controles visuales anteriores aprobados.
- 0/6 eventos adjudicados.
- 0/35 campos manuales adjudicados para el evento 25-sep.
- 0 señales y 0 operaciones de backtest generadas.
- Comparador local v2: 20/20 pruebas sintéticas aprobadas con `unittest -W error`; `pytest -W error -p no:asyncio` y `py_compile` también aprobados. El patch v2 se aplicó en una copia temporal limpia y conservó 20/20 pruebas. La v3 posterior amplía las validaciones y alcanza 26/26; la comparación con Parquet reales sigue pendiente.
- Day 22 y Day 37: fuentes históricas 2025.
- Estrategia definitiva 2026: fuente separada.
- Day 15/17/19: metadatos e IDs de video confirmados; transcripciones primarias pendientes.
- Day 37: audio original disponible en Descript; exportación actual en inglés con errores ASR (`ASR_REVIEW_REQUIRED`). La transcripción corregida debe hacerse en una copia, sin tocar el original.
- La integración al repositorio está bloqueada: la cuenta GitHub conectada solo muestra `Marzza01/ERP-Log-stica-` y `Marzza01/bloom-personal`; no aparece un repositorio propio de Fede/Nasdaq. El homónimo encontrado pertenece a otro propietario y no tiene permiso de escritura.
- Los Parquet/CSV originales no aparecen en la Library ni en el contenedor local; la reconciliación real no se ha ejecutado.
- Los diez fallos conocidos de la suite completa del repositorio siguen pendientes; no confundirlos con las 20 pruebas sintéticas de v2 ni con las 26 de v3.

## Actualización de continuidad — 6 de diciembre de 2026

- Se volvió a localizar el proyecto original de Day 37 en Descript (`72c330d7-6e53-495b-b640-c23a59a2f8c5`) y se confirmó que contiene `Day 37 original audio.m4a` (28:28.1). La composición original permanece intacta.
- El intento de enviar el enlace público de YouTube a la transcripción de Descript fue rechazado porque el enlace devuelve HTML, no un archivo multimedia directo. No se creó un proyecto nuevo ni se alteró el original.
- Se preparó una copia local v2 del comparador que rechaza valores ausentes, no numéricos, `NaN` o infinitos en OHLCV y `trade_count`.
- Se añadieron seis pruebas sintéticas a la suite existente de v2. Resultado final de v2: 20/20.
- Se generó `fede_comparator_hardening_v2.patch`; el patch se aplicó y probó en una carpeta temporal limpia, sin tocar el repositorio original; resultado: 20/20.
- No se adjudicó ningún evento B-2026, no se crearon señales ni trades y no se validó P&L.
- Se exportó Day 37 en SRT con timestamps y se creó un mapa de anclas ASR para revisión auditiva; ninguna hipótesis de término se promovió a regla.

## Definition of Done

- [ ] Cada metodología, herramienta y regla tiene fuente primaria y timestamps.
- [ ] Cada elemento tiene estado y explicación de evidencia.
- [ ] Las reglas 2025 y 2026 están separadas y reconciliadas.
- [ ] No quedan herramientas propietarias o componentes sin inventariar.
- [ ] Cada regla marcada `VERIFIED` tiene implementación comprobada y pruebas de regresión.
- [ ] Los seis eventos B-2026 tienen adjudicación manual completa y trazable.
- [ ] La procedencia de los datos y el tratamiento temporal están validados.
- [ ] Suite focalizada y suite completa pasan, o los fallos restantes están documentados y bloquean explícitamente el cierre.
- [ ] No hay señales, P&L ni rentabilidad declarados como validados sin evidencia estadística independiente.

**No cerrar esta Issue hasta cumplir todos los criterios.**


## Actualización de continuidad — endurecimiento v3

- Se creó una copia local v3 del comparador, separada de v2, con validaciones de relaciones OHLC, volumen no negativo y `trade_count` entero/no negativo.
- v3: 26/26 pruebas con `unittest -W error`; 26/26 con `pytest -W error -p no:asyncio`; `py_compile` aprobado.
- El patch v3 se aplicó sobre una copia limpia de los archivos base del repositorio y la suite pasó 26/26.
- La validación sigue siendo sintética. No hay datasets `.parquet/.csv/.feather/.arrow` en el contenedor consultado ni `pyarrow` instalado; la reconciliación real permanece bloqueada.
- Agent Underlord confirmó que no puede duplicar el proyecto completo desde el flujo conectado. Se detuvo sin cambiarlo (`project_changed=false`). Duplicar solo la composición compartiría la media library y no cumple la copia completa requerida.
- Day 37 original continúa intacto; SRT actual en inglés con errores ASR. Day 15/17/19 continúan sin transcripciones primarias recuperadas.
- Estado B-2026 sin cambios: 0/6 eventos adjudicados, 0/35 campos manuales del 25-sep, 0 señales, 0 trades y P&L no validado.


## Actualización de continuidad — contrato técnico de riesgo v1

- Se creó `Fede_2026_Risk_Execution_Contract_v1.md`, separando reglas fuente 2026 de decisiones no especificadas.
- Se creó `fede_2026_risk_guard.py` como guardrail local: rango 0.5%–0.7%, una operación por sesión, cierre tras TP/SL, puerta manual de objetivo/condiciones y revisión manual de BE.
- El módulo no calcula contratos, no elige el porcentaje dentro del rango, no coloca SL/TP, no decide M1/M2/M3 y no envía órdenes.
- Suite nueva: 26/26 con `unittest -W error`; 26/26 con `pytest -W error -p no:asyncio`; `py_compile` aprobado. La suite también pasó 26/26 desde una copia temporal limpia.
- Regresión conjunta comparador v3 + guardrail: 52/52 con `unittest`, 52/52 con `pytest` y `py_compile` aprobado para ambos bloques.
- Estado: `TESTED_LOCALLY`, no `VERIFIED`; no integrado en NASDAQ Strategy Lab.
- Day 15/17/19 siguen sin fuente primaria; por ello no se cierra el cálculo de tamaño de posición ni la colocación universal del SL/BE.
- Estado B-2026, datasets reales, Day 37 y repositorio: sin cambio de adjudicación ni integración.
