# Fabio/AMT y modelo híbrido — primera evaluación de 132 sesiones
Fecha: 2026-11-28

## Objetivo y alcance
Extender la cobertura histórica de los tres modelos a una muestra común de 132 sesiones ES/NQ/MNQ (2026-05-26 a 2026-11-25), usando MNQ para la ejecución simulada. La evaluación de A y C es una aproximación de Auction Market Theory construida con OHLCV de un minuto. **No es una reproducción verificada de la metodología de Fabio ni una prueba de absorción real.**

## Datos y construcción del perfil
- Fuente: muestra pública de barras 1m MultiAlphas, sincronizada ES/NQ/MNQ; ventana 09:30–11:30 ET, 120 barras por sesión.
- Para construir el perfil, se asigna todo el volumen de cada barra al precio típico `(high + low + close) / 3`, redondeado a buckets de 2 puntos.
- Área de valor: 70 % del volumen asignado; POC y expansión a niveles adyacentes.
- Migración: comparar perfiles de los 10 minutos anteriores con los 10 minutos más recientes dentro de la ventana de 20 barras; exigir desplazamiento estricto de POC, VAL y VAH al menos 2 puntos.
- Ruptura/migración A: además de la migración, cierre fuera del área de valor nueva, vela en la dirección de la ruptura y volumen al menos igual a la mediana de las 20 barras anteriores.
- Rechazo A: barrer el límite VAL/VAH del perfil previo de 20 barras, cerrar de vuelta dentro, vela direccional y volumen al menos igual a la mediana anterior.
- Híbrido C: señal del modelo B refinado (barrido, inversión IFVG proxy y retesteo) condicionada por migración o por señal de rechazo A en la misma barra.

Esta asignación de volumen por precio típico es solo una aproximación. Una vela OHLCV no revela la distribución real de contratos ejecutados dentro de su rango; no permite calcular delta real, footprint, agresor comprador/vendedor, absorción pasiva ni profundidad.

## Supuestos de ejecución comunes
- 1 contrato MNQ, $2 por punto.
- Comisión simulada: $1,50 por round-trip.
- Deslizamiento: 0,25 puntos por lado.
- Stop: 20 puntos; objetivo: 30 puntos; horizonte máximo 15 barras.
- Entrada en la apertura de la barra siguiente.
- Si stop y objetivo aparecen tocados dentro de la misma vela, se supone stop primero.

## Resultados agregados
| Variante | Operaciones | Win rate | PF | Neto simulado | Media por sesión |
|---|---:|---:|---:|---:|---:|
| A — ruptura tras migración | 827 | 37,73 % | 0,788 | -$4.526,00 | -$34,29 |
| A — rechazo/reingreso a valor | 699 | 37,91 % | 0,834 | -$2.929,00 | -$22,19 |
| B — IFVG proxy refinado | 518 | 32,82 % | 0,639 | -$5.145,50 | -$38,98 |
| C — B con contexto de migración | 61 | 36,07 % | 0,704 | -$485,50 | -$3,68 |
| C — acuerdo de rechazo A + B en misma barra | 21 | 42,86 % | 1,036 | +$18,00 | +$0,14 |

## Lectura crítica
1. Ninguna variante A es rentable en esta muestra bajo los costes asumidos.
2. B refinada también es negativa, consistente con el resultado previo de 132 sesiones.
3. C con contexto de migración pierde $485,50.
4. C con acuerdo de rechazo produjo +$18 en 21 operaciones: nueve ganadoras y doce perdedoras. Solo operó en 19 de las 132 sesiones; 113 sesiones quedaron sin operaciones. El PF apenas supera 1.
5. El resultado de C rechazo no es evidencia suficiente de ventaja. Una comisión/deslizamiento adicional hipotética de $1 por operación cambia el neto de +$18 a -$3; +$2 lo lleva a -$24 y +$5 a -$87.
6. Bootstrap descriptivo por sesión (5.000 remuestreos): percentiles 5/50/95 del P&L total remuestreado -$320 / +$18 / +$350; 54,12 % de remuestreos positivos. No es una probabilidad de rentabilidad futura ni un intervalo inferencial válido bajo cambios de régimen.
7. Los resultados mensuales de C rechazo alternan ganancias y pérdidas; el resultado agregado depende de muy pocas operaciones y es sensible a costes.

## Controles técnicos
- 132 sesiones completas y 120 barras por sesión.
- 1.848 comprobaciones de invariancia por prefijo: al truncar los datos, señales y regímenes anteriores no cambian; no se detectó uso de barras futuras en la generación de A/B.
- Pruebas unitarias específicas de A: 9.
- Las pruebas de software verifican el comportamiento del código, no rentabilidad ni fidelidad al método de Fabio.

## Decisión
- Mantener A y C como hipótesis experimentales; no promover ninguna a candidata de dinero real.
- No ajustar buckets, ventanas, stops, objetivos ni reglas para mejorar esta misma muestra.
- Para Fabio, conseguir datos de trades con lado agresor y, si se va a investigar absorción pasiva, BBO/profundidad. La muestra actual no puede validar esos elementos.
- Verificar el método real de Fabio con fuentes primarias antes de afirmar fidelidad.
- Reservar un periodo cronológico futuro intacto para una validación prospectiva; los 132 días actuales son exploratorios y comparten muestra con el estudio B.

## Artefactos
- Implementación: `amt_ohlcv_multiday.py`
- Pruebas: `test_amt_ohlcv_multiday.py`
- Resultados, desglose mensual, ledgers, stress de costes y bootstrap: `reports/amt_ohlcv_multiday_132.json`

Estado: primera cobertura común de A, B y C en 132 sesiones completada; **ninguna estrategia ha superado el filtro de rentabilidad/robustez**. Sin feed en vivo, broker, órdenes ni dinero real.
