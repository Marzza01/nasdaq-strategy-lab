# Insumos de contexto Fede 2026 — 2026-11-28

## Objetivo
Preparar datos causales para el candidato B-2026 sin inventar una etiqueta alcista/bajista ni generar entradas antes de cerrar las reglas ambiguas.

## Archivos derivados creados

| Archivo | Filas | Contenido |
|---|---:|---|
| `MNQ_daily_context.parquet` | 132 | OHLCV diario por trading date, PDH/PDL/PDCC de la sesión anterior, rango y posición de cierre, dirección previa y niveles de la semana anterior completada. |
| `MNQ_htf_snapshots.parquet` | 264 | Dos instantáneas por día (08:00 y 09:30 ET) con la última barra completa de 4H, 1H y 15M disponible en ese instante. |
| `MNQ_2026_window_bars.parquet` | 23.760 | Velas 1m de las ventanas 08:00–09:30 ET y 09:30–11:00 ET, etiquetadas por sesión. |
| `NQ_ES_1m_common.parquet` | 181.432 | NQ y ES unidos únicamente por timestamps comunes para investigación SMT; no hay forward-fill ni interpolación. |

Los Parquet están en `data/derived/fede_full_session/`. La carpeta `data/` está excluida de Git; se regeneran con los scripts y los CSV locales.

## Controles de causalidad
- Daily context usa `shift(1)` para PDH/PDL/PDCC; no usa el high/low/close de la sesión actual para construir el contexto previo.
- Previous Week se calcula por semana ISO y se desplaza una semana completa antes de unirlo a cada día. Hay 128 días con semana previa disponible; la primera semana del dataset no tiene semana anterior.
- Los snapshots HTF incluyen solo barras marcadas completas cuyo `bucket_end` sea menor o igual al momento de apertura de la ventana.
- En Asia 08:00, el último 4H completo disponible termina a las 06:00; el 1H y 15M más recientes terminan a las 08:00.
- En NY AM 09:30, el último 4H completo sigue terminando a las 06:00; el 1H termina a las 09:00 y el 15M a las 09:30.
- Cada ventana tiene exactamente 90 barras por sesión: 11.880 Asia y 11.880 NY AM.
- Las comparaciones NQ/ES usan inner join por timestamp. Los ocho timestamps no compartidos se excluyen, no se rellenan.

## Qué NO hace este módulo
- No decide Daily Bias alcista/bajista. Solo expone sus insumos previos.
- No identifica swings, protected highs/lows ni la dirección de SMT a partir del activo que barrió el nivel.
- No selecciona automáticamente el ancla CISD.
- No detecta el FVG único en el camino a liquidez ni clasifica las tres variables de entrada 2026.
- No genera señales ni simula operaciones.

## Comandos
```powershell
py -3 fede_full_session_data.py
py -3 fede_context_features.py
py -3 -m unittest test_fede_full_session_data.py -v
py -3 -m unittest test_fede_context_features.py -v
```

## Siguiente paso
Validar visualmente en ejemplos oficiales el swing que se compara en SMT y el nivel exacto del ancla CISD. Después implementar B-2026 como candidato separado, usando los snapshots como contexto y los dos conjuntos de ventanas como marcos de ejecución. Mantener B-2025 congelado como baseline.

## Manifiestos B-2026 (2026-11-28)
- `reports/fede_b2026_candidate_review_manifest_132.csv`: 264 filas de contexto, 256 completas y 8 con contexto diario/semanal previo incompleto. Etiquetas estrategicas vacias.
- `reports/fede_b2026_event_review_candidates_132.csv`: 41 pares estructurales sweep/IFVG; 24 fechas; contexto HTF event-time completo en las 41 filas. No son senales ni trades.
- `FEDE_B2026_CANDIDATE_ENGINE_2026-11-28.md`: reglas, limitaciones, candidatos prioritarios y puertas pendientes.


## Revision visual B-2026
- `fede_b2026_visual_review.py` crea 25 graficos SVG de casos seleccionados con seis semanas, doce sesiones diarias previas y paneles 4H/1H/15m causales al IFVG.
- `reports/fede_b2026_visual_review/fede_b2026_event_temporal_audit_41.csv` documenta la edad del IFVG al sweep para los 41 pares: 16 posteriores, 14 con 0-15m, 3 con 15-60m y 8 con mas de 60m.
- `reports/fede_b2026_visual_review/fede_b2026_visual_annotations_template.csv` conserva vacias las etiquetas Daily Bias, dia apto, POI, target, FVG claro y modelo. No se infiere una clasificacion automatica.
- `reports/fede_b2026_visual_review/fede_b2026_multitimeframe_sweep_clusters_28.csv` agrupa 28 sweeps unicos; 9 muestran IFVG en mas de una temporalidad (22 pares): 4 grupos frescos, 1 dentro de 60m, 2 mixtos y 2 antiguos (>60m). Es un descriptor, no un filtro obligatorio.
- `reports/fede_b2026_visual_review/fede_b2026_htf_context_matrix_25.csv` exporta OHLC de las ultimas tres velas completas de 4H/1H/15m y PDH/PDL/PDCC/PWH/PWL/prev-week close por caso. Direccion y close-position son descriptores, no bias.
- `reports/fede_b2026_visual_review/index.html` es la galeria local. Los casos con IFVG antiguo se revisan, no se descartan, porque la fuente no establece una edad maxima universal.
