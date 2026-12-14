# Fede / SMT — evaluación ampliada de 132 sesiones
Fecha de ejecución: 2026-11-28

## Objetivo
Ampliar la comparación de los cuatro proxies existentes con MNQ como instrumento simulado de ejecución y NQ/ES sincronizados como referencias del filtro SMT. No se cambiaron señales, umbrales ni reglas de salida.

## Muestra y controles
- 132 sesiones completas de 09:30 a 11:30, hora de Nueva York, entre 2026-05-26 y 2026-11-25.
- 120 barras de un minuto por instrumento y sesión; 15.840 barras RTH sincronizadas por instrumento.
- Los tres CSV pasaron el validador de integridad: sin duplicados, nulos, OHLCV inválidos ni precios fuera del tick de 0,25.
- La fuente declara UTC y marca de inicio de barra, pero no publica en la página del sample los contratos fechados ni la regla de rollover/ajuste. Ver `DATA_QUALITY_AUDIT_2026-11-28.md`.

## Parámetros fijos
- Ejecución simulada: 1 MNQ, $2 por punto.
- Comisión: $1,50 por round-trip.
- Deslizamiento: 0,25 puntos por lado.
- Stop: 20 puntos; objetivo: 30 puntos.
- SMT: lookback 10 barras y confirmación retrospectiva de 5 barras.
- Salida estimada sobre OHLC de un minuto; si stop y objetivo aparecen tocados en la misma barra, se prioriza stop.

## Resultados agregados
| Variante | Operaciones | Win rate | Profit factor | Neto simulado | Media por sesión | Drawdown cerrado |
|---|---:|---:|---:|---:|---:|---:|
| Base B, sin SMT | 1.383 | 38,03 % | 0,833 | -$5.905,50 | -$44,74 | $6.127,50 |
| Base B + SMT | 349 | 36,96 % | 0,792 | -$1.872,50 | -$14,19 | $1.872,50 |
| Barrido + inversión + retesteo | 518 | 32,82 % | 0,639 | -$5.145,50 | -$38,98 | $5.227,00 |
| Barrido + inversión + retesteo + SMT | 92 | 31,52 % | 0,603 | -$1.003,50 | -$7,60 | $1.077,50 |

## Lectura correcta
El filtro SMT redujo el número de operaciones de la variante base de 1.383 a 349 y redujo la pérdida agregada, pero el profit factor también bajó de 0,833 a 0,792. Por tanto, **no se ha demostrado que SMT mejore la calidad predictiva marginal**; por ahora solo se observa menor frecuencia y menor pérdida acumulada en esta simulación. La variante refinada con SMT presenta la misma advertencia: menos operaciones y menor pérdida total, pero PF 0,603 frente a 0,639 sin SMT.

La división temporal también es desigual:
- 2026-05-26 a 2026-08-31 (70 sesiones): base+SMT, 192 operaciones, PF 0,902, neto -$456,00.
- 2026-09-01 a 2026-11-25 (62 sesiones): base+SMT, 157 operaciones, PF 0,676, neto -$1.416,50.

La caída del segundo tramo impide usar el resultado inicial de cinco sesiones como expectativa de rentabilidad. El resultado combinado de 132 sesiones es negativo.

## Sensibilidad de costes y remuestreo
Para la variante base+SMT, sumar hipotéticamente costes adicionales por round-trip produce:
- +$0 por operación: -$1.872,50.
- +$1 por operación: -$2.221,50.
- +$2 por operación: -$2.570,50.
- +$5 por operación: -$3.617,50.

Bootstrap descriptivo de sesiones (1.000 remuestreos, semilla fija): mediana -$1.895; percentiles 5/95 -$3.275 / -$613,50; fracción de remuestreos positivos 1,1 %. No es probabilidad de éxito futuro: el método reordena sesiones observadas e ignora dependencia serial y cambios de régimen.

## Validez y límites
- Estos son proxies de ingeniería, no reproducciones verificadas de las reglas privadas de Fede.
- El reporte de 132 sesiones es exploratorio, no un holdout prospectivo limpio. El tramo mayo-agosto precede al prototipo de noviembre; septiembre-noviembre coincide con fechas que ya se habían analizado en un proxy MNQ sin SMT. La variante combinada SMT no se había evaluado previamente en esas fechas.
- OHLCV de un minuto no permite conocer el orden exacto de movimientos dentro de la vela, lado agresor, spread, profundidad ni fills reales.
- No se ha resuelto la metodología de rollover de la fuente.
- Ningún resultado debe interpretarse como ganancia diaria esperada ni como autorización para operar dinero real.

## Siguiente experimento
Evaluar el valor marginal del filtro SMT sobre exactamente los mismos eventos candidatos de B: clasificar cada señal como aceptada/rechazada por SMT, simular cada evento con idénticas reglas de salida y comparar expectativa por evento y por sesión, sin confundir esa prueba diagnóstica con un libro ejecutable (los eventos pueden solaparse). Mantener las reglas congeladas; no optimizar parámetros sobre estas mismas fechas.

## Artefactos
- Script reproducible: `fede_smt_full_sample.py`
- Resultado detallado con ledgers, resultados mensuales, sensibilidad de costes y bootstrap: `reports/fede_smt_full_sample_132.json`
- Pruebas de integridad de datos: `test_market_data_audit.py`

Estado: evidencia ampliada, todas las variantes siguen deficitarias; dinero real y feed en vivo deshabilitados.
