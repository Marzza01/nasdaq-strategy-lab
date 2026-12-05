# Fede B-2026 - recheck de cronologia con velas MNQ de 10 segundos

Fecha: 2026-12-05

## Resultado principal

La auditoria del 4-dic-2026 no tenia inventariados archivos MNQ de 10 segundos. En la revision actual se encontraron archivos Parquet mensuales para septiembre, octubre y noviembre de 2026. Dos de las tres ambiguedades que antes estaban registradas como penetracion/reclaim en una misma vela de 1m tienen ahora datos de 10s para inspeccion.

- Casos de ambiguedad 1m con archivo mensual 10s: 2/3.
- Secuencias observadas en velas 10s distintas: 1.
- Casos que siguen dentro de una sola vela 10s: 1.
- Caso sin archivo mensual 10s: 1.

## 7 de octubre - secuencia separada en velas de 10s

Nivel: PWH 31,282.75; direccion del candidato: short; ventana: NY AM. La vela de 1m comienza a las 10:25 ET y su cierre queda disponible a las 10:26 ET, que coincide con la marca de disponibilidad registrada en la auditoria anterior.

| Intervalo ET | Open | High | Low | Close | Lectura frente al PWH |
|---|---:|---:|---:|---:|---|
| 10:25:10-10:25:20 | 31,272.50 | 31,279.75 | 31,271.25 | 31,277.25 | cierre previo debajo del nivel |
| 10:25:20-10:25:30 | 31,277.75 | 31,286.00 | 31,276.25 | 31,284.00 | primera barra cuyo high supera el nivel; cierra arriba |
| 10:25:30-10:25:40 | 31,283.75 | 31,286.00 | 31,273.00 | 31,274.50 | primera barra posterior que cierra debajo del nivel |

La penetracion queda localizada dentro del intervalo 10:25:20-10:25:30 y el primer cierre de regreso debajo del PWH se conoce al cierre del intervalo 10:25:30-10:25:40. Son velas 10s distintas: la ambiguedad de orden dentro de la vela de 1m queda reducida a una secuencia observada a resolucion de 10s. No se conocen los timestamps exactos de los trades dentro de cada barra.

## 14 de octubre - la ambiguedad persiste dentro de una vela 10s

Nivel: PDL 30,591.25; direccion del candidato: long; ventana: Asia. La vela de 1m comienza a las 08:35 ET y su cierre queda disponible a las 08:36 ET.

| Intervalo ET | Open | High | Low | Close | Lectura frente al PDL |
|---|---:|---:|---:|---:|---|
| 08:35:30-08:35:40 | 30,614.00 | 30,615.25 | 30,594.75 | 30,594.75 | cierre previo encima del nivel |
| 08:35:40-08:35:50 | 30,594.75 | 30,605.25 | 30,586.25 | 30,602.25 | perfora el PDL y cierra de vuelta encima en la misma barra |

La primera barra 10s que perfora el PDL tambien cierra por encima. OHLC de 10s no permite saber si el minimo ocurrio antes o despues de la recuperacion dentro de esos diez segundos. El orden intrabar sigue sin resolverse.

## 3 de junio - sin cobertura 10s local

No hay archivo mensual para junio de 2026 en la carpeta local de MNQ. La ambiguedad de la vela 1m del 3-jun permanece sin resolver.

## Cobertura de los seis eventos

| Fecha | Archivo mensual 10s | Estado para esta revision |
|---|---|---|
| 2026-06-03 | no disponible | same-bar ambiguity not resolvable from this workspace's available monthly 10-second files |
| 2026-07-31 | no disponible | no ten-second monthly file for this month |
| 2026-08-07 | no disponible | no ten-second monthly file for this month |
| 2026-09-25 | disponible | monthly file exists; this event was already outside the candidate window and is not reclassified |
| 2026-10-07 | disponible | ten-second case audited below |
| 2026-10-14 | disponible | ten-second case audited below |

## Integridad y procedencia

Para ambos minutos auditados se encontraron exactamente seis barras 10s contiguas, separadas por diez segundos. La agregacion de sus OHLCV coincide exactamente con la vela 1m de MNQ_2026_window_bars.parquet (incluido el volumen). Esto comprueba consistencia interna de las dos muestras.

Los Parquet no contienen metadatos key-value de procedencia. created_by identifica PyArrow, no el proveedor de mercado. No se pudo verificar proveedor, contrato/roll ni linaje de adquisicion. Por ello, los resultados son evidencia suplementaria local, no evidencia tick-by-tick ni una fuente independiente ya autenticada.

## Decision

- El 7-oct pasa de same_1m_bar_ambiguous a distinct_10s_bar_sequence_observed, sujeto a la limitacion de procedencia.
- El 14-oct queda como same_10s_bar_ambiguous.
- El 3-jun permanece sin datos subminuto locales.
- El 31-jul sigue siendo el caso previamente documentado con penetracion/reclaim en barras 1m distintas.
- El 7-ago y el 25-sep conservan su condicion de barridos fuera de la ventana candidata; esta revision no los reclasifica.
- No se completa ningun campo manual, no se selecciona modelo, POI, Daily Bias, entry, stop o TP.
- Senales: 0; operaciones de backtest: 0; ordenes reales: 0.

## Archivos de datos

- cme.mnq.bars.10s.2026-09.parquet - 180608 filas; SHA-256 9c5ae7ca3b6e0ed636f421a7e1ad01da26db3a1c0b8a916d2615b5758683da67; metadatos de procedencia embebidos: False.
- cme.mnq.bars.10s.2026-10.parquet - 181438 filas; SHA-256 85fe0e8944059f6110cd3b8bcacb7784abbbf683c61f6818697584a61d342f86; metadatos de procedencia embebidos: False.
- cme.mnq.bars.10s.2026-11.parquet - 157779 filas; SHA-256 27982d03da7384a5ba210edffe3640c29c836ea2cdd331d1bae88ce614d8a2a2; metadatos de procedencia embebidos: False.

El nombre del archivo y la coincidencia OHLCV no bastan para atribuir proveedor o contrato. Se conserva esa limitacion abierta.
