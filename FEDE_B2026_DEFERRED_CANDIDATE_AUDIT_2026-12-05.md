# Fede B-2026 - cobertura de variantes del mismo barrido

Fecha: 2026-12-05

## Resultado de reconciliación

- Inventario visual amplio: 41 candidatos.
- Índice prioritario: 7 filas en 6 barridos únicos.
- Paquete manual actual: 6 eventos únicos y 7 variantes.
- Variantes adicionales del mismo barrido fuera del índice: 4.
- Variantes anteriores al representante prioritario: 1.
- Variantes disponibles al mismo instante: 1.
- Variantes posteriores: 2.
- Grupos donde el representante del paquete no es el candidato más temprano del inventario amplio: 1.

Estado: requiere reconciliar la prioridad cronológica antes de adjudicar los seis eventos. El índice de siete filas es una selección prioritaria, no el inventario completo de IFVG del mismo barrido.

## Variantes no incluidas en el paquete prioritario

| Relación | Representante actual | IFVG | Variante no incluida | IFVG | Diferencia | FVG geométricos / sin tocar | Prioridad de investigación |
|---|---|---|---|---|---:|---:|---|
| posterior | 2026-07-31|ny_am_0930_1100|prev_week_low|5m|197 | 10:30 | 2026-07-31|ny_am_0930_1100|prev_week_low|1m|995 | 10:36 | +6 min | 25 / 0 | standard_review |
| mismo instante | 2026-08-07|ny_am_0930_1100|prev_day_high|5m|191 | 10:00 | 2026-08-07|ny_am_0930_1100|prev_day_high|15m|63 | 10:00 | +0 min | 6 / 0 | standard_review |
| posterior | 2026-08-07|ny_am_0930_1100|prev_day_high|5m|191 | 10:00 | 2026-08-07|ny_am_0930_1100|prev_day_high|1m|964 | 10:05 | +5 min | 117 / 7 | standard_review |
| anterior | 2026-09-25|ny_am_0930_1100|prev_day_high|5m|192 | 10:05 | 2026-09-25|ny_am_0930_1100|prev_day_high|1m|930 | 09:31 | -34 min | 92 / 3 | standard_review |

## Lectura de los tres grupos afectados

### 31 de julio - PWL 28,212.50

El IFVG de 5m 197 está disponible a las 10:30 ET. El candidato 1m 995 aparece a las 10:36 ET, seis minutos después. Ambos comparten fecha, nivel y reclaim 10:21; el 1m es posterior, no un segundo barrido. El 5m tiene siete FVG geométricos en el recorrido al proxy y uno sin tocar; el 1m posterior tiene 25 y cero sin tocar. Esta es una diferencia de prioridad de investigación, no un filtro oficial de Fede.

El 5m presenta zona IFVG 28,192.25-28,240.50 y cierre 28,250.75. El 1m posterior presenta 28,259.00-28,264.25 y cierre 28,280.75. El gráfico 5m con paneles HTF fue inspeccionado manualmente; el gráfico 1m está localizado, pero aún no se ha adjudicado visualmente.

La lectura del gráfico local 5m muestra seis velas semanales, doce diarias, doce de 4H, doce de 1H y doce de 15m, completas y causales al IFVG. La semana previa aparece con dirección -1; el día previo con dirección +1 y posición de cierre 0.9365. Las últimas velas completas de 4H y 1H son bajistas; la vela 15m que termina a las 10:30 ET es alcista. El contexto es mixto; no se asigna Daily Bias ni HTF clarity.

El candidato de POI 5m 28,108.00-28,109.00, formado el 30-jul a las 13:00 ET, se contacta el 31-jul a las 10:11 y presenta salida direccional a las 10:12, antes del reclaim 10:21. Sigue siendo una hipótesis para revisión, no un POI confirmado por Fede.

El proxy PDH 28,410.00 ya había sido alcanzado a las 18:03 ET del 30-jul, 860 minutos antes del IFVG. El PWH alternativo 29363.50 queda a 1112.75 puntos. No se confirma ningún objetivo.

### 7 de agosto - PDH 29,686.25

El IFVG 5m 191 y el IFVG 15m 63 están disponibles ambos a las 10:00 ET sobre el mismo reclaim de las 09:58. El 15m es una variante de igual instante que no está en el índice prioritario; debe compararse visualmente, no contarse como otro barrido. El candidato 1m 964 aparece a las 10:05 ET y queda después de ambos. Los tres comparten el mismo evento de liquidez; no se promueven tres operaciones.

### 25 de septiembre - PDH 30,827.50

El candidato 1m 930 está disponible a las 09:31 ET, 34 minutos antes del representante 5m 192 disponible a las 10:05 ET. El 15m 64 llega a las 10:15 ET. Por tanto, el 5m que hoy figura como representante prioritario no es el IFVG más temprano del inventario amplio. El candidato 1m tiene 92 FVG geométricos en el recorrido y tres sin tocar; no debe omitirse por una etiqueta de prioridad geométrica.

La penetración de este nivel se registró a las 01:32 ET, fuera de las ventanas, y el reclaim a las 09:30 ET (478 minutos después). El caso sigue marcado para revisión manual; no se descarta automáticamente ni se declara válido. Si el reclaim se acepta, el 1m 09:31 debe revisarse antes que el 5m 10:05.

## Corrección de cobertura necesaria

El paquete actual contiene 7 variantes prioritarias. El inventario amplio contiene 11 candidatos dentro de los mismos seis grupos: deben incorporarse las cuatro variantes omitidas antes de cerrar la adjudicación. Para el candidato 1m del 25-sep también debe reconstruirse el snapshot HTF causal al corte de las 09:31 ET; no se debe reutilizar el snapshot de las 10:05.

La ordenación del código se corrigió para usar disponibilidad IFVG y solo después la temporalidad como desempate. Esto evita elegir un IFVG posterior únicamente porque su timeframe es menor.

## Integridad y límites

- Gráfico 5m principal del 31-jul: reports\fede_b2026_visual_review\charts\2026-07-31__ny_am_0930_1100__prev_week_low__5m__197.svg (SHA-256 aff8be0a4d11ae8a42e4f0cf3826bbd17771ded735e68c54976e026bc5f52151).
- Los cuatro gráficos de variantes omitidas están registrados con ruta y SHA-256 en el JSON; su inspección visual está pendiente.
- Los gráficos son reconstrucciones locales de MNQ, no gráficos originales del video de Fede.
- Los 35 campos manuales siguen vacíos.
- Señales: 0; operaciones de backtest: 0; trading real: deshabilitado.
