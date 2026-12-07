# Issue draft — Fede: auditoría maestra de metodología, herramientas y validación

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
- 10/10 pruebas sintéticas del comparador de fuentes aprobadas (warnings tratados como errores); la comparación con Parquet reales sigue pendiente.
- Day 22 y Day 37: fuentes históricas 2025.
- Estrategia definitiva 2026: fuente separada.
- Day 15/17/19: metadatos oficiales confirmados; transcripciones pendientes.
- La integración al repositorio está bloqueada mientras el host del proyecto siga desconectado y no exista un remoto Git configurado/verificado.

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
