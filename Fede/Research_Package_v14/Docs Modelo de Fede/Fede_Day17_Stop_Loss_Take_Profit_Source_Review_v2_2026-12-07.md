# Fede Bootcamp ? Day 17: Stop Loss y Take Profit ? revisi?n consolidada v2

- T?tulo: Stop Loss y Take Profit
- YouTube ID: nDY8aNVU0mA
- Duraci?n: 29:18.96; 1,898 segmentos.
- Fuente: captions autom?ticos YouTube en espa?ol; se conserva la auditor?a v1 y se consolida con la matriz de gesti?n de riesgo y el backtesting.
- Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; CHART_VISUAL_ADJUDICATION_PENDING.

## 1. Stop loss: invalidaci?n estructural, no distancia arbitraria
La clase presenta el stop como el nivel en el que la hip?tesis del trade deja de ser v?lida. En sus ejemplos, las alternativas incluyen:
1. Detr?s del ?ltimo swing relevante (low para long, high para short).
2. Detr?s de la vela que crea el IFVG, cuando ese es el nivel que invalida la entrada.
3. Detr?s del l?mite de la zona/POI, si la estructura del setup lo requiere.

La elecci?n depende del setup y del timeframe que define la invalidaci?n. El stop m?s estrecho puede mejorar R:R, pero tambi?n puede ser alcanzado por ruido; el stop m?s amplio reduce tama?o de posici?n si el riesgo monetario se mantiene fijo.

## 2. Take profit: liquidez relevante
El objetivo principal de los ejemplos es la siguiente zona clara de liquidez (swing high/low, niveles relevantes de 5m/15m o liquidez externa). No impone un R:R fijo para todos los trades. Si el objetivo est? demasiado cerca para el stop requerido, el trade puede no tener calidad suficiente y se debe abstener o esperar una mejor entrada.

## 3. Break-even y gesti?n
El material muestra mover a BE cuando el precio ha confirmado avance estructural o ha superado un nivel relevante; no establece un n?mero R universal para hacerlo. Mover a BE demasiado pronto puede sacar al trader de operaciones que luego contin?an. La decisi?n debe estar vinculada al plan de gesti?n y no a miedo a perder una ganancia flotante.

## 4. Parciales y contratos
En ejemplos con varios contratos se puede cerrar una parte en el primer objetivo y dejar el resto hacia una zona de liquidez posterior. La cantidad de contratos y los parciales son ilustrativos; no hay un porcentaje universal de salida parcial.

## 5. Riesgo constante y tama?o de posici?n
El tama?o debe calcularse desde el riesgo monetario y la distancia al stop. Si se ampl?a el stop, se reduce el tama?o; no se debe mantener el mismo n?mero de contratos aumentando el riesgo sin darse cuenta. Day19 describe herramientas de sizing y Day15/31/38 el snapshot hist?rico de riesgo.

## Reglas hist?ricas registrables
- SL detr?s de swing/IFVG/POI que invalida el setup.
- TP en la pr?xima liquidez relevante.
- BE despu?s de confirmaci?n/avance estructural, no por un R fijo.
- Parciales posibles con varios contratos.
- Ajustar tama?o al stop para mantener riesgo monetario constante.
- Si el target no compensa el stop, no forzar la operaci?n.

## Lo que Day17 NO establece
- No fija una distancia en puntos/ticks universal para SL.
- No fija un R:R universal ni un target obligatorio.
- No fija BE en 1R/2R para todos los setups.
- No determina porcentaje de parciales obligatorio.
- No cuantifica buffers de swing/IFVG ni ruido por timeframe.
- No resuelve visualmente todas las fronteras de vela/IFVG.

## Tratamiento para el modelo 2026
Mantener stop/target como funciones de invalidaci?n estructural y liquidez, y separar la selecci?n de stop de la posici?n/tama?o. Backtestear alternativas de stop (vela IFVG vs swing) por setup y timeframe. No automatizar BE/parciales hasta que el contrato 2026 y las pruebas especifiquen condiciones exactas.

## Estado
- Caption availability: VERIFIED in 50/50 corpus.
- ASR content review: COMPLETE.
- Stop/TP variants: DOCUMENTED_AS_HISTORICAL.
- Visual swing/IFVG boundary: PENDING.
- 2026 promotion: NONE.
