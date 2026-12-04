# Fede B-2026 - auditor?a de cobertura del contexto HTF

Fecha: 2026-12-03

## Resultado VERIFIED

Se compararon los cinco paneles de contexto de los seis SVG de revisi?n al IFVG con las barras completadas disponibles en los Parquet de MNQ y el mismo constructor de contexto utilizado por la galer?a. Los conteos de los 30 paneles coinciden con los datos derivados; todas las barras seleccionadas cierran a m?s tardar en la disponibilidad del IFVG.

| Evento | Semanal | Diario | 4H | 1H | 15m |
|---|---:|---:|---:|---:|---:|
| 03-jun | 1 | 6 | 12 | 12 | 12 |
| 31-jul | 6 | 12 | 12 | 12 | 12 |
| 07-ago | 6 | 12 | 12 | 12 | 12 |
| 25-sep | 6 | 12 | 12 | 12 | 12 |
| 07-oct | 6 | 12 | 12 | 12 | 12 |
| 14-oct | 6 | 12 | 12 | 12 | 12 |

## Limitaci?n nueva: 03-jun

El evento del 3 de junio solo tiene una semana anterior completa en la muestra continua. Esa vela corresponde a 2026-W22, con cuatro sesiones completas (26-29 de mayo; semana corta), y OHLC 29961.75 / 30535.75 / 29743.00 / 30386.75. Una vela semanal permite conocer el rango y cierre de esa semana, pero no ofrece una secuencia de swings semanales. Por tanto, el componente semanal del Daily Bias y la lectura de swings semanales no pueden adjudicarse desde esta vista. Esto no invalida por s? solo el evento: la estrategia tambi?n utiliza diario y 4H, que s? tienen 6 y 12 barras visibles, respectivamente; la decisi?n completa contin?a pendiente de revisi?n humana.

Los otros cinco eventos muestran seis semanas previas, cada una con cinco sesiones completas. No se fija un m?nimo arbitrario de semanas: la fuente no define una cantidad num?rica, y seis barras visibles no adjudican autom?ticamente tendencia, Daily Bias ni swing protegido.

## Cobertura del origen

La muestra continua MNQ 1m comienza el 26 de mayo de 2026 (primera barra local 25 de mayo 18:00 ET). El archivo separado data/marketparquet/sample.zip contiene solo cinco fechas de 1m: 6-10 de abril. Hay 46 d?as entre el ?ltimo trading date de esa muestra y el inicio de la muestra continua. No se mezclaron ni interpolaron los datos: esa muestra aislada no completa la historia semanal faltante.

## Estado de adjudicaci?n

- 6 eventos ?nicos conservados.
- 30 paneles cotejados.
- 30/30 conteos de panel coinciden con barras derivadas.
- 30 paneles causales; cero barras futuras seleccionadas.
- 0 adjudicaciones manuales, 0 se?ales y 0 operaciones de backtest.

Acci?n: antes de adjudicar el 3 de junio, obtener historia continua previa al 26 de mayo de la misma fuente/contrato o dejar la lectura semanal como no disponible. No completar el hueco con el archivo de abril. Para los otros cinco casos, el revisor a?n debe elegir la estructura relevante y registrar la evidencia de la fuente. Este reporte no genera etiquetas ni decisiones de trading.

Reproducir: py -3 fede_b2026_htf_context_coverage_audit.py --write.
