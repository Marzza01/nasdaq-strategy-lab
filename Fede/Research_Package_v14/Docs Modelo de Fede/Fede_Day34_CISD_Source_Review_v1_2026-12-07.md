# Fede Bootcamp ? Day 34: CISD (Change in State of Delivery) ? revisi?n de captions

- T?tulo: CISD
- YouTube ID: 9p50OI_ZkOQ
- URL: https://www.youtube.com/watch?v=9p50OI_ZkOQ
- Duraci?n: 20:08.84; 1,270 segmentos.
- Caption type: YouTube auto-caption, espa?ol.
- Nota ASR: el t?rmino aparece transcrito repetidamente como ?SIST/SISS/SIB?; el nombre hablado en ingl?s es Change in State of Delivery (CISD).
- Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; VISUAL_ADJUDICATION_PENDING.

## 1. Importancia dentro del modelo
En 00:30?00:36 dice que CISD, junto con IFVG, es una de las confirmaciones m?s importantes que utiliza en su trading. Day 31 ya hab?a incluido IFVG o CISD entre las condiciones que no deben faltar en sus entradas.

## 2. Definici?n conceptual
En 00:50?01:07 lo define como cambio en el estado de entrega del precio/Order Flow. En 04:30?04:37 lo describe como un evento donde el precio barre liquidez en un nivel clave y se revierte r?pidamente. Por tanto, no es solo una vela que cambia de color: la lectura depende del sweep/key level y del cambio posterior en la entrega del precio.

## 3. C?mo traza el nivel
En 01:08?01:15 aclara que no se trata simplemente de la ?ltima vela antes de un cierre de estructura; relaciona el nivel con la apertura de la vela llamada Order Block. En 02:18?02:45 y 03:38?04:23 desarrolla la selecci?n:
- Identificar la ?ltima vela contraria antes del movimiento direccional.
- En algunos ejemplos marcar el cierre de esa vela o la apertura de la vela siguiente, que puede coincidir aproximadamente.
- En otros casos se considera una serie de velas, normalmente dos o tres, que forman el retroceso antes del nuevo impulso.
- La cantidad puede cambiar al escalar timeframe; una vela en 5m puede verse como varias en 3m.

En 05:00?05:10 repite que se marca el cierre de la ?ltima vela contraria o la apertura de la siguiente. La frontera exacta (open/close y vela/serie) requiere revisar los gr?ficos y no debe codificarse como una coordenada universal a partir de captions.

## 4. Confirmaci?n: cierre del cuerpo m?s all? del nivel
En 05:10?05:36 espera que el precio cierre por encima del nivel en el ejemplo alcista y especifica que debe cerrar con el cuerpo, no basta con alcanzarlo. La l?gica es sim?trica para el movimiento bajista: el cuerpo debe cerrar por debajo del nivel correspondiente. Una mecha que solo toca/atraviesa no confirma por s? sola el CISD descrito.

## 5. CISD frente a CHoCH/MSS
En 05:51?06:58 compara CISD con CHoCH/MSS:
- Pueden parecer similares, pero CISD suele aparecer antes.
- CISD depende de un nivel clave y de la toma/reversi?n de liquidez.
- CHoCH se forma cuando existe una ruptura clara de estructura/swing high o swing low.
- Puede existir CISD sin que se forme un CHoCH/BOS completo.

En 09:37?09:54 muestra un ejemplo donde s? aparece CISD pero todav?a no hay ruptura de estructura. Por tanto, no deben fusionarse en un ?nico detector ni exigir CHoCH para etiquetar CISD.

## 6. Secuencia de entrada ilustrada
En 05:59?06:11 presenta un ejemplo de venta: CISD, retroceso a FVG o al propio nivel CISD y entrada. En 10:14?10:19 menciona a?adir otra confirmaci?n como generaci?n de liquidez, IFVG o SMT. En 10:40?10:54 muestra una entrada despu?s de sweep + IFVG, con stop por encima del ?ltimo high y objetivo en el primer low cercano; es un ejemplo de R:R, no regla universal.

En 11:13?11:53 dice que CISD tambi?n puede aportar como confluencia para una compra y que, junto con IFVG, sweep y SMT, le da claridad en d?as confusos. En 13:36?14:08 muestra sweep de un m?ximo, CISD en 5m y retroceso a una zona/IFVG para ejecutar. En 15:16?15:32 explica que, tras detectar CISD en 5m, escala a marcos menores para buscar IFVG o CISD; ambas confirmaciones pueden servir.

## 7. Temporalidades
En 09:14?09:18 afirma que el mercado es fractal y CISD puede observarse en todas las temporalidades. En los ejemplos usa 5m como marco de lectura y escala a 1m/menores para afinar IFVG o una confirmaci?n adicional. No establece una jerarqu?a obligatoria ni un timeframe m?nimo.

## 8. CISD y contexto de tendencia
En 16:19?16:30 combina bias, toma de liquidez, respeto del CISD y posible IFVG. La clase no propone usar un CISD aislado contra la direcci?n superior. Se debe leer con bias, key level, sweep y confluencias; no forzar cada cambio de vela como se?al.

## Reglas hist?ricas registrables
- CISD = cambio en el estado de entrega/Order Flow, a menudo despu?s de sweep de liquidez en un nivel clave y reversi?n r?pida.
- El nivel se toma de la ?ltima vela contraria o serie de velas antes del nuevo impulso; se marca en close/open seg?n el ejemplo.
- La confirmaci?n exige cierre del cuerpo m?s all? del nivel; tocarlo con mecha no basta.
- CISD puede aparecer antes de CHoCH/MSS y sin ruptura estructural completa.
- Despu?s del CISD puede buscarse retroceso a FVG o al nivel CISD para ejecutar.
- IFVG, sweep y SMT pueden aportar confluencia adicional.
- Se puede detectar en varias temporalidades; el ejemplo usa 5m y refina en LTF.
- Fede lo presenta como una de sus confirmaciones principales junto con IFVG.

## Lo que Day 34 NO establece
- No fija un algoritmo universal para elegir una vela o serie de velas.
- No resuelve de forma definitiva open vs close como nivel en todos los escenarios.
- No cuantifica el tama?o del cuerpo, displacement, distancia ni tolerancia del cierre.
- No define timeframe obligatorio, ventana temporal ni frecuencia.
- No convierte CISD en entrada aut?noma; los ejemplos usan sweep, bias y FVG/IFVG.
- No define SL/TP/riesgo universal ni una estad?stica de desempe?o.

## Tratamiento para el modelo 2026
CISD debe mantenerse como patr?n/confirmaci?n separado de BOS/CHoCH y separado de IFVG. Day31 lo incluye como alternativa necesaria junto con IFVG; Day34 desarrolla su mec?nica hist?rica. Antes de codificarlo, adjudicar open/close, vela/serie, cuerpo vs mecha y sincronizaci?n multi-timeframe con ejemplos visuales y fuentes primarias 2026.

## Estado
- Caption availability: VERIFIED in 50/50 corpus.
- ASR content review: COMPLETE for this focused lesson.
- CISD concept: DOCUMENTED_AS_HISTORICAL.
- Body-close confirmation: ASR_SUPPORTED; VISUAL_VERIFICATION_PENDING.
- Level anchor (open/close, candle/series): NOT_FULLY_SPECIFIED.
- 2026 promotion: NONE.
