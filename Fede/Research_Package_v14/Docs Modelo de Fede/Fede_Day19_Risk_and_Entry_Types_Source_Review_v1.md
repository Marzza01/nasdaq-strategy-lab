# Fede Esses — Day 19: Calcula Riesgo y Tipo de Entradas — revisión de fuente primaria

- **Video oficial:** [Calcula Riesgo y Tipo de Entradas | Esses Bootcamp Día 19](https://www.youtube.com/watch?v=-FO1uJdtWPU)
- **ID:** `-FO1uJdtWPU`
- **Canal:** Fede Esses
- **Publicación:** 7-mar-2025
- **Duración:** 13:34
- **Transcript:** panel nativo de YouTube (`Mostrar transcripción`), 63 segmentos, 00:00–13:30; cobertura completa del video.
- **Idioma:** español.
- **Procedencia:** `YOUTUBE_NATIVE_TRANSCRIPT; TRANSCRIPT_PANEL_NO_INDIVIDUAL_CREATOR/AUTO_LABEL`. La página muestra `Con doblaje automático` y la sección `Cómo se hizo` indica que se generaron pistas de audio automáticamente para algunos idiomas. El reproductor muestra `Subtítulos no disponibles`, pero eso no significa que el transcript panel no exista. Registrar el proceso de captions como automático/procesado por YouTube según contexto de página, sin afirmar que el panel tenga una etiqueta de procedencia independiente.
- **Calidad:** transcript ASR con errores de reconocimiento en valores numéricos, nombres de instrumentos y terminología. No usar cifras ASR dudosas para cálculo de contratos.

## 1. Alcance de la clase

Fede explica cómo medir el tamaño de una posición y el riesgo en Forex y futuros. Aunque el título dice “tipo de entradas”, en esta clase el contenido operativo se centra principalmente en tipos de órdenes (market/limit), lotes/contratos, cálculo de riesgo, parciales y break-even; no presenta una taxonomía de setups técnicos como IFVG/CSD/BOS.

## 2. Principio de cálculo

El tamaño de la posición depende del riesgo que se desea asumir y de la distancia entre entrada y stop. En Forex intervienen además tamaño del lote, volatilidad y apalancamiento (00:55–01:35). En futuros hay que conocer el valor por punto/tick de cada instrumento y broker (05:55–07:18).

**No existe un valor universal de punto/tick.** Fede dice que depende del broker y del activo. El ejemplo de valor de microfuturos de USD 2 por punto se conserva como dato del instrumento/escenario que muestra en marzo de 2025, no como valor para todo microfuturo ni como dato actual.

## 3. Forex: lotes y herramienta MetaTrader

Fede repasa las unidades estándar de Forex (01:35–02:13):

| Tipo | Lotes | Unidades de moneda base indicadas |
|---|---:|---:|
| Estándar | 1.0 | 100,000 |
| Mini | 0.10 | 10,000 |
| Micro | 0.01 | 1,000 |
| Nano | 0.001 | 100 |

Muestra un ejemplo de venta en EUR/USD y explica que el tamaño calculado se introduce en MetaTrader (02:59–04:19). Recomienda descargar **Position Sizer Calculator** en MetaTrader para introducir entrada, stop y riesgo y obtener el lotaje calculado (04:35–05:31).

**Límite:** el video no identifica publisher, enlace, versión ni si es un producto concreto de MetaTrader 4 o 5. Por ahora el nombre funcional `Position Sizer Calculator` y el entorno MetaTrader quedan confirmados; el producto exacto sigue sin resolver. No atribuirlo automáticamente a un desarrollador externo por coincidencia de nombre.

## 4. Futuros: contratos y medición en TradingView

- Los futuros se miden en contratos, no en lotes Forex (05:39–06:10).
- El valor de cada punto/tick depende del instrumento y del broker (05:55–06:51).
- Fede dice que opera microfuturos en el ejemplo y menciona USD 2 por punto; el nombre exacto del contrato/activo queda ASR-ambiguo (06:36–07:18).
- Explica que TradingView permite medir una posición a partir de la zona de entrada y del stop, mostrando contratos, riesgo en porcentaje y dólares, y ganancia/pérdida potencial (07:18–07:49).
- En un ejemplo con cuenta Apex de USD 50,000 busca aproximarse a 0.5% de riesgo; cuatro contratos quedan cerca del porcentaje objetivo en la configuración mostrada (07:57–08:46). Es un ejemplo contextual, no sizing universal.

**No convertir USD 2/punto ni cuatro contratos en valores por defecto.** La configuración de contratos debe depender del instrumento real, broker, point/tick value y stop de cada trade.

## 5. Tipos de órdenes y gestión de la posición

| Elemento | Qué enseña | Evidencia | Estado |
|---|---|---|---|
| Orden de mercado | Demuestra abrir una posición a mercado en cuenta demo | 09:42–10:47 | `DEMONSTRATED` |
| Orden limitada | Se activa al regresar el precio al nivel elegido; Fede dice que no la usa mucho, pero es válida | 09:10–09:42; 10:47–11:18 | `VALID_BUT_NOT_HIS_PRIMARY_METHOD` |
| Parciales | Muestra cerrar parte de una posición con órdenes limitadas y dividir contratos/unidades | 11:18–12:05 | `DEMONSTRATED` |
| Break-even | Mover el stop a la entrada; comisiones pueden dejar un pequeño neto positivo/negativo | 12:21–13:08 | `EXPLAINED` |

Esta clase no establece que toda entrada de la estrategia de Fede deba ser market o limit. Solo explica las opciones y muestra que usa poco las limitadas.

## 6. Herramientas identificadas

| Herramienta | Función explícita | Estado |
|---|---|---|
| MetaTrader | Plataforma/cuenta usada en la explicación Forex | `CONFIRMED_IN_DAY19` |
| Position Sizer Calculator | Calculadora de lotaje recomendada para MetaTrader | `FUNCTIONAL_NAME_CONFIRMED; EXACT_PRODUCT/PUBLISHER_UNRESOLVED` |
| TradingView position/risk measurement | Medir contratos, riesgo porcentual/monetario y potencial P&L para futuros | `CONFIRMED_IN_DAY19; EXACT_TOOL_NAME_UNVERBALIZED` |
| Apex (empresa de fondeo) | Contexto de cuenta de USD 50k que muestra Fede | `HISTORICAL_ACCOUNT_CONTEXT` |

## 7. Riesgo y números: límites de interpretación

- Fede menciona el objetivo de arriesgar aproximadamente 0.5% en sus operaciones de futuros en el ejemplo (06:43–07:08; 08:06–08:46).
- La cuenta Apex de USD 50k y los cuatro contratos son parte de un ejemplo en pantalla; no son una regla general ni configuran automáticamente la estrategia 2026.
- Los valores exactos de dólares de ganancia/pérdida cambian al mover el stop y el precio; el ASR de varios números está dañado. No reutilizar esos importes.
- El video enseña que la distancia al stop cambia el tamaño de posición; no da una tabla completa de point/tick value por instrumento, comisiones, slippage, redondeo, trailing drawdown ni exposición agregada entre cuentas.
- La referencia anterior a un ejemplo de 1% sobre USD 10,000 que figuraba en extractos parciales antiguos **no aparece en esta transcripción nativa completa**. Dejarla como `OLD_PARTIAL_EXCERPT_NOT_CORROBORATED_BY_FULL_TRANSCRIPT`, no como regla Day 19 confirmada.

## 8. Reconciliación con 2026 y Day 15/45

Day 19 es una clase histórica de marzo de 2025. Aporta herramientas y el principio operativo de calcular lotes/contratos desde entrada, stop y valor de punto/tick. No reemplaza el riesgo de 0.5%–0.7% por operación documentado en la estrategia definitiva 2026, ni resuelve por sí solo el riesgo agregado de cuentas replicadas.

Day 15 y Day 45 siguen siendo fuentes históricas con declaraciones distintas por tipo de cuenta/experiencia; no promediar porcentajes. Day 17 sigue sin captions y, por tanto, la ubicación completa del SL/TP y sus reglas de invalidación/buffer no quedan cerradas. Day 19 mejora el cálculo del tamaño, pero no resuelve todas las entradas, salidas ni la especificación de riesgo agregada.

## 9. Estado final

`DAY19_NATIVE_TRANSCRIPT_COMPLETE; FOREX_LOT_SIZING_WORKFLOW_CONFIRMED; METATRADER_CONFIRMED; POSITION_SIZER_CALCULATOR_FUNCTIONAL_NAME_CONFIRMED; TRADINGVIEW_FUTURES_RISK_MEASUREMENT_CONFIRMED; MARKET_AND_LIMIT_ORDERS_EXPLAINED; PARTIALS_AND_BE_EXPLAINED; POINT_TICK_VALUE_INSTRUMENT_SPECIFIC; HISTORICAL_2025_ONLY; NO_2026_RULE_CHANGED`.