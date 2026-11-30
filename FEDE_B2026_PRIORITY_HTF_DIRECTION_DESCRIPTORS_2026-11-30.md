# B-2026 — descriptores HTF de los tres casos prioritarios

Fecha: 2026-11-30

## Resultado

- Casos revisados: 3
- Casos con 3 velas completas por temporalidad 4H/1H/15m: 3
- Bias adjudicados manualmente: 0
- Bias inferidos automáticamente: 0

## Matriz descriptiva (no es Daily Bias)

| Fecha | Dirección candidata | Día anterior | Semana anterior | Mayoría 4H | Mayoría 1H | Mayoría 15m | Alineaciones / 5 |
|---|---|---|---|---|---|---|---:|
| 2026-06-03 | short | bullish_candle | bullish_candle | bullish_candle | bullish_candle | bullish_candle | 0/5 |
| 2026-10-07 | short | bullish_candle | bullish_candle | bearish_candle | bearish_candle | bearish_candle | 3/5 |
| 2026-10-14 | long | bearish_candle | bullish_candle | bullish_candle | bullish_candle | bullish_candle | 4/5 |

## Lectura prudente

- 03/06: las mayorías de las tres temporalidades intradía y las velas diaria/semanal anteriores son alcistas frente a un candidato corto. Es un conflicto direccional fuerte; no se adjudica Daily Bias.
- 07/10: 4H, 1H y 15m muestran mayorías bajistas frente al candidato corto, pero las velas diaria y semanal anteriores son alcistas. Alineación intradía con conflicto de contexto superior.
- 14/10: 4H, 1H y 15m muestran mayorías alcistas frente al candidato largo y la semana anterior es alcista; la vela diaria anterior es bajista. Es el descriptor más favorable de los tres, pero sigue sin ser una adjudicación de estructura.

## Reglas de interpretación

- La dirección de una vela solo describe si cerró por encima o por debajo de su apertura.
- Una mayoría de tres velas no determina protected high/low, BOS, CHoCH, tendencia ni Daily Bias.
- El Daily Bias debe revisarse mediante estructura y niveles, siguiendo el proceso top-down de Fede.
- Los campos manuales quedan vacíos. No se autoriza el backtest hasta resolver bias, claridad HTF, calidad del día, POI y modelo.

## Archivos

- reports\fede_b2026_priority_htf_direction_descriptors_2026-11-30.csv
- reports\fede_b2026_priority_htf_direction_descriptors_summary_2026-11-30.json
- fede_b2026_priority_htf_direction_descriptors.py
- test_fede_b2026_priority_htf_direction_descriptors.py
