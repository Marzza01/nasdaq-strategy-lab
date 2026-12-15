# Equilibrium / Quarter Theory / Midnight Open — revisión histórica conjunta (Section 553)

Fecha: 2026-12-14. Alcance HISTORICAL_2025_ONLY. Código 5018e95093e8b30555a6ad094c1787192380750a.

## Fuentes y alcance

- Day20, r9pRDYLd-rY (1146 segmentos): VTT SHA256 659754664472d3b84976764a10d6c563608a44874357e4b160348dfe93da8582; TXT dba15a5b0a15c4710bfee7c50db047a4f5c65b186d89dfb81824ba53a5cc7900.
- Day30, LKD0vQlI1yQ (974 segmentos): VTT SHA256 7b1d3f7c43eab4b18967a6e3ce8d314721bbd5845d22960f21b87e09c68b261c; TXT 985b6283ebb3538b7694bdbc9cae4211cbb287cc96b5eff04533d3e778251790.
- Ambos VTT/TXT reabiertos en ZIP Bootcamp original y contrastados con índice y hashes fijados. Captions automáticos de la misma pista, no audio o imagen humana independiente.
- TFO, rYrrDLdnge4, informe reports/fede_killzone_pivots_primary_caption_review_2026-12-03.json: segmentos recuperados de 06:00–06:35 reabiertos; el informe registra SHA256 VTT 95d2690118fe0ac12c1124fb1c426339734ce37cfdeb04c113eff73e257e0c07. No se recuperó de nuevo el VTT original TFO ni se verificó visualmente el indicador.

| Fuente y tramo | Evidencia | Límite |
|---|---|---|
| Day20 00:10–01:50; 13:05–13:35; 16:20–16:55 | Equilibrium 50%, estructura primaria, actualización de rango tras quiebre estructural, confluencia no universal. | Selector exacto de swings/BOS y tolerancia no establecidos. |
| Day30 01:15–02:34 | Cuartos anuales, semanas 1–4 del mes y lunes–jueves; viernes fuera del ciclo semanal descrito. | Ancla mensual y quinta semana no definidos; no equivale a prohibición intradía de viernes. |
| Day30 05:48–07:10 | True Open es apertura Q2; ejemplo NY AM 07:30, ventas encima/compras debajo. Describe expectativas de Q1/Q2 y confluencia, con lenguaje de uso ocasional y filtro. | No clasificador universal de fase, no regla de igualdad ni transferencia a 2026. |
| Day30 09:05–10:04 y 15:00–15:30 | Secuencia ilustrativa de acumulación/manipulación/distribución/retroceso y ejemplo de noticia. | No prueba predicción, frecuencia fija ni obliga a operar. |
| TFO 06:00–06:35 (segmentos archivados) | Midnight Open es línea desde 00:00 NY; encima contexto posible de venta, debajo compra. No determina dirección diaria. | No equivale a Q2; no presets exactos, no paridad vendor ni uso actual certificado. |

Se preservan los comparadores históricos 427, 442 y 426. No se deduce nueva política 2026; no se crea otro inventario geométrico.

## Implementación local

fede_historical_confluence_review.py combina los tres comparadores existentes sin modificar sus archivos ni informes. Solicitud explícita: market (instrumento, contrato fechado, feed_id), day civil NY, cut de minuto, bars (OHLC exactos y known_at), windows de killzone explícitas y selection opcional (selected_at, evidence_ref, side, timeframe, width, low_id, high_id, poi_id).

La entrada valida precios en ticks, minutos ordenados sin duplicados y recepción posterior o igual al final de vela. Solo usa barras recibidas al corte; permite lag/gaps en el contexto de tiempo. No toma una apertura cercana ni usa un último cierre distinto del minuto inmediatamente anterior al corte. La salida separa apertura NY 00:00 y Q2 de cada sesión teórica, informa sus relojes de recepción y deja las relaciones independientes, incluso si discrepan. Las marcas de geometría de los comparadores hijos son finales nominales de barra, no prueba de recepción histórica. El hash del prefijo recibido incluye OHLC y known_at. Los días DST no soportados por 442 dejan Quarter Theory no disponible sin suprimir Midnight Open; no se inventa una sesión teórica. Ventanas de killzone declaradas, sin paridad TFO.

Equilibrium reproduce la selección en un prefijo completo recibido hasta selected_at; exige las referencias disponibles en ese corte. Revisa las mismas referencias al corte final solo si el prefijo completo y su origen coinciden; de lo contrario conserva selección y muestra revisión actual no disponible. No reelige swings tras BOS; el cambio de rango requiere selección manual nueva. No se infiere fase, dirección diaria, score combinado, elegibilidad, señal u orden.

Uso: `python fede_historical_confluence_review.py request.json --output review.json`. Exportación reproducible y exclusiva.

## Validación

6 nuevas pruebas: integridad Day20/30 y extracto TFO, independencia de aperturas en conflicto, recepción tardía/ausencia, DST, selección Equilibrium anterior al corte y protección de datos no recibidos, entrada exacta/exportación. 12/12 focalizadas junto a 6 pruebas anteriores de 442/426. Primer fixture Equilibrium carecía de un par válido de pivotes: se corrigió la muestra sintética y se repitió aceptación sin alterar reglas de selección. Resultados de regresión acumulada en Issue #1. No se reproduce un mercado original ni audio/imagen de la lección; quedan pruebas de archivo y dependencia externa pendientes. No se promueve la categoría compuesta a certificación general.
