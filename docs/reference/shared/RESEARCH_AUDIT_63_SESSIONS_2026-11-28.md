# Auditoría de investigación — cobertura histórica disponible
Fecha: 2026-11-28
Alcance: análisis de resultados existentes. No se modificaron reglas ni código de estrategias.

## 1. MNQ: muestra de 63 sesiones
Los archivos locales contienen 519.825 barras de 10 segundos de MNQ para septiembre, octubre y noviembre de 2026. El proceso existente agrega barras y evalúa una ventana intradía fija de 120 minutos. Son barras OHLCV: no incluyen NQ y ES sincronizados ni delta comprador/vendedor. Por tanto, esta muestra permite estudiar proxies de entradas sobre MNQ, pero no validar SMT ni absorción de órdenes de Fabio.

| Variante experimental sobre MNQ | Sesiones | Operaciones | Aciertos | Win rate | Profit factor | Neto simulado | Media por sesión | Días positivos / negativos |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Base sin SMT | 63 | 608 | 215 | 35,4 % | 0,740 | -$4.183,50 | -$66,40 | 18 / 45 |
| Barrido + inversión + retesteo | 63 | 243 | 76 | 31,3 % | 0,601 | -$2.705,00 | -$42,94 | 21 / 41 (1 plano) |

Supuestos del replay: 1 contrato MNQ, $2 por punto, stop de 20 puntos, objetivo de 30 puntos, $1,50 de comisión round-trip y 0,25 puntos de deslizamiento por lado. La ejecución es estimada desde OHLCV, no fills observados en bid/ask. El modelo base tuvo 378 stops frente a 200 objetivos; la variante de barrido tuvo 159 stops y 68 objetivos. Ambas direcciones, largas y cortas, fueron negativas. No son resultados de la estrategia propietaria de Fede: son proxies experimentales simplificados.

## 2. SMT: muestra distinta de cinco sesiones
En otro conjunto público de cinco sesiones de abril, con barras OHLCV ratio-ajustadas de MNQ, NQ y ES alineadas, el proxy base con filtro SMT produjo 7 operaciones, 5 ganadoras y +$184,80 netos simulados. La base sin SMT produjo 44 operaciones y +$185,52. La variante refinada con SMT produjo 6 operaciones y -$52.00. Es una muestra muy pequeña, con ejecución estimada y un conjunto distinto al de 63 sesiones; no debe combinarse ni promediarse con el anterior.

## 3. Fabio e híbrido
La investigación con ticks de NQ y clasificación de volumen comprador/vendedor solo dispone de una sesión conocida para la evaluación de migración de valor/flujo y el híbrido. Los resultados previos de +$590 cada uno corresponden a una sola operación en una sesión, con contrato NQ (no MNQ). No son una media diaria ni permiten afirmar rentabilidad. Los campos de volumen ejecutado no son profundidad pasiva del libro, por lo que tampoco demuestran absorción de órdenes resting.

## 4. Interpretación
- No hay base para asignar hoy una ganancia diaria estándar a ninguno de los tres modelos.
- El resultado de +$22,96 por sesión para el proxy SMT fue una sensibilidad de costes aplicada a solo siete operaciones en cinco sesiones; no es un mínimo, expectativa robusta ni ingreso esperado.
- Los resultados positivos de la pequeña muestra SMT no anulan los resultados negativos de los proxies sin SMT en 63 sesiones: son hipótesis, reglas y conjuntos de datos distintos.
- No se debe ajustar el sistema sobre estas mismas sesiones hasta conseguir un resultado positivo y luego presentar esas sesiones como validación. Se necesita un tramo cronológico nuevo, intacto, una vez congeladas las reglas.

## 5. Próximas necesidades de datos
1. Para Fede/SMT: conseguir NQ y ES sincronizados, preferiblemente contratos fechados y barras/ticks de la misma fuente y zona horaria, para ampliar la muestra más allá de cinco sesiones.
2. Para Fabio: obtener datos de operaciones con lado agresor fiable y, si se pretende estudiar absorción real, cotizaciones BBO y profundidad; el volumen ejecutado por sí solo no muestra órdenes pasivas resting.
3. Para el híbrido: exigir ambas fuentes alineadas y probarlo en exactamente las mismas sesiones que los modelos individuales.
4. Mantener MNQ y NQ separados en los resultados financieros; normalizar comparaciones por riesgo y valor por punto.
5. No comprar datos ni conectar ejecución real sin autorización expresa. No hay paper trading en vivo conectado todavía.

Estado: auditoría de investigación guardada; reglas de las estrategias intactas; cero dinero real.
