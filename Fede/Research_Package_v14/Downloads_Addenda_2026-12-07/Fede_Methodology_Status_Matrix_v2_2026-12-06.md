# Fede — matriz maestra de estado metodológico y de herramientas
**Corte:** 6 de diciembre de 2026  
**Alcance:** exclusivamente Fede. Fabio y Mixta continúan fuera de alcance.

## 1. Convención de lectura
Esta matriz separa tres estados que no deben confundirse:
- **Fuente:** qué tan directamente está respaldado el contenido por audio/transcripción.
- **Regla:** qué tan precisa es la regla para convertirla en una decisión reproducible.
- **Implementación:** si el código real fue inspeccionado y probado.

`VERIFIED` solo puede asignarse cuando fuente primaria, especificación, implementación y pruebas relevantes coinciden. Un audio que describe una regla no demuestra que el código ya la implemente.

## 2. Estrategia definitiva 2026 — fuente primaria

| Componente | Evidencia de la fuente 2026 | Estado de la regla | Implementación |
|---|---|---|---|
| M1 — Manipulación en apertura | Apertura → toma de liquidez/manipulación → reacción a POI/FVG → IFVG → objetivo claro; ejemplo temprano en NY AM. | `SOURCE_CONFIRMED; CAUSAL_REVIEW_REQUIRED` | `BLOCKED_REPOSITORY` |
| M2 — Continuación | Si no aparece la oportunidad temprana, puede haber expansión, retroceso hacia POI y continuación; ejemplo con POI 4H/5m, IFVG 1m y un FVG en el recorrido. | `SOURCE_CONFIRMED; EXAMPLE_NOT_UNIVERSAL` | `BLOCKED_REPOSITORY` |
| M3 — Retroceso | Expansión sin buena entrada de continuación; esperar retroceso hacia POI/FVG y secuencia de entrada. La explicación es menos precisa que M1/M2. | `PARTIAL; SOURCE_DETAIL_INCOMPLETE` | `BLOCKED_REPOSITORY` |
| Ventana Asia | 08:00–09:30 ET. | `SOURCE_CONFIRMED` | `BLOCKED_REPOSITORY` |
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

## 3. Bootcamp histórico 2025 — Day 22

| Herramienta / método | Evidencia histórica disponible | Estado |
|---|---|---|
| Weekly y Daily Bias | Weekly como contexto; Daily para dirección del día. | `HISTORICAL_ONLY` |
| PDH / PDL / PDCC | Máximo, mínimo y cierre de la vela diaria anterior. | `HISTORICAL_ONLY` |
| 4H / 1H / 15m / 5m / 3m / 1m | Jerarquía y alineación multi-timeframe explicadas en Day 22. | `HISTORICAL_ONLY` |
| BOS / MSS | Lectura estructural; los rompimientos inferiores pueden ser retrocesos de la estructura superior. | `HISTORICAL_ONLY` |
| OB / FVG / IFVG | Puntos de interés y ejemplos de reacción/entrada. | `HISTORICAL_ONLY` |
| EQH / EQL / BSL / SSL | Pools de liquidez. | `HISTORICAL_ONLY` |
| Fibonacci / Equilibrium / Discount | Confluencias contextuales. | `HISTORICAL_ONLY` |
| SMT Nasdaq / S&P 500 | Divergencia/confluencia entre activos. | `HISTORICAL_ONLY` |
| Trendline liquidity | Liquidez alrededor de líneas de tendencia. | `HISTORICAL_ONLY` |
| News awareness | Cautela en torno a noticias; no hay regla cuantitativa universal formalizada en ese audio. | `HISTORICAL_ONLY; RULE_UNSPECIFIED` |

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
| Day 15 | Gestión de Riesgo | `pYtvoK5y_Uk` | `PENDING_PRIMARY_TRANSCRIPT` |
| Day 17 | Stop Loss y Take Profit | `nDY8aNVU0mA` | `PENDING_PRIMARY_TRANSCRIPT` |
| Day 19 | Cálculo de riesgo y tipos de entrada | `-FO1uJdtWPU` | `PENDING_PRIMARY_TRANSCRIPT` |

La referencia alternativa `q-tkd0tBfeg` corresponde a otro Order Flow Bootcamp/canal y queda excluida como fuente de Fede.

## 6. Herramientas de software, datos y validación

| Bloque | Último estado verificable | Siguiente condición |
|---|---|---|
| Comparador HFD 10s vs MultiAlphas 1m | v2: 20/20; v3: 26/26 pruebas sintéticas; patch v3 aplicado y probado en copia limpia. | Ejecutar con ambos Parquet originales, validar hashes/cobertura y revisar cualquier discrepancia. |
| Reconciliación de datos reales 25-sep | No ejecutada. Los Parquet/CSV originales no aparecen en la Library. | Recuperar fuentes originales y host. |
| Suite completa del repositorio | Diez fallos conocidos pendientes de diagnóstico según checkpoint. | Recuperar el entorno original y reproducir con código de salida/logs. |
| Código/detectores Fede | No se ha podido inspeccionar el repositorio actual en esta continuación. | Acceso al host original y auditoría de Git/working tree. |
| Cohorte B-2026 | 11/11 variantes y 6/6 contextos HTF reconstruidos; 48/48 controles visuales previos aprobados. | Adjudicación manual con paquete original de 35 campos. |
| Eventos adjudicados | 0/6. | No crear señales ni trades antes de adjudicación. |
| P&L / trading real | No validado / deshabilitado. | Solo después de superar todos los gates de evidencia y backtest. |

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
