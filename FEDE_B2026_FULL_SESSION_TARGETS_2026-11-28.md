# Fede B-2026 ? objetivos con sesi?n MNQ completa
Fecha: 2026-11-28

## Qu? se corrigi?

La primera investigaci?n de objetivos usaba ?nicamente las ventanas 08:00?09:30 ET y 09:30?11:00 ET. Se comprob? que el proyecto ya contiene 181.440 barras MNQ de 1 minuto, distribuidas en 132 sesiones CME completas/cortas auditadas. Se cre? un an?lisis independiente que usa todo el historial Globex anterior al IFVG para confirmar pivotes y verificar si PDH/PDL/PWH/PWL ya fueron barridos. El an?lisis posterior sigue limitado a la ventana operativa correspondiente.

Archivos nuevos:
- `fede_b2026_full_session_targets.py`
- `test_fede_b2026_full_session_targets.py`
- `reports/fede_b2026_full_session_target_research_132.csv/.json` (pivote 2x2)
- `reports/fede_b2026_full_session_target_research_1x1_132.csv/.json` (sensibilidad 1x1)

## M?todo y controles

- Se reconstruye `trading_date` con la sesi?n CME 18:00?17:00 ET y se excluye la pausa de mantenimiento.
- PDH/PDL y PWH/PWL solo se admiten si el contexto previo est? marcado como completo y el nivel no fue tocado desde la apertura Globex de la sesi?n actual hasta la disponibilidad del IFVG.
- Los pivotes 2x2/1x1 se confirman exclusivamente con barras cerradas antes del evento; luego se excluyen si el nivel fue barrido antes del IFVG.
- Los rangos de apertura 5m/15m se calculan desde el inicio de la ventana operativa seleccionada, no desde Globex.
- El toque del objetivo se mide solo hasta el cierre de esa ventana, no hasta el cierre de la sesi?n completa.
- Cuatro pruebas espec?ficas cubren niveles PDH/PWH no barridos, exclusi?n de un nivel ya barrido, invariancia frente a barras futuras y rechazo de timestamps sin zona horaria.

## Resultados exploratorios

| Configuraci?n | Eventos con objetivo | Toques dentro de ventana | Fracci?n de toques (no win rate) | Distancia mediana |
|---|---:|---:|---:|---:|
| Pivote 2x2 + niveles full-session | 41/41 | 16/41 | 39,0 % | 65,50 puntos MNQ |
| Micro-pivote 1x1 + niveles full-session | 41/41 | 24/41 | 58,5 % | 34,50 puntos MNQ |

Tipos de niveles candidatos encontrados (ocurrencias entre eventos, no operaciones): 20 PDH/PDL del lado correspondiente, 18 PWH/PWL, 301 micro/pivotes bajos 2x2 y 263 pivotes altos 2x2, adem?s de algunos extremos de apertura. La selecci?n del nivel m?s cercano prioriz? a menudo pivotes de sesi?n; los niveles diarios/semanales no fueron siempre el objetivo m?s cercano.

## Interpretaci?n

La sesi?n completa mejora la validez del filtro de liquidez: ahora se puede saber si un nivel diario/semanal fue tocado antes de la entrada potencial. Sin embargo, el cambio 2x2 ? 1x1 vuelve a modificar sustancialmente la tasa de toques. El resultado 24/41 no autoriza elegir 1x1: sigue siendo una sensibilidad a una definici?n de pivote m?s ruidosa.

Los porcentajes son frecuencia de toque de un nivel geom?trico seleccionado, **no win rate, expectancy ni rentabilidad**. No existe todav?a una operaci?n definida con fill, stop, gesti?n, spread, comisi?n, slippage o R m?ltiple. Los 41 eventos tampoco son independientes y a?n requieren clasificaci?n visual humana.

## Siguiente fase

1. Revisar los siete gr?ficos prioritarios y etiquetar Daily Bias, POI, reacci?n, claridad del FVG y objetivo correcto seg?n las fuentes oficiales de Fede.
2. Resolver la ambig?edad de la tercera variable 2026 y la definici?n visual de CISD/SMT antes de convertirlas en gates autom?ticos.
3. Construir entradas/salidas ejecutables y una regla de stop/BE/TP sin optimizar sobre el holdout.
4. Backtest cronol?gico con costes realistas y holdout intacto; luego paper trading prospectivo.

Sin broker, sin ?rdenes y sin dinero real. Los resultados previos B-2025 y los baselines actuales permanecen intactos.


## Precision temporal del toque - 2026-11-28

Los timestamps de MNQ 1m identifican el inicio de cada barra. La disponibilidad del IFVG se fija al cierre de la barra de su temporalidad (1m: inicio +1m; 5m/15m: bucket_end). El primer toque posterior se reporta ahora como intervalo `[lower, upper)` de un minuto, con inicio y fin de la barra que contiene el toque. Un valor inferior de 0 minutos significa que el toque ocurri? dentro de la primera vela de un minuto posterior a la disponibilidad, no que ocurri? instant?neamente. No se infiere el segundo exacto a partir de OHLC. Los totales 16/41 y 24/41 no cambian.
