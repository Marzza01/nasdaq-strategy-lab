# Fabio ? estudio descriptivo de esfuerzo y respuesta posterior
Fecha: 2026-11-28

## Alcance

Se construy? un estudio de eventos sobre el sample NQZ6 del 9 de noviembre de 2026. Compara cada vela completa de Order Flow de 3m/5m con el cierre de velas MNQ 1m futuras a 1, 3, 5, 10 y 15 minutos desde la disponibilidad de la vela de Order Flow. El sample tiene 130 velas 3m y 78 velas 5m (208 eventos ?nicos), derivadas de 710.815 registros de trades.

El movimiento se mide en puntos desde el cierre de la vela de Order Flow hasta el cierre de la vela 1m correspondiente. Se calcula por separado el retorno en la direcci?n del delta y en la direcci?n del cambio de precio de la vela de origen. Esto evita confundir delta positivo/negativo con la direcci?n en que realmente se desplaz? el precio.

## Resultado exploratorio a 5 minutos

| Temporalidad | Grupo | Velas | Forward bars observadas | Media en direcci?n delta | Mediana en direcci?n delta | Fracci?n positiva en direcci?n delta |
|---|---|---:|---:|---:|---:|---:|
| 3m | Agresi?n alineada | 99 | 99 | +7,56 | +5,25 | 58,6% |
| 3m | Agresi?n rechazada | 31 | 29 | -2,98 | +4,50 | 55,2% |
| 5m | Agresi?n alineada | 59 | 59 | +3,88 | +2,50 | 54,2% |
| 5m | Agresi?n rechazada | 19 | 18 | -17,97 | -12,88 | 22,2% |

En las 18 observaciones 5m de agresi?n rechazada con forward disponible, 77,8% avanzaron en la direcci?n del cambio de precio de la vela previa (opuesta al delta por definici?n del grupo). A 10m y 15m el porcentaje descriptivo sigue siendo 77,8%, pero las observaciones se solapan y no son independientes. La agregaci?n 3m no reproduce el mismo patr?n: la media en direcci?n delta es negativa pero la mediana es positiva y la fracci?n positiva es 55,2%.

## Interpretaci?n y l?mites

1. El grupo 5m de agresi?n rechazada merece una investigaci?n con m?s fechas; no constituye una se?al validada.
2. La divergencia entre 3m y 5m evidencia sensibilidad a la agregaci?n temporal. No se debe escoger la temporalidad que d? el resultado m?s atractivo sobre este mismo d?a.
3. `aggression_rejected` significa ?nicamente que el delta neto y el cambio close-open de la vela tienen direcciones opuestas. No demuestra absorci?n pasiva ni identifica participantes.
4. Es un estudio de asociaci?n de un solo d?a y un solo contrato; las velas y horizontes se solapan. No hay operaciones, fills, stop, comisiones, spread, slippage, BBO, profundidad ni P&L. Los cierres futuros no son precios de ejecuci?n.
5. El resultado no justifica activar entradas ni dinero real. Se necesita repetir el estudio en m?s sesiones independientes con datos de trades y, para estudiar absorci?n, quotes/BBO/profundidad.

## Artefactos

- Motor: `fabio_effort_forward_study.py`
- Pruebas: `test_fabio_effort_forward_study.py`
- Eventos: `reports/fabio_effort_forward_events_2026-11-09.csv`
- Resumen: `reports/fabio_effort_forward_summary_2026-11-09.csv`
- Metadatos: `reports/fabio_effort_forward_study_2026-11-09.json`

Estado: investigaci?n descriptiva de un d?a; no es backtest ni estrategia.


## Complementary ES/NQ confluence study - 2026-11-29

A separate one-day study now aligns NQZ6 and ESZ6 executed-aggression features over 130 common 3m bars and 78 common 5m bars, then tracks NQ response over 1/3/5/10/15 minutes. Delta direction matched in 87/130 and 48/78 bars. Both markets rejected aggression in only 10 and 6 events. Forward response is mixed and sample groups are small/overlapping; no cross-market filter is adopted. See FABIO_CROSS_MARKET_STUDY_2026-11-29.md.
