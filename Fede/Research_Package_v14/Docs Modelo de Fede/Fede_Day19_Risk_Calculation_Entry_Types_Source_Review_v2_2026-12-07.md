# Fede ? Day 19: Calcula Riesgo y Tipo de Entradas ? revisi?n consolidada v2

- Video oficial: Calcula Riesgo y Tipo de Entradas | Esses Bootcamp D?a 19
- YouTube ID: -FO1uJdtWPU
- URL: https://www.youtube.com/watch?v=-FO1uJdtWPU
- Publicaci?n: 7-mar-2025.
- Duraci?n: ~13:34; transcript nativo completo 00:00?13:30 (63 segmentos).
- Procedencia: panel nativo de YouTube; ASR con errores num?ricos/terminol?gicos.
- Estado: HISTORICAL_2025_ONLY; NATIVE_TRANSCRIPT_COMPLETE; TOOL/VALUE VISUAL REVIEW PENDING.
- Precedencia: supersede Day19 native transcript v1 and summary v1; se conservan como historial.

## 1. Principio de sizing
El tama?o de posici?n se calcula desde el riesgo monetario permitido y la distancia entre entrada y stop, considerando el valor de pip/tick/punto, lote/contrato y la divisa de la cuenta. No se debe fijar el lotaje o n?mero de contratos sin conocer la distancia al stop.

## 2. Forex: lotes
Fede repasa las unidades de lote (01:35?02:13):
| Tipo | Lotes | Unidades de moneda base |
|---|---:|---:|
| Standard | 1.0 | 100,000 |
| Mini | 0.10 | 10,000 |
| Micro | 0.01 | 1,000 |
| Nano | 0.001 | 100 |

Muestra una venta en EUR/USD y calcula el tama?o que despu?s se introduce en MetaTrader. El pip value depende del par, la divisa de la cuenta y el tama?o de lote.

## 3. Position Sizer Calculator / MetaTrader
En 04:35?05:31 recomienda descargar una herramienta funcionalmente llamada Position Sizer Calculator para MetaTrader, introducir entrada, stop y riesgo y obtener el lotaje calculado.
- MetaTrader como plataforma: CONFIRMED.
- Nombre funcional Position Sizer Calculator: CONFIRMED.
- Publisher, URL, versi?n y si se trata espec?ficamente de MT4 o MT5: UNRESOLVED.
No atribuir el producto a un proveedor por coincidencia de nombre.

## 4. Futuros: contratos y valor por punto/tick
- Los futuros se expresan en contratos, no en lotes Forex (05:39?06:10).
- El valor por punto/tick depende del instrumento y la configuraci?n del broker/plataforma (05:55?06:51).
- En el ejemplo menciona aproximadamente USD 2 por punto para microfuturos (06:36?07:18), pero el nombre exacto del contrato queda ambiguo en ASR.
- El ejemplo de cuenta Apex de USD 50,000 usa cuatro contratos para aproximarse a 0.5% de riesgo (07:57?08:46).

No se puede asignar ese USD 2/punto a MNQ ni deducir NQ = USD 20/punto a partir de esta transcripci?n. Verificar especificaci?n oficial del contrato antes de usar valores en c?digo. No reutilizar importes ASR da?ados.

## 5. TradingView: medici?n de riesgo/posici?n
En 07:18?07:49 muestra que TradingView permite medir una posici?n a partir de entrada, stop y target, con contratos, riesgo monetario/porcentual y P&L potencial.
- Funci?n de medici?n de riesgo/posici?n: CONFIRMED.
- Nombre exacto del dibujo/herramienta: no verbalizado con certeza.
No fijar el nombre Long/Short Position como denominaci?n confirmada del video.

## 6. Tipos de ?rdenes y gesti?n
| Elemento | Evidencia | Estado |
|---|---|---|
| Market order | Demuestra abrir una posici?n en cuenta demo (09:42?10:47) | DEMONSTRATED |
| Limit order | Explica orden pendiente que se activa al regresar al nivel; dice que no la usa mucho (09:10?09:42; 10:47?11:18) | VALID_BUT_NOT_PRIMARY |
| Parciales | Cerrar parte de una posici?n y dividir contratos/unidades (11:18?12:05) | DEMONSTRATED |
| Break-even | Mover stop a entrada; comisiones pueden dejar neto peque?o positivo/negativo (12:21?13:08) | EXPLAINED |

La clase explica market y limit, pero no exige que toda entrada t?cnica de Fede sea de uno u otro tipo. La preferencia verbal es no dejar una limit ciega si no existe confirmaci?n.

## 7. Riesgo y l?mites de interpretaci?n
- Menciona alrededor de 0.5% de riesgo en el ejemplo de futuros y cuenta Apex de USD 50k.
- Cuatro contratos son un ejemplo dependiente del stop y del valor de punto; no son sizing universal.
- Los valores exactos de d?lares que aparecen en el ASR est?n da?ados; no reutilizarlos.
- La clase no ofrece tabla completa de point/tick value por instrumento, comisiones, slippage, conversi?n de moneda, redondeo, trailing drawdown ni exposici?n agregada.
- Un extracto parcial antiguo mencionaba un ejemplo de 1% sobre USD 10,000, pero no aparece en el transcript nativo completo; estado OLD_PARTIAL_EXCERPT_NOT_CORROBORATED.

## 8. Reconciliaci?n con Day15/17 y estrategia 2026
Day19 aporta sizing y herramientas; Day15 aporta variantes hist?ricas de riesgo; Day17 aporta colocaci?n de SL/TP. Ninguna de las tres clases debe mezclarse para crear un riesgo por defecto. La estrategia definitiva 2026 y el c?digo vigente prevalecen. El sizing debe bloquearse si falta el valor de tick/punto o la especificaci?n exacta del contrato.

## Estado final
DAY19_NATIVE_TRANSCRIPT_COMPLETE; FOREX_LOT_TABLE_CONFIRMED; METATRADER_CONFIRMED; POSITION_SIZER_FUNCTIONAL_NAME_CONFIRMED; TRADINGVIEW_RISK_MEASUREMENT_CONFIRMED; MARKET_LIMIT_PARTIALS_BE_EXPLAINED; FUTURES_POINT_VALUE_EXACT_CONTRACT_UNRESOLVED; HISTORICAL_2025_ONLY; NO_2026_RULE_CHANGED.
