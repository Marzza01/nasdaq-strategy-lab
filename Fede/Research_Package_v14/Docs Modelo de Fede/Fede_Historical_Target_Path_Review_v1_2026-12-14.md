# Fede — revisión manual histórica de objetivos y recorrido FVG (Section 562)

Fecha: 2026-12-14. Alcance histórico 2025, revisión geométrica local. No regla operativa nueva.

## Evidencia y delimitación

Se conservan las fuentes previamente contrastadas en Section 560: tbkXsppmGcU (estrategia 2025; recorrido de un FVG y obstáculos), b3J2WrpJVa8 (continuación / rebalance, destino cercano), VKhWcTvovCc (selección de timeframe cuando hay varios FVG) y 4pTAGalGa9U (Dragon Liquidity y primer FVG de al menos 5m en rebalance). Los cuatro VTT es-orig archivados se verificaron por SHA-256 en las pruebas del candidato. No se realizó nueva adjudicación independiente de audio, frames o regla de selección. Ver [contraste histórico de versiones](Fede_Historical_Entry_Version_Crosswalk_v1_2026-12-14.md).

El nuevo módulo `fede_historical_target_path_review.py` no vuelve a implementar los detectores: usa `inventory` para pivotes confirmados, `session_zones`, `ObservedHistory`, `prepare`, `path_counts` y `scan_reference` para FVG y ciclo de vida. Mantiene un único prefijo de minutos contiguos y precios de cuartos de punto exactos.

## Contrato del módulo

| Entrada / salida | Semántica local |
|---|---|
| Catálogo | Pivotes confirmados y FVG disponibles al corte, referencias estables con hash, sin ranking. |
| Selección | Identificador explícito, pivote o FVG y borde lower/upper, sentido, fecha/hora y referencia de evidencia declarada. |
| Ancla | Último cierre conocido al seleccionar; no equivale a fill ni a precio de entrada. |
| Recorrido | Intervalo de intersección positiva entre ancla y objetivo fijo; contacto solo en el borde no se cuenta como recorrido. |
| Cadencias | 1/2/3/5/15m; anclaje al origen del prefijo; menos de tres velas completas se devuelve como inventario no disponible, no cero FVG. |
| Conteos | Geométricos, no contactados y umbral lejano no alcanzado; filas detalladas y contraste independiente con comparador existente. |
| Destino | El FVG elegido se identifica explícitamente y se puede excluir de los conteos de otras zonas; no se infiere que las restantes sean obstáculos confirmados. |
| Cronología | Vista al seleccionar y al revisar, zonas nuevas separadas, observaciones previas invariantes, objetivo original estable. |
| Alcance | Prefijo declarado; no incluye automáticamente zonas de historia externa, ni selección por fuente, claridad visual, autenticación del reloj o elegibilidad. |

El contacto de rango y alcanzar un umbral no son equivalentes (un gap de precio puede atravesarlo sin negociación observada en el rango). Los cierres de barras son nominales y no resuelven orden intrabar. No se cuentan como ejecuciones ni se infiere mitigación o FVG único obligatorio.

## Uso reproducible

El archivo JSON de catálogo contiene `bars` (cada barra con timestamp ISO con zona, open/high/low/close) y `cut` ISO. El catálogo retorna IDs; el archivo de revisión añade `direction` (+1/-1) y `selection` con reference_id, kind, edge, selected_at y evidence_ref. Para pivot, edge debe ser null; para FVG, lower o upper. La revisión puede recibir barras posteriores al corte de selección, pero el corte actual debe coincidir con el fin del prefijo completo.

```powershell
python fede_historical_target_path_review.py catalog_request.json --catalog --output catalog.json
python fede_historical_target_path_review.py review_request.json --output review.json
```

No sobreescribe un archivo de salida existente. El hash final cubre todas las observaciones. No se altera ningún expediente M1/M2/M3, código de ejecución ni informe histórico previo.

## Aceptación focalizada

Candidato exacto: 4e5e9e75b69a84a913f08dd3bc4555abcb353f79. Windows, Python 3.14 (checkout temporal).
- 26/26 métodos ejecutados, 3.869 s, exit 0: nueve nuevos (incluidos cuatro hashes de VTT) y 17 de referencia, bloque y revisión histórica de bloques.
- Smoke de prefijos observados: dos ventanas NY AM y dos Asia PM, primeras dos por sesión en el manifiesto de Section 213. Cintas restauradas verificando su identidad contra el manifiesto. Se usa selección a apertura +15m y revisión a apertura +45m; primer pivote direccional favorable y primer FVG con borde próximo favorable, por cada lado, según el orden del catálogo. Son elecciones mecánicas de fixture, no decisiones de Fede. Se verificaron 16 pares: 8 pivote, 8 FVG, 8 long, 8 short; 8 NY AM, 8 Asia PM. En todos, la vista anterior y observaciones del objetivo al seleccionar permanecieron idénticas con la ampliación del prefijo. Exit 0. Muestra previamente expuesta, no holdout ni validación de rendimiento.

## Límite

Categoría 11 y 12 permanecen PARTIAL; esta herramienta local no confirma el selector de objetivos, la definición de obstáculo ni el umbral de FVG único de Fede. No transfiere la jerarquía junio/agosto 2025 a M1/M2/M3 2026. Sin señales, trades, compras, órdenes o autorización de ejecución.
