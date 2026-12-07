# Protocolo de reconciliación de fuentes — Fede B-2026

## Motivo

La revisión del 25-sep-2026 utilizó dos datasets independientes:

- HFD: barras MNQ de 10 segundos (`data/mnq/cme.mnq.bars.10s.2026-09.parquet`).
- MultiAlphas: barras MNQ de 1 minuto derivadas en `data/derived/fede_full_session/MNQ_2026_window_bars.parquet`, según `fede_full_session_data.py`.

La agregación OHLCV de HFD a 1 minuto no se debe asumir idéntica a MultiAlphas. Antes de combinar cronologías, se debe comparar el mismo minuto usando el timestamp UTC de inicio.

## Entregables preparados

- `fede_b2026_10s_1m_source_reconciliation.py`: compara el día 25-sep, produce CSV de día completo, CSV de ventanas relevantes, JSON y Markdown.
- `test_fede_b2026_10s_1m_source_reconciliation.py`: pruebas sintéticas de coincidencia exacta, minuto incompleto, discrepancia OHLCV y barra 1m ausente.

## Ventanas de interés

- 01:30–01:34 ET: primera penetración del PDH.
- 02:05–02:10 ET: contacto del candidato POI 4H.
- 09:00–09:35 ET: preapertura, apertura NY y disponibilidad del IFVG 1m.

## Reglas de interpretación

1. Agregar las seis barras 10s sin interpolar: open inicial, high máximo, low mínimo, close final y volumen sumado.
2. Unir por timestamp de inicio de minuto en UTC.
3. Marcar como incompleto cualquier minuto sin seis barras 10s contiguas.
4. No compensar offsets de precio automáticamente.
5. Reportar por separado minutos sin contraparte, incompletos y con discrepancias.
6. Aunque OHLCV coincida, esto no autentica por sí solo el contrato, el proveedor ni la relación con el video de Fede.
7. Ningún resultado adjudica M1/M2/M3 ni crea una señal.

## Validación local del comparador

Las catorce pruebas sintéticas pasaron con warnings tratados como errores. Cubren coincidencia OHLCV, minuto 10s incompleto, discrepancia OHLCV, barra 1m ausente, minuto 10s ausente, timestamps duplicados en ambas fuentes, discrepancia solo de volumen, conversión ET→UTC, rejilla 10s desfasada, límites de ventanas de foco, timestamps nulos en ambas fuentes y escritura de informes bajo el root indicado. La compilación sintáctica de ambos archivos Python también pasó. Esto valida el comparador con fixtures sintéticos; no valida los Parquet reales.

## Limitación de integración

El equipo remoto que contiene el repositorio sigue offline. El equipo alternativo online no se ha tratado como sustituto. Estos archivos se prepararon y validaron fuera del repositorio; todavía no se copiaron al repositorio, no se ejecutaron contra los Parquet reales y no se creó commit.


## Revisión estática adicional — 6-dic-2026

Se corrigieron tres problemas del script local de reconciliación:

1. El directorio `reports` se creaba respecto al directorio de trabajo del proceso y no respecto al `root` recibido. Ahora se crea bajo `root/reports`.
2. Los límites de las ventanas de foco excluían el último minuto documentado. Ahora los intervalos incluyen los minutos de cierre especificados: 01:30–01:34, 02:05–02:10 y 09:00–09:35 ET.
3. Los timestamps nulos podían quedar fuera del filtro de fecha y desaparecer silenciosamente. Ahora el script falla explícitamente si cualquiera de las fuentes contiene timestamps nulos/invalidables.

**Validación local del comparador:** 14/14 pruebas sintéticas aprobadas, con warnings tratados como errores. También se comprobó la compilación sintáctica de ambos archivos Python. Ruff no está disponible en este entorno. No se ejecutó la suite completa del repositorio ni la comparación con los Parquet reales.
