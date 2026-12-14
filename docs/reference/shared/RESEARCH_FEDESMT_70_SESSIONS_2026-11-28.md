# Fede/SMT — extensión de backtest a 70 sesiones
Fecha: 2026-11-28
Tipo: análisis de estrategias; no se modificó código ni parámetros.

## Datos y control de calidad
Se descargaron las muestras públicas gratuitas de 1 minuto de ES, NQ y MNQ desde MultiAlphas, sin registro ni pago. Cada archivo declara 181 mil barras aproximadamente, desde 2026-05-25 hasta 2026-11-25, timestamps UTC al inicio de la barra. En la ventana de 09:30 a 11:30 de Nueva York, los tres instrumentos comparten 132 sesiones completas de 120 barras. Para esta evaluación se reservó el tramo 2026-05-26 a 2026-08-31: 70 sesiones sincronizadas.

Validaciones observadas:
- Sin timestamps duplicados en los tres archivos y las 120 barras de cada una de las 132 sesiones comunes están alineadas.
- En 2026-11-09, las barras de NQ y ES del archivo nuevo coinciden en OHLC con las barras reconstruidas desde la muestra de ticks de contratos fechados NQZ6/ESZ6; volumen coincide en 119/120 barras NQ y 120/120 ES.
- La serie de MNQ de septiembre-noviembre no es idéntica a los archivos 10s locales: se observa un desplazamiento de precio constante de +289,5 puntos hasta 2026-09-11, una transición diferente el 14-15 de septiembre y coincidencia OHLC desde el 16 de septiembre. Esto apunta a un tratamiento distinto de contrato/ajuste en el roll. No se mezclaron ambas series.
- La página de la muestra no identifica el contrato fechado ni publica claramente la regla de rollover/ajuste de la serie; esta limitación permanece abierta.

## Reglas fijas evaluadas
Ventana 09:30-11:30 ET; MNQ como instrumento de ejecución; NQ y ES como referencias SMT; 1 contrato MNQ; valor $2/punto; stop 20 puntos; objetivo 30 puntos; comisión round-trip $1,50; deslizamiento 0,25 puntos por lado. Se mantuvieron las reglas existentes: IFVG/invalidation proxy y filtro SMT de 10 barras con ventana de confirmación de 5. Se probaron cuatro variantes sin ajustar parámetros: base, base+SMT, barrido/inversión/retest y barrido/inversión/retest+SMT.

## Resultados agregados — 70 sesiones
| Variante | Operaciones | Acierto | Profit factor | Neto simulado | Promedio/sesión | Días + / - / planos | Drawdown cerrado |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 785 | 39,87 % | 0,899 | -$1.961,00 | -$28,01 | 34 / 36 / 0 | $2.973,00 |
| Base + SMT | 192 | 40,62 % | 0,902 | -$456,00 | -$6,51 | 32 / 35 / 3 | $661,00 |
| Barrido + inversión + retesteo | 278 | 34,53 % | 0,680 | -$2.393,00 | -$34,19 | 23 / 47 / 0 | $2.736,00 |
| Barrido + inversión + retesteo + SMT | 55 | 30,91 % | 0,618 | -$580,50 | -$8,29 | 16 / 27 / 27 | $782,50 |

### Sensibilidad de costes — Base + SMT
- Coste original modelado: -$456,00 en 192 operaciones.
- Añadiendo hipotéticamente $5 por operación: -$1.416,00.
- Añadiendo hipotéticamente $10 por operación: -$2.376,00.

El filtro SMT redujo la frecuencia de 785 a 192 operaciones y redujo la pérdida agregada frente a la base, pero no produjo expectativa positiva en este tramo. La variante refinada con SMT también fue negativa y operó en promedio menos de una vez por sesión.

## Interpretación y corrección de estimaciones anteriores
La muestra previa de abril tenía solo cinco sesiones y siete operaciones en la variante base+SMT, con +$184,80. Esa cifra y el promedio de +$22,96 por sesión calculado a partir de ella no se sostienen en esta extensión de 70 sesiones. No deben usarse como estándar diario ni expectativa de ingresos. El resultado actual del proxy base+SMT es -$6,51 por sesión antes de costes adicionales hipotéticos.

Esto no demuestra que la estrategia real de Fede sea perdedora: las reglas son aproximaciones matemáticas y no una reproducción verificada de su operativa. Tampoco es una validación definitiva porque la serie no documenta claramente los contratos/rolls y la ejecución se estima con barras de 1 minuto, sin bid/ask ni fills observados. Sí es evidencia suficiente para retirar cualquier afirmación de que ya tenemos una ganancia diaria esperada positiva.

## Alcance por modelo
- Fede (B): ya tiene una extensión exploratoria de 70 sesiones con SMT, pero el resultado es negativo en las reglas proxy actuales.
- Fabio (A): no se puede validar absorción/flujo real con estos archivos OHLCV; hacen falta operaciones con lado agresor y datos de libro.
- Híbrido (C): no se valida fielmente con esta muestra porque no contiene el detalle de flujo/perfil necesario para la parte de Fabio. No extrapolar resultados de la sesión NQ de noviembre.

## Siguiente decisión de investigación
1. No cambiar reglas a partir de esta misma muestra ni optimizar hasta hacerla positiva.
2. Confirmar el tratamiento de contratos y rollover del proveedor antes de usar estos resultados como evidencia fuerte.
3. Buscar un nuevo tramo cronológico intacto para validar cualquier revisión futura.
4. Para Fabio, investigar datos de trades con lado agresor y BBO/market depth; para el híbrido, conseguir las mismas fuentes y probar exactamente las mismas sesiones.
5. No comprar datos ni activar feed en vivo sin autorización expresa. No hay paper trading en vivo ni dinero real.

Fuente de muestra: https://multialphas.com/en/tools/free-futures-data/ . Datos guardados localmente en `data/multialphas_sample/`; hashes SHA-256 y resumen cuantitativo en `reports/fede_smt_may_aug.json`.
