# Fede - auditoría de cinco fuentes primarias recuperadas

Fecha: 2026-12-03

## Resultado de adquisición

Se recuperaron y verificaron subtítulos automáticos en español para cinco lecciones del canal oficial previamente identificadas en el proyecto:

| Lección | Tema | Duración | Cues | Video |
|---|---|---:|---:|---|
| Día 18 | Order Blocks | 32:30 | 2.100 | https://www.youtube.com/watch?v=cxOu2bcgDjo |
| Día 22 | Daily Bias | 35:03 | 2.292 | https://www.youtube.com/watch?v=pF3-VLd0Tgg |
| Día 32 | Estructura interna y externa | 22:59 | 1.378 | https://www.youtube.com/watch?v=f6s15gIdifA |
| Día 34 | CISD | 20:09 | 1.270 | https://www.youtube.com/watch?v=9p50OI_ZkOQ |
| Día 38 | Estrategia / setup A+ | 37:59 | 2.350 | https://www.youtube.com/watch?v=VYPi2B-B7aw |

Estado de adquisición: **5/5 disponibles**. El manifest reproducible está en reports/fede_primary_caption_audit_2026-12-03.json; registra bytes, duración, cantidad de cues y SHA-256 por archivo. El script es fede_primary_caption_audit.py, con cinco pruebas unitarias.

Los subtítulos originales no se copiaron al repositorio como texto. Se conservan en reports/_source_caption_temp/ y en el archivo externo ../nasdaq-strategy-lab-source-captions-2026-12-03.zip (5 archivos; SHA-256 656C2A7C74621B9E8454750B14E463097A19887278A12A769DD179ECF064BCBE).

## 1. Día 18 - Order Blocks

**Marcas de tiempo:** 02:57–03:51; 05:58–06:55; 08:16–08:48; 09:58–10:25.

### Evidencia de la lección

- El OB se relaciona con la última vela o serie de velas contrarias antes del cambio de tendencia/desplazamiento.
- La explicación distingue un OB extremo, previo al movimiento completo, de un OB decisional, inmediatamente antes del BOS.
- Para el modelo antiguo de OB de alta calidad, Fede enumera condiciones: dejar una ineficiencia/FVG, liderar a un BOS que produzca MSS, haber tomado liquidez antes de volver a la zona y no haber sido mitigado previamente.
- Después de un uso, la zona deja de ser considerada el mismo punto de interés para una nueva reacción.
- El dibujo del rectángulo y el límite exacto entre cuerpo y mecha no quedan estandarizados de forma inequívoca.

### Matiz temporal importante

La misma lección explica que el enfoque anterior de esperar obligatoriamente el regreso a un OB de temporalidad alta podía producir muy pocas operaciones y hacer perder reacciones válidas en FVG. Fede dice que ya no opera ese enfoque antiguo como condición obligatoria.

**Clasificación:** VERIFIED como descripción histórica del concepto de OB en la lección. PENDING para decidir qué condiciones siguen siendo obligatorias en la estrategia definitiva 2026. No añadir estos filtros antiguos automáticamente al modelo B-2026.

## 2. Día 22 - Daily Bias

**Marcas de tiempo:** 10:21–11:51; 12:46–13:53; 14:45–15:55; 16:36–17:12.

### Evidencia de la lección

- En Daily, PDH y PDL son referencias de liquidez tomadas del máximo y mínimo de la vela diaria anterior.
- PDCC significa el cierre de la vela diaria anterior.
- La lectura compara ese cierre y el desplazamiento conseguido —o fallido— respecto a los extremos del día anterior y otros swings relevantes.
- En premarket se pregunta a qué lado de liquidez tiene más sentido que se dirija el precio; la proximidad por sí sola no es una orden de compra o venta.
- El sweep y la confirmación estructural en temporalidades inferiores pueden aportar la confluencia para continuar o revertir.
- La lección describe liquidez externa diaria como máximos/mínimos relevantes y liquidez interna diaria como FVGs.

**Clasificación:** VERIFIED como explicación de PDH/PDL y PDCC. PENDING para asignar un Daily Bias a cualquiera de los seis eventos: la explicación no reemplaza la adjudicación del gráfico y del contexto de cada fecha.

## 3. Día 32 - Estructura interna y externa

**Marcas de tiempo:** 00:30–01:11; 01:43–02:45; 03:21–04:05; 06:12–06:36.

### Evidencia de la lección

Fede enmarca explícitamente estas definiciones en la temporalidad diaria:

- Liquidez interna: FVG de tres velas dentro del rango diario.
- Liquidez externa: swing high o swing low diario que sea relevante.
- Los ejemplos describen desplazamientos entre liquidez externa e interna y después hacia otro extremo externo.
- Al combinar temporalidades, una zona interna en un marco puede contener movimientos que sean estructura externa en un marco inferior.

La lección también muestra SMT entre NQ y ES como confluencia alrededor de eventos de liquidez externa.

**Clasificación:** VERIFIED como definición diaria expresada en la fuente. PENDING para elegir cuál de los múltiples swings candidatos define el rango externo de cada evento. Los 137 pares geométricos del inventario no se convierten por ello en rangos externos adjudicados.

## 4. Día 34 - CISD

**Marcas de tiempo:** 00:30–01:55; 02:37–02:58; 03:43–04:36; 05:06–06:40; 09:37–09:55.

### Evidencia de la lección

- CISD significa Change in State of Delivery y describe un cambio en el flujo/estado de entrega del precio.
- La secuencia explicada incluye toma de liquidez en un nivel relevante y reversión.
- Fede dice que normalmente marca el cierre de la última vela contraria antes de la primera vela que avanza en la nueva dirección.
- También menciona la apertura de la vela relevante o el cierre de la vela anterior como alternativas. La transcripción no establece una única ancla universal.
- La confirmación requiere que el cuerpo de la vela cierre más allá del nivel; una mecha que solo lo alcance no es suficiente.
- El CISD puede aparecer sin un CHOCH/BOS completo. Por tanto, no se debe etiquetar automáticamente como ruptura estructural confirmada.

Los subtítulos automáticos reconocen el acrónimo de distintas maneras (SIST/SIB/SIS). Se interpreta como CISD por el título de la lección y la expansión hablada del término, no por una coincidencia literal perfecta del acrónimo.

**Clasificación:** VERIFIED para el requisito de cierre corporal y para la relación con la última vela/serie opuesta. PROVISIONAL para el ancla preferida. PENDING para elegir entre cierre, apertura y una posible serie de velas mediante revisión de los gráficos originales.

## 5. Día 38 - Estrategia y setup A+

**Marcas de tiempo:** 03:31–05:04; 08:34–09:59; 15:23–16:46.

### Evidencia de la lección

- Se marcan áreas de liquidez cercanas a la apertura y se espera una toma de liquidez relevante.
- En el camino al objetivo debe existir un único FVG claro. Si aparecen varios, se cambia de temporalidad hasta obtener una lectura clara; no se debe forzar un gap.
- La inversión de un FVG exige un cierre corporal más allá del extremo lejano.
- El esquema descrito combina Daily Bias, sweep relevante, reacción a POI (FVG/OB/Breaker), continuación de estructura, liquidez contraria generada, IFVG, CISD, retesteo de FVG y SMT.
- El presentador lo llama un desglose de ocho pasos, aunque la secuencia hablada enumera más elementos. Se conserva la secuencia, sin inventar un conteo rígido.
- El stop se explica alrededor de la vela del IFVG o de un swing relevante; el objetivo se relaciona con la siguiente liquidez clara. El ejemplo de break-even no define un trigger universal.
- Breaker se nombra como una posible categoría de POI, pero no se explican condiciones completas de formación, invalidación y retesteo.

**Clasificación:** VERIFIED para la regla descriptiva de un FVG claro en el camino y el requisito de cierre corporal del IFVG. PENDING para la claridad visual, la elección del POI y la definición del ciclo de vida de Breaker.

El Día 38 pertenece al material Bootcamp 2025. El video de estrategia definitiva de agosto de 2026 conserva prioridad cuando existan diferencias de horario, riesgo, gestión o modelos.

## Síntesis para el desarrollo

| Área | Lo que la fuente permite afirmar | Lo que sigue pendiente |
|---|---|---|
| OB | Hay condiciones históricas de calidad y distinción extremo/decisional | Aplicabilidad al modelo 2026, límites de zona y selección visual |
| Daily Bias | PDH/PDL y PDCC forman parte de la lectura diaria | Etiqueta por evento y objetivo realmente elegido |
| Estructura | En Daily, FVG es liquidez interna y swing relevante es externa | Selección del swing/rango externo |
| CISD | Sweep/reversión y cierre corporal más allá del nivel | Ancla única y serie exacta de velas |
| Breaker | Se admite como categoría de POI | Formación, invalidación, retesteo y expiración |
| IFVG | Cierre corporal más allá del extremo lejano | Claridad del FVG en el camino y adjudicación del POI |

### Consecuencias técnicas

1. No convertir los criterios históricos de OB del Día 18 en filtros obligatorios de la estrategia 2026.
2. Mantener Daily Bias, rango externo y swings protegidos como decisiones manuales hasta revisar los ejemplos originales.
3. Mantener las cuatro alternativas de ancla CISD en el paquete de revisión; no seleccionar una por conveniencia estadística.
4. No etiquetar las 24 secuencias geométricas de cierre más allá de una zona y reentrada como Breakers.
5. Mantener el filtro de un único FVG claro como requisito de revisión visual, no como un simple conteo automático de zonas geométricas.

## Estado final de esta auditoría

- 5/5 archivos VTT recuperados y con hash verificado.
- 9.390 cues indexados en total.
- 5/5 pruebas del parser aprobadas.
- Suite completa: 878/878 pruebas aprobadas (c?digo de salida 0); git diff --check correcto.
- No se rellenó ninguna decisión manual.
- Cero señales, cero operaciones de backtest y cero órdenes reales.

VERIFIED: procedencia local, disponibilidad de las cinco fuentes, timestamps y descripciones expresadas en los subtítulos.

PROVISIONAL: interpretación de términos donde el reconocimiento automático confunde siglas o vocabulario.

PENDING: validación de los gráficos originales, selección por evento y reglas no explicadas por las fuentes recuperadas.
