# Fede Bootcamp ? Day 26: SMT ? revisi?n de captions

- T?tulo: SMT
- YouTube ID: l568b_-taTY
- URL: https://www.youtube.com/watch?v=l568b_-taTY
- Duraci?n: 19:07.12; 1,152 segmentos.
- Caption type: YouTube auto-caption, espa?ol.
- Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; VISUAL_ADJUDICATION_PENDING.

## Hallazgos

### 1. Definici?n de SMT
En 00:59?01:11 y 04:06?04:47 describe SMT como una divergencia entre activos correlacionados. Si uno toma un m?ximo y el otro no, o uno toma un m?nimo y el otro no, aparece una divergencia que puede aportar informaci?n sobre la reacci?n y el posible sesgo. La clase la trata como factor externo/confluencia, no como indicador independiente.

### 2. Pares e instrumentos que utiliza
- **NASDAQ y S&P 500:** para futuros, son los dos ?ndices que usa como ejemplo principal. Dice que ?l opera NASDAQ y utiliza S&P 500 como confirmaci?n; no necesita operar ambos.
- **DXY:** lo presenta como otro factor externo, pero aclara que no suele utilizarlo tanto para NASDAQ; le resulta m?s ?til a quienes operan EUR/USD, GBP/USD u otros activos correlacionados con el d?lar.
- **EUR/USD y GBP/USD:** ejemplo de pares Forex correlacionados.
- **USD/JPY y GBP/JPY:** menciona otro posible par de comparaci?n.

La selecci?n de activos debe basarse en correlaci?n/contexto; la clase no entrega una tabla completa de pares v?lidos ni una medici?n cuantitativa de correlaci?n.

### 3. Mec?nica de la divergencia
En 04:40?05:21 describe el caso en que un activo toma un high/low que el otro no alcanza. En 06:40?06:52 explica c?mo marcar la SMT entre el extremo que fue tomado en un activo y el extremo comparable que el otro no logr? superar. Los ejemplos posteriores muestran:
- S&P 500 toma un m?ximo y NASDAQ no: divergencia bajista potencial.
- S&P 500 toma un m?nimo y NASDAQ no: divergencia alcista potencial.

Los ejemplos requieren confirmar que se comparan swings equivalentes y el mismo contexto temporal. La delimitaci?n exacta de los puntos debe revisarse visualmente.

### 4. C?mo la incorpora a la operativa
En 05:56?06:14 dice que se centra en un instrumento (NASDAQ) y usa el otro (S&P 500) como confirmaci?n, porque ya conoce bien el comportamiento del activo que opera. En 09:31?10:24 combina SMT con toma de liquidez de 15m y reacci?n en FVG. En 11:16?11:24 plantea esperar un BOS en 15m/1H despu?s de una SMT en m?nimos. En 15:08?16:40 muestra un ejemplo con FVG, SMT a favor de tendencia, BOS y stop por encima del m?ximo que considera protegido.

Por tanto, SMT refuerza una hip?tesis; no reemplaza el contexto HTF, el sweep, el POI ni el gatillo de ejecuci?n.

### 5. Temporalidades y jerarqu?a
En 08:24?08:32 y 10:38?10:53 dice que SMT aparece en m?ltiples temporalidades y que las de marcos superiores ofrecen informaci?n m?s relevante. Tambi?n menciona que puede observarse desde 30 segundos/1 minuto hasta marcos mayores. Recomienda priorizar SMT a favor de la tendencia superior y buscar la confirmaci?n en marcos inferiores. No establece una jerarqu?a fija ni un m?nimo de timeframe.

### 6. No forzar divergencias ni operar contra tendencia
En 12:38?13:24 advierte que una SMT no debe leerse sin conocer qu? quieren hacer las temporalidades mayores; una divergencia LTF puede ser irrelevante si el HTF est? buscando liquidez en esa direcci?n. Dice expl?citamente que el error es forzar SMTs para que el precio reaccione y recomienda buscar divergencias de continuaci?n a favor de la tendencia HTF, no SMTs contra tendencia.

### 7. SMT como referencia temporal y ?protected high?
En 15:31?16:40 describe el m?ximo asociado a una SMT alineada con tendencia, BOS y FVG como un ?protected high? (m?ximo protegido). Le gusta pensarlo as? y coloca, en el ejemplo, el stop por encima de ese high. Aclara que el t?rmino ?failed BOS? y el concepto relacionado los estudi? en otra mentor?a, pero que no los usa actualmente ni los desarrolla en esta clase.

En 17:12?17:36 explica que la SMT no queda protegida para siempre: cuando el precio alcanza el movimiento/objetivo que se buscaba, deja de mantenerse como SMT protegida y el nivel pasa a ser liquidez que posteriormente puede tomarse.

### 8. SMT para gestionar una salida
En 12:00?12:23 dice que, si el activo correlacionado toma un high/low muy relevante antes de que el instrumento operado alcance el TP, puede servir como advertencia para cerrar antes. Sin embargo, aclara que no le gusta hacerlo tan seguido y que la relevancia del nivel importa: un swing de 3m no tiene el mismo peso que un PDL diario. No es una regla autom?tica de salida.

## Reglas hist?ricas registrables
- SMT = divergencia entre activos correlacionados cuando uno toma un high/low y el otro no.
- Para NASDAQ, compara principalmente NQ con S&P 500/ES y opera un solo instrumento; el otro aporta confirmaci?n.
- DXY se menciona, pero Fede dice que no lo utiliza tanto para NASDAQ.
- SMT puede reforzar sweep, FVG, BOS y estructura.
- Las SMT de HTF tienen m?s peso contextual que las de LTF.
- Priorizar SMT a favor de tendencia/continuaci?n; no forzar ni operar divergencias aisladas contra HTF.
- El m?ximo/m?nimo asociado puede considerarse protegido hasta que se complete el movimiento buscado; despu?s pasa a ser liquidez.
- Una SMT en un nivel importante del activo correlacionado puede aportar informaci?n de gesti?n de salida, no una orden autom?tica.

## Lo que Day 26 NO establece
- No define una lista exhaustiva de activos correlacionados ni un coeficiente m?nimo.
- No especifica tolerancia temporal, distancia, ticks o tama?o de la divergencia.
- No define algoritmo para emparejar swings equivalentes entre NQ y ES.
- No convierte cada divergencia en reversi?n; tambi?n se usan SMTs de continuaci?n.
- No define trigger de entrada sin estructura/POI ni regla universal de salida.
- No desarrolla Failed BOS como parte del modelo actual; el ponente dice que no lo utiliza.
- No define formalmente un protected high/low completo fuera de los ejemplos.

## Tratamiento para el modelo 2026
Registrar SMT como confluencia externa entre NQ y ES, con jerarqu?a HTF y uso de continuaci?n, separada de los patrones internos de estructura. No construir un detector ni un gate obligatorio sin validar correlaci?n, sincronizaci?n de velas, swing matching y reglas 2026. No promover Failed BOS ni protected high como m?dulos independientes a partir de esta clase.

## Estado
- Caption availability: VERIFIED in 50/50 corpus.
- ASR content review: COMPLETE for this focused lesson.
- NQ/ES SMT concept: DOCUMENTED_AS_HISTORICAL.
- Swing pairing / protected high visual adjudication: PENDING.
- Quantitative correlation / divergence threshold: NOT_ESTABLISHED.
- 2026 promotion: NONE.
