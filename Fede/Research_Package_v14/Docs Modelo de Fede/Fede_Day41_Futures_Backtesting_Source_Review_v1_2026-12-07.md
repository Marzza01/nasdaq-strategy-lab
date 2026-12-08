# Fede Bootcamp ? Day 41: Backtesting estrategia futuros ? revisi?n de captions

- T?tulo: Backtesting estrategia futuros
- YouTube ID: 3k8A7c29MmE
- URL: https://www.youtube.com/watch?v=3k8A7c29MmE
- Duraci?n: 41:29.20; 2,312 segmentos.
- Caption type: YouTube auto-caption, espa?ol.
- Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; CHART/REPLAY_VISUAL_REVIEW_PENDING.

## 1. Backtesting semanal y herramientas
En 04:11?04:23 y 06:55?07:31 presenta su pr?ctica de revisar la semana en TradingView y luego utilizar FX Replay como herramienta m?s completa. Recomienda hacer el an?lisis completo y no omitir confirmaciones que despu?s se usar?n en el trading real. En los ejemplos coloca NASDAQ y el ?ndice correlacionado lado a lado y utiliza horario de Nueva York.

## 2. Evitar hindsight/look-ahead
En 04:24?04:53 dice que el trader debe observar el gr?fico sin saber de antemano qu? trade tom? o qu? ocurri? despu?s, prestando atenci?n al presente del replay. El ejercicio debe reproducir la toma de decisiones en tiempo real, no seleccionar retrospectivamente solo los trades ganadores.

## 3. Proceso top-down
En 07:14?08:35 y 08:40?10:05 realiza el an?lisis:
- Contexto semanal y Daily Bias.
- Previous Day Candle Close y swing highs/lows.
- Estructura 4H/1H y zonas de liquidez.
- FVG/OB/POI y ?reas internas/externas.
- Comparaci?n NQ/ES para SMT.
- Esperar la apertura de 09:30 NY y observar la reacci?n.
- Escalar a 15m y marcos inferiores para confirmar.
- No cambiar el bias si 1H/4H no rompe estructura relevante.

## 4. Mantener el bias mientras no haya invalidaci?n HTF
En 08:49?10:04 explica que, si 1H y 4H no han roto estructura a la baja, contin?a buscando compras en el ejemplo. Una ruptura LTF aislada no basta para cambiar el bias. La direcci?n se actualiza cuando el precio muestra evidencia estructural superior.

## 5. Liquidez, POI y no-trade en el replay
En 10:50?12:28 muestra liquidez de swings, trendline liquidity, FVGs y una posible toma de liquidez. Dice que un d?a puede terminar sin entrada aunque el an?lisis haya sido correcto; el valor del backtest tambi?n es comprobar si hubo o no un setup. En 12:51?13:10 diferencia m?nimos internos de zonas externas realmente relevantes.

## 6. A+ setup y ejecuci?n ilustrada
En 13:00?14:28 describe un ejemplo con reacci?n en FVG de 15m, IFVG en 1m y retesteo de la zona; lo considera una entrada mejor por las confluencias. En 14:14?14:28 el ejemplo incluye IFVG, retesteo y direcci?n de contexto. En 20:00?24:30 (seg?n el replay) muestra otra combinaci?n de sweep, CISD/IFVG y objetivo de liquidez.

En 36:30?37:40 resume un ejemplo con:
- Daily Bias y liquidez relevante.
- Sweep de un swing.
- FVG/POI respetado.
- Liquidez contraria generada.
- IFVG y retesteo de FVG.
- CISD y SMT como confirmaciones.
- Objetivo en liquidez externa/swing.
Lo califica como un setup A+ de su lectura, pero los gr?ficos deben revisarse para validar cada punto.

## 7. Stop, break-even y reentrada
En 06:20?06:37 y 24:00?26:00 muestra stops por debajo del ?ltimo swing low o de la vela que crea el IFVG, seg?n el caso. En 32:20?34:00 describe un ejemplo donde, tras una entrada inicial, el precio alcanza break-even y luego aparece otro IFVG; considera una segunda oportunidad si hay una nueva confirmaci?n. En 38:10?39:31 muestra reentrada despu?s de que el precio respeta OB/FVG y permite ajustar el stop bajo un nuevo punto; la posici?n adicional se presenta con riesgo menor (0.25% frente a 0.5% de la primera) y objetivos diferenciados.

Estos son ejemplos de gesti?n/scale-in, no una regla universal de aumentar posici?n. La suma del riesgo abierto debe reconciliarse con el l?mite diario del plan; no copiar la reentrada sin calcular exposici?n agregada.

## 8. Riesgo y objetivos
En 03:50?04:13 menciona un R:R cercano a 1:2 en un ejemplo. En 37:50?38:00 menciona aproximadamente 1:2.75 en otro. No son targets fijos. Los objetivos se seleccionan en ?reas de liquidez cercanas/relevantes (swings de 5m/15m, highs/lows externos) seg?n el contexto.

## Reglas hist?ricas registrables
- Hacer backtesting semanal en TradingView y/o FX Replay.
- Mantener NQ y ES visibles para SMT.
- Simular decisiones sin conocer el futuro del gr?fico.
- Repetir an?lisis completo semanal/diario/4H/1H/15m/LTF.
- Mantener bias HTF mientras no exista invalidaci?n estructural.
- Registrar tambi?n d?as sin trade.
- Combinar sweep, POI/FVG, IFVG, CISD, SMT, retesteo y liquidez contraria para escenarios A+.
- Comparar stops debajo del ?ltimo swing o de la vela IFVG.
- Probar reentradas solo ante nueva confirmaci?n y calcular el riesgo agregado.

## Lo que Day 41 NO establece
- No define una muestra m?nima ni protocolo formal out-of-sample.
- No cuantifica comisiones, slippage ni divergencias de fills.
- No establece un R:R fijo (1:2 y 1:2.75 son ejemplos).
- No establece que una reentrada al 0.25% sea regla universal.
- No especifica c?mo sumar posiciones abiertas para respetar el l?mite de 1% diario en todos los escenarios.
- No prueba rentabilidad estad?stica del modelo completo.

## Tratamiento para el modelo 2026
Usar como ejemplo de protocolo de backtesting y top-down. Mantener separaci?n entre reglas de entrada y gesti?n de posiciones. La reentrada/scale-in requiere un gate independiente de exposici?n agregada. No importar el 0.25% ni los R:R de ejemplo al contrato 2026.

## Estado
- Caption availability: VERIFIED in 50/50 corpus.
- ASR content review: COMPLETE.
- Weekly replay/top-down process: DOCUMENTED_AS_HISTORICAL.
- Scale-in/re-entry examples: DOCUMENTED; risk aggregation NOT_ESTABLISHED.
- 2026 promotion: NONE.
