# Fede B-2026 ? alcance temporal y familias de objetivos
Fecha: 2026-11-28

## Pregunta
?Los niveles de liquidez candidatos se alcanzan en 5, 15 o 30 minutos, o solo m?s tarde dentro de la ventana operativa? ?Qu? familias aparecen como objetivos geom?tricos disponibles?

## M?todo
- Se reutilizan los 41 eventos IFVG estructurales y las 181.440 barras MNQ 1m de 132 sesiones completas.
- Para cada evento, `candidate_levels()` construye todos los niveles candidatos disponibles antes del IFVG, usando el historial Globex completo para confirmar pivotes y descartar niveles PDH/PDL/PWH/PWL ya barridos.
- Se eval?a cada nivel en cuatro horizontes: 5m, 15m, 30m y cierre de la ventana 08:00?09:30 o 09:30?11:00 ET.
- El resumen informa tanto la proporci?n de niveles individuales tocados como la cantidad/proporci?n de eventos con al menos un nivel de esa familia tocado. Los eventos pueden contener m?ltiples niveles y solaparse.

## Hallazgo principal
638 niveles candidatos distribuidos en nueve familias. Ninguno de los niveles PDH/PDL/PWH/PWL candidatos fue tocado dentro de la ventana correspondiente en esta muestra. Los pivotes intrasesi?n s? registraron algunos toques:

| Familia | Eventos con nivel | Eventos con al menos un toque al cierre de ventana | Fracci?n de eventos con toque |
|---|---:|---:|---:|
| Pivote bajo de sesi?n | 21 | 10 | 47,6 % |
| Pivote alto de sesi?n | 20 | 6 | 30,0 % |
| PDH/PDL del lado de direcci?n | 31 combinados | 0 | 0 % |
| PWH/PWL del lado de direcci?n | 36 combinados | 0 | 0 % |

En los pivotes bajos, 6 de 21 eventos ten?an al menos un nivel tocado en 5 minutos y 10 de 21 al cierre de ventana. En pivotes altos, 1 de 20 fue tocado en 5 minutos y 6 de 20 al cierre de ventana. Los rangos de apertura tienen muy pocos ejemplos y no permiten conclusi?n.

## Interpretaci?n y l?mites
1. En los 41 candidatos, los niveles diarios/semanales direccionales que quedaron sin barrer desde el inicio de Globex fueron demasiado lejanos para alcanzarse dentro de las ventanas examinadas. Esto es consistente con la hip?tesis previa de que PDH/PDL/PWH/PWL no son los objetivos inmediatos de estos IFVG; no prueba que Fede nunca los use.
2. Los pivotes intrasesi?n tienen m?s proximidad y algunos se alcanzan, pero no sabemos si son la liquidez externa/relevante que exige Fede o simples oscilaciones internas. No deben convertirse autom?ticamente en TP.
3. Las fracciones de nivel individual no equivalen a frecuencia de operaciones; un evento puede aportar varios niveles. Incluso la fracci?n por evento solo mide toque geom?trico, no ejecuci?n, beneficio ni expectativa.
4. No se modelan fill, stop, BE, take profit, spread, comisi?n, slippage ni R. Los eventos no son independientes.
5. La selecci?n de familias debe confirmarse en los siete gr?ficos prioritarios y contrastarse con Daily Bias, estructura HTF, POI, modelo de oportunidad y claridad del FVG.

## Artefactos
- `fede_b2026_target_horizon_diagnostics.py`
- `test_fede_b2026_target_horizon_diagnostics.py`
- `reports/fede_b2026_target_family_horizons_132.csv` (nivel por evento)
- `reports/fede_b2026_target_family_horizons_summary_132.csv` (resumen por familia)
- `reports/fede_b2026_target_family_horizons_132.json`

Estado: diagn?stico exploratorio, no backtest ni estrategia validada. Sin ?rdenes ni dinero real.


## Precisi?n de los tiempos de toque

El diagn?stico conserva los horizontes de 5/15/30 minutos y a?ade el inicio/fin de la primera barra de un minuto que toc? el nivel, adem?s de un intervalo `[lower, upper)` de latencia. La hora exacta intrabar no est? disponible en OHLC de un minuto. Los conteos de toques no se modifican.
