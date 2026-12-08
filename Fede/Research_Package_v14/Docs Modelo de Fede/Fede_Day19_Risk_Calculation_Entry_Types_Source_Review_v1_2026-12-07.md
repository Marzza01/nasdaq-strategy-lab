# Fede Bootcamp ? Day 19: Calcula Riesgo y Tipo de Entradas ? revisi?n de captions

- T?tulo: Calcula Riesgo y Tipo de Entradas
- YouTube ID: -FO1uJdtWPU
- Duraci?n: 13:36.36; 794 segmentos.
- Fuente: captions autom?ticos YouTube en espa?ol.
- Estado: HISTORICAL_2025_ONLY; ASR_CONTENT_REVIEWED; TOOL/CONTRACT-VALUE VISUAL CHECK PENDING.

## 1. C?lculo de tama?o de posici?n
La clase explica que el tama?o de la posici?n debe calcularse a partir de:
- Balance de la cuenta.
- Porcentaje o cantidad fija de dinero que se est? dispuesto a arriesgar.
- Distancia entre entrada y stop loss.
- Valor por pip/tick/punto del instrumento y tama?o del contrato/lote.

El tama?o se deriva del riesgo monetario dividido por la p?rdida por unidad de posici?n si se ejecuta el stop. El n?mero de contratos/lotes no debe fijarse sin considerar la distancia al stop.

## 2. Herramientas identificadas
- **Position Sizer Calculator** para MetaTrader (MT4/MT5): la clase muestra/describe un calculador que utiliza balance, riesgo, entrada y stop para devolver el tama?o de lote en Forex.
- **TradingView Long/Short Position tool**: dibuja entrada, stop y target; permite configurar balance/riesgo y muestra exposici?n, riesgo monetario/porcentual y R:R.
- El ponente tambi?n calcula contratos de futuros a partir de la distancia al stop y el valor del punto/tick.

El caption no permite identificar con fiabilidad un proveedor espec?fico del Position Sizer; no inventar una marca o URL.

## 3. Forex: lotes y pip value
En los ejemplos de Forex, el tama?o de lote depende del par, el pip value, la divisa de la cuenta y el stop. No usar una cantidad fija de lotes para todos los pares o balances. El calculador ayuda a evitar calcular a ojo.

## 4. Futuros: contratos y valor por punto
En el ejemplo de Micro Nasdaq (MNQ) menciona aproximadamente 2 USD por punto; el contrato E-mini Nasdaq (NQ) es aproximadamente 20 USD por punto. El tick m?nimo y valor por tick deben confirmarse en la especificaci?n oficial del contrato y plataforma antes de calcular. No trasladar el valor de MNQ a NQ ni a ES.

## 5. Tipos de entrada
La clase contrasta entrada a mercado con ?rdenes limitadas/pendientes. Muestra c?mo colocar una limit en el nivel deseado, pero el ponente aclara que no suele usarla como entrada principal; prefiere ejecutar cuando el precio llega a la zona y confirma el setup. Una limit puede llenar sin confirmaci?n si se deja colocada anticipadamente. La elecci?n de tipo de orden debe mantenerse separada del patr?n t?cnico (IFVG, CISD, FVG retest).

## 6. Gesti?n parcial
Muestra la posibilidad de dividir la posici?n en varios contratos y cerrar una parte en un objetivo, dejando otra parte para un objetivo posterior. Es una opci?n de gesti?n, no una obligaci?n ni una regla universal.

## Reglas hist?ricas registrables
- Calcular tama?o a partir de riesgo monetario y distancia al stop.
- Forex: usar pip value/lote correcto para el par y la divisa de la cuenta.
- Futuros: multiplicar contratos por distancia en puntos y valor por punto/tick.
- MNQ ~2 USD/punto y NQ ~20 USD/punto en los ejemplos; verificar contrato y tick.
- TradingView Long/Short Position tool para visualizar riesgo y R:R.
- Position Sizer Calculator MT4/MT5 para lotaje Forex.
- Market vs limit: Fede prefiere confirmaci?n/entrada ejecutada, no dejar limit ciega sin confirmaci?n.
- Parciales con varios contratos son una variante opcional.

## Lo que Day 19 NO establece
- No proporciona una f?rmula ?nica de lotaje que sirva para todos los pares/contratos.
- No cuantifica comisiones, slippage, spread ni conversi?n de moneda en la calculadora.
- No establece que siempre se deba usar limit o market.
- No define porcentaje de riesgo 2026 ni sustituye el plan de riesgo.
- No valida valores de contrato m?s all? de ejemplos; revisar specs oficiales.

## Tratamiento para el modelo 2026
Este material es clave para el m?dulo de position sizing y tooling. Implementar una funci?n determinista por instrumento con tick/point value, contract multiplier, moneda de cuenta, stop distance, comisiones y riesgo permitido. Separar orden de entrada (market/limit) de la se?al t?cnica. Mantener el sizing bloqueado si faltan especificaciones de contrato.

## Estado
- Caption availability: VERIFIED in 50/50 corpus.
- ASR content review: COMPLETE.
- Position Sizer / TradingView tool: DOCUMENTED_AS_HISTORICAL.
- MNQ/NQ point value: ASR_SUPPORTED; contract spec verification required.
- 2026 promotion: NONE.
