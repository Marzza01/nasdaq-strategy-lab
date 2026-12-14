# Auditoría de calidad de datos ES / NQ / MNQ — 2026-11-28

## Fuente y alcance
Muestras gratuitas de barras de 1 minuto de MultiAlphas, descargadas sin registro el 28 de noviembre de 2026. La página del proveedor declara timestamps UTC al inicio de cada barra, tamaño de tick de 0,25 y valor por punto de ES $50, NQ $20 y MNQ $2. Rango publicado: 25 de mayo a 25 de noviembre de 2026. Fuente: https://multialphas.com/en/tools/free-futures-data/ .

## Validaciones realizadas
Se validaron los CSV completos y las sesiones de 09:30 a 11:30, hora de Nueva York, con 120 barras de un minuto por sesión.

| Instrumento | Filas | Sesiones completas | Timestamps duplicados | Celdas nulas | OHLCV inválidas | Precios fuera de tick | SHA-256 |
|---|---:|---:|---:|---:|---:|---:|---|
| ES | 181.433 | 132 | 0 | 0 | 0 | 0 | `4915d35d7de73bfcc9c5be8dbecfac0aef78611e83e3a7266c690be65f105e84` |
| NQ | 181.439 | 132 | 0 | 0 | 0 | 0 | `57c6feec8e8478d9b67178d1eb9612d5899dcec6a461028d179871aae06dca1d` |
| MNQ | 181.440 | 132 | 0 | 0 | 0 | 0 | `5826e18ced6e922d0af461c7038e7d1dfcc77f9040e9fa6d7944fcdc2c69000f` |

Los tres instrumentos tienen las mismas 132 fechas completas, desde 2026-05-26 hasta 2026-11-25. Se verificó que las 120 marcas temporales de cada sesión coinciden exactamente entre ES, NQ y MNQ: 15.840 barras RTH alineadas por instrumento.

También se comprobó orden cronológico, ausencia de duplicados y nulos, integridad OHLC (mínimo ≤ apertura/cierre ≤ máximo), volumen no negativo y alineación de todos los precios OHLC a la cuadrícula de 0,25 puntos.

## Limitaciones que siguen abiertas
- La página pública no identifica el contrato fechado de cada barra ni documenta el método de rollover o ajuste de las series. No se debe afirmar que las series son contratos individuales o continuos sin ajuste.
- La validación de continuidad de 1 minuto se concentra en la ventana RTH de 09:30 a 11:30 ET. Los saltos fuera de esa ventana pueden corresponder a pausas de mercado y no se interpretan automáticamente como errores.
- Son barras OHLCV, no operaciones con lado agresor, BBO ni profundidad del libro.
- La integridad del archivo no demuestra calidad de fills ni rentabilidad.

## Artefactos reproducibles
- Validador: `market_data_audit.py`
- Pruebas: `test_market_data_audit.py`
- Resultado completo: `reports/market_data_audit.json`
- Los CSV originales permanecen en `data/multialphas_sample/`, excluidos de Git.

Estado: PASS con limitación de procedencia/rollover. No se conectó feed en vivo ni se incurrió en gastos.
