# Fede Esses — extracción del video IFVG, Bootcamp Día 28
Fecha: 2026-11-28

## Fuente y calidad
- Video del canal oficial Fede Esses: https://www.youtube.com/watch?v=NTnjdu_rwWI
- Título: `Inverse Fair Value Gap | Esses Bootcamp Día 28`.
- Duración del video: 15:54 (la transcripción marca 15:55).
- Transcripción obtenida de los subtítulos mediante 2outube: https://2outube.com/watch?v=NTnjdu_rwWI
- La página marca la transcripción como generada automáticamente / susceptible de errores. Se conservan timestamps para poder contrastar cada punto con el video original. No es una transcripción revisada por el creador.

## Reglas y explicaciones que Fede expresa en esta lección

### 1. Definición del FVG y su inversión
- Un FVG se forma con tres velas: la primera y la tercera dejan un espacio sin solapamiento entre sus mechas.
- El FVG se considera invertido cuando una vela posterior atraviesa la zona y **su cuerpo cierra más allá del gap**. Un simple toque o llenado por mecha no basta.
- Al invalidarse, la zona que antes funcionaba como soporte/resistencia puede actuar en sentido contrario.
- Referencias en el video: 1:28–2:33, 11:08–12:25 y 12:56–13:32.

### 2. Por qué usa IFVG
Fede explica que el FVG clásico exigía esperar un retroceso al gap; el mercado no siempre regresaba y se perdían movimientos. El IFVG permite considerar la entrada cuando el gap queda invalidado, en vez de esperar exclusivamente que sea respetado.
- Referencia: 3:04–4:03.

### 3. No es una señal aislada
Fede advierte que el IFVG necesita contexto de varias temporalidades y una toma de liquidez previa. La lección enseña el concepto, no la estrategia completa; él mismo dice que explicará la estrategia más adelante.
- Referencias: 4:03–5:07 y 15:22–15:50.

### 4. Un solo FVG claro en el camino hacia la liquidez
- Para su modelo de entrada, busca un único FVG claro entre el precio y la liquidez objetivo.
- Si aparecen varios FVG en el camino, propone cambiar de temporalidad para buscar una lectura más limpia.
- Si no encuentra una zona única y clara en ninguna temporalidad, el escenario no cumple la condición que describe.
- Repite que no se debe forzar el patrón y que debe poder identificarse con claridad al alejar el gráfico.
- Referencias: 7:17–8:18, 9:29–10:37 y 13:32–14:44.

### 5. Temporalidades
Fede describe el mercado como fractal y dice que el concepto puede analizarse en distintas temporalidades. Muestra ejemplos en 5 minutos y cambia entre 5M, 3M, 2M y 1M para buscar claridad; no fija una única temporalidad universal en esta lección.
- Referencias: 4:34–5:07 y 9:29–10:02.

### 6. Entrada, stop y objetivo
- En los ejemplos, la entrada se considera después del cierre que invalida el FVG.
- Menciona como referencias de stop el extremo de la vela que crea el IFVG o el swing relevante (máximo/mínimo) que invalida la idea.
- Los objetivos se orientan hacia el máximo/mínimo o zona de liquidez relevante más cercana.
- No da un stop fijo de 20 puntos, un target fijo de 30 puntos ni una comisión; esos eran supuestos de ingeniería del backtest, no reglas de Fede.
- Referencias: 6:47–8:18 y 10:37–11:08.

### 7. Continuación y reversión
La lección muestra IFVG como entrada tanto para reversión después de una toma de liquidez como para continuación de una tendencia, siempre que exista contexto y expansión apropiados. Fede señala que una vela con mecha opuesta pequeña puede apoyar expansión; con una mecha opuesta grande, puede ser necesario esperar la siguiente vela de temporalidad superior.
- Referencias: 6:16–7:17 y 7:44–9:28.

## Lo que esta lección NO especifica por completo
- La definición mecánica del Daily Bias y cómo combinar 4H/1H/15M.
- Cómo seleccionar los niveles de liquidez (swing, PDH/PDL, EQH/EQL, Asia/London) y distinguir el swing principal de inducement.
- La definición formal del CISD y su relación exacta con el IFVG.
- La definición exacta de SMT, temporalidad de validación y si solo añade confluencia.
- Ventanas horarias, noticias, límites diarios, tamaño de posición, parciales y reglas completas de salida.
- La secuencia final de la estrategia 2026, que puede diferir del Bootcamp 2025.

## Diferencia con nuestros prototipos B

| Regla de esta lección | `backtest.py` | `mnq_multiday.py` |
|---|---|---|
| FVG de tres velas | Sí, aproximado por OHLC | Sí, aproximado por OHLC |
| Inversión con cierre de cuerpo a través de la zona | Sí, cierra más allá del borde | Sí, cierra más allá del borde |
| Toma de liquidez previa | No como condición de la señal base | Sí, con lookback de 10 barras, pero es una hipótesis simplificada |
| Un único FVG en el camino a la liquidez | No | No |
| Elegir temporalidad según claridad | No | No |
| Sesgo HTF / Daily Bias | No | No |
| CISD validado | No | No |
| Stop por swing/vela IFVG y target de liquidez | No; stop/target fijos del motor | No; stop/target fijos del motor |

## Decisión de ingeniería
1. Mantener intactos los resultados históricos de los prototipos actuales; no reetiquetarlos como estrategia Fede.
2. Crear una rama/candidato separado que implemente la regla de un solo FVG en el camino a la liquidez, pero solo después de especificar cómo se identifica el target de liquidez y cómo se resuelve el contexto HTF.
3. Extraer primero las lecciones Día 22 (Daily Bias), Día 26 (SMT), Día 34 (CISD), Día 37 (no-trade), Día 38 (estrategia completa), Día 41 (backtest de futuros) y Día 47 (top-down).
4. Contrastar el video `Mi estrategia DEFINITIVA de trading para 2026` con el Bootcamp 2025 antes de congelar reglas.

Estado: primera lección técnica primaria transcrita y convertida en reglas con timestamps; transcripción automática pendiente de contraste visual/auditivo en cualquier punto ambiguo. No se modificó la lógica de trading ni se usó dinero real.
