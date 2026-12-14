# Fede B-2026 — expansión de variantes del mismo barrido

Fecha: 2026-12-05

## Resultado

- Inventario visual de candidatos: 41 filas.
- Variantes reconciliadas en los seis grupos: 11.
- Eventos de liquidez únicos en el paquete: 6.
- Eventos con replay cotejado contra el video original de Fede: 0/6.
- Eventos sin replay emparejado en el video original: 6/6.
- Base del detector IFVG usado para generar candidatos: Fede Bootcamp Day 28 / historical 2025.
- Regla de cierre corporal confirmada como regla definitiva 2026: False.
- Estado de invalidación IFVG 2026: unresolved_body_vs_wick.
- Variantes preservadas en el paquete: 11.
- Variantes del mismo barrido aún omitidas: 0.
- Grupos con empate de disponibilidad IFVG más temprana: 1.
- Snapshots causales completos: 6/6.
- Gráficos con paneles HTF cotejados contra las velas fuente: 11/11.
- Gráficos inspeccionados visualmente en esta ejecución: 11/11.
- Gráficos cotejados contra el video original de Fede: 0/11.
- Gráficos con nota visual escrita: 11/11.
- Campos de decisión manual completados: 0.

El paquete conserva seis eventos de liquidez, no once operaciones. Las once filas son variantes IFVG asociadas a esos seis barridos/reclaims.

## Procedencia de los eventos y cotejo con el video

Los seis eventos son una muestra independiente reconstruida localmente a partir de datos MNQ y snapshots OHLC causales. El video definitivo 2026 revisado (publicado el 27-ago-2026) se usa como fuente metodológica, pero sus ejemplos visuales revisados corresponden a otros gráficos/fechas (17, 19 y 20-ago-2026); ninguno de estos seis eventos tiene replay emparejado con el video. Por eso source_video_timestamp permanece vacío deliberadamente y source_video_match_status queda como not_matched_in_reviewed_definitive_2026_video. No atribuir estos seis ejemplos a Fede.


## Cronología completa de las once variantes

| Fecha | TF | IFVG ET | Penetración ET | Reclaim ET | FVG disponible ET | Edad FVG al reclaim (min) | Reclaim→IFVG (min) | FVG camino/sin tocar | Clase |
|---|---:|---|---|---|---|---:|---:|---:|---|
| 2026-06-03 | 1m | 09:55 | 09:50 | 09:50 | 09:54 | -4 | 5 | 3/1 | same_window_same_bar_reclaim |
| 2026-07-31 | 5m | 10:30 | 10:07 | 10:21 | 10:15 | 6 | 9 | 7/1 | same_window_delayed_reclaim |
| 2026-07-31 | 1m | 10:36 | 10:07 | 10:21 | 10:06 | 15 | 15 | 25/0 | same_window_delayed_reclaim |
| 2026-08-07 | 5m | 10:00 | 08:31 | 09:58 | 08:40 | 78 | 2 | 33/1 | cross_window_or_outside_penetration |
| 2026-08-07 | 15m | 10:00 | 08:31 | 09:58 | 09:00 | 58 | 2 | 6/0 | cross_window_or_outside_penetration |
| 2026-08-07 | 1m | 10:05 | 08:31 | 09:58 | 08:02 | 116 | 7 | 117/7 | cross_window_or_outside_penetration |
| 2026-09-25 | 1m | 09:31 | 01:32 | 09:30 | 01:32 | 478 | 1 | 92/3 | cross_window_or_outside_penetration |
| 2026-09-25 | 5m | 10:05 | 01:32 | 09:30 | 01:40 | 470 | 35 | 18/1 | cross_window_or_outside_penetration |
| 2026-09-25 | 15m | 10:15 | 01:32 | 09:30 | 02:00 | 450 | 45 | 1/0 | cross_window_or_outside_penetration |
| 2026-10-07 | 1m | 10:28 | 10:26 | 10:26 | 10:23 | 3 | 2 | 23/1 | same_window_same_bar_reclaim |
| 2026-10-14 | 1m | 08:47 | 08:36 | 08:36 | 08:43 | -7 | 11 | 181/1 | same_window_same_bar_reclaim |

## Representante cronológico y empates por grupo

| Fecha | Representante de revisión | Primera disponibilidad IFVG | Variantes empatadas en el primer instante | Variantes del grupo |
|---|---|---|---|---|
| 2026-06-03 | 2026-06-03|ny_am_0930_1100|prev_week_high|1m|954 | 09:55 | 2026-06-03|ny_am_0930_1100|prev_week_high|1m|954 | 2026-06-03|ny_am_0930_1100|prev_week_high|1m|954 |
| 2026-07-31 | 2026-07-31|ny_am_0930_1100|prev_week_low|5m|197 | 10:30 | 2026-07-31|ny_am_0930_1100|prev_week_low|5m|197 | 2026-07-31|ny_am_0930_1100|prev_week_low|5m|197;2026-07-31|ny_am_0930_1100|prev_week_low|1m|995 |
| 2026-08-07 | 2026-08-07|ny_am_0930_1100|prev_day_high|5m|191 | 10:00 | 2026-08-07|ny_am_0930_1100|prev_day_high|5m|191, 2026-08-07|ny_am_0930_1100|prev_day_high|15m|63 | 2026-08-07|ny_am_0930_1100|prev_day_high|5m|191;2026-08-07|ny_am_0930_1100|prev_day_high|15m|63;2026-08-07|ny_am_0930_1100|prev_day_high|1m|964 |
| 2026-09-25 | 2026-09-25|ny_am_0930_1100|prev_day_high|1m|930 | 09:31 | 2026-09-25|ny_am_0930_1100|prev_day_high|1m|930 | 2026-09-25|ny_am_0930_1100|prev_day_high|1m|930;2026-09-25|ny_am_0930_1100|prev_day_high|5m|192;2026-09-25|ny_am_0930_1100|prev_day_high|15m|64 |
| 2026-10-07 | 2026-10-07|ny_am_0930_1100|prev_week_high|1m|987 | 10:28 | 2026-10-07|ny_am_0930_1100|prev_week_high|1m|987 | 2026-10-07|ny_am_0930_1100|prev_week_high|1m|987 |
| 2026-10-14 | 2026-10-14|asia_0800_0930|prev_day_low|1m|886 | 08:47 | 2026-10-14|asia_0800_0930|prev_day_low|1m|886 | 2026-10-14|asia_0800_0930|prev_day_low|1m|886 |

### 25 de septiembre — el orden del grupo cambia

El representante cronológico correcto pasa a ser el IFVG 1m 930, disponible a las 09:31 ET. El 5m 192 llega a las 10:05 y el 15m 64 a las 10:15. Los tres pertenecen al mismo PDH 30,827.50 y al mismo reclaim de las 09:30; no son tres barridos.

El FVG usado por el candidato 1m comienza a formarse a las 01:31 ET y queda disponible a las 01:32 ET, coincidiendo con la disponibilidad de la primera penetración. La recuperación no se confirma hasta las 09:30. Por eso el FVG tiene 479 minutos desde el inicio de la vela hasta el reclaim y 478 minutos desde su disponibilidad hasta el reclaim. El IFVG 1m se confirma a las 09:31, un minuto después del reclaim.

La revisión de la estrategia definitiva 2026 no encuentra un límite universal de antigüedad del FVG. Por tanto, los 478 minutos no son un veto automático: se registra la antigüedad y se exige adjudicar manualmente si esa zona seguía siendo el POI relevante. El evento continúa marcado como penetración fuera de la ventana NY AM: la primera penetración fue a la 01:32 y el reclaim a las 09:30. No se declara válido ni inválido por un umbral inventado.

Contexto HTF causal al IFVG 09:31: 15m cerrado 09:30, 1H cerrado 09:00, 4H cerrado 06:00. Para la primera penetración 01:32: 15m 01:30, 1H 01:00, 4H 22:00 (la última vela 4H corresponde al día anterior).

### 7 de agosto — empate real entre 5m y 15m

Los IFVG 5m 191 y 15m 63 quedan disponibles ambos a las 10:00 ET. El 1m 964 aparece a las 10:05. El 5m se conserva como representante técnico por desempate estable de temporalidad, pero no existe una prioridad fuente demostrada entre 5m y 15m: ambos deben compararse visualmente dentro del mismo evento.

### 31 de julio — alternativa posterior

El 5m 197 está disponible a las 10:30 ET; el 1m 995 a las 10:36. El segundo queda registrado como variante posterior del mismo PWL/reclaim, no como operación adicional.

### FVG disponibles después del reclaim

Los candidatos del 3 de junio y 14 de octubre tienen FVG disponibles cuatro y siete minutos después del reclaim, respectivamente. No se deben presentar como FVG preexistentes al reclaim; siguen como secuencias para revisión manual de POI y reacción. La auditoría no los invalida automáticamente ni los convierte en reglas.

## Inspección visual de las once variantes

- 2026-06-03|ny_am_0930_1100|prev_week_high|1m|954: Reconstrucción MNQ 1m: sweep/reclaim del PWH 30,535.75 en la misma vela a las 09:50; FVG 30,585.75-30,593.75 disponible a las 09:54, después del reclaim, e IFVG a las 09:55. El panel semanal contiene una sola vela completa, insuficiente para leer tendencia semanal. No demuestra un POI preexistente que haya causado el sweep.
- 2026-07-31|ny_am_0930_1100|prev_week_low|1m|995: Variante 1m del mismo PWL/reclaim: FVG 28,259.00-28,264.25 disponible a las 10:06; IFVG a las 10:36, seis minutos después del 5m 10:30. La zona 1m es distinta y está por encima de la zona 5m. No es un segundo barrido.
- 2026-07-31|ny_am_0930_1100|prev_week_low|5m|197: Reconstrucción MNQ 5m: mismo PWL 28,212.50; primera penetración 10:07, reclaim 10:21 e IFVG 5m 10:30. El FVG 28,192.25-28,240.50 queda disponible a las 10:15: después de la primera penetración y antes del reclaim. La vela de reclaim abre debajo del PWL y cierra encima; no es una vela que abra dentro y solo deje una mecha por debajo. Los paneles HTF muestran contexto mixto, sin etiqueta de Daily Bias.
- 2026-08-07|ny_am_0930_1100|prev_day_high|15m|63: Variante 15m del mismo PDH/reclaim: FVG 29,685.50-29,801.75 disponible a las 09:00 e IFVG 10:00, empatado con el 5m. La zona 15m es más amplia que la 5m; el empate temporal no demuestra equivalencia de POI ni preferencia metodológica.
- 2026-08-07|ny_am_0930_1100|prev_day_high|1m|964: Variante 1m del mismo PDH/reclaim: FVG 29,623.25-29,630.50 disponible 08:02 e IFVG 10:05, posterior a los IFVG 5m/15m de las 10:00. La zona 1m queda materialmente por debajo del PDH y no debe asumirse que es el mismo POI que las zonas 5m/15m.
- 2026-08-07|ny_am_0930_1100|prev_day_high|5m|191: Reconstrucción MNQ 5m: mismo PDH 29,686.25; primera penetración 08:31 (fuera de NY AM), reclaim 09:58, FVG 29,685.50-29,738.00 disponible 08:40 e IFVG 10:00. El IFVG 15m también está disponible a las 10:00; no hay prioridad fuente demostrada entre ambos marcos.
- 2026-09-25|ny_am_0930_1100|prev_day_high|15m|64: Variante 15m del mismo PDH/reclaim: FVG 30,813.00-30,846.25 disponible 02:00 e IFVG 10:15; 450 minutos de edad al reclaim. Es la variante IFVG más tardía del grupo, no un evento de liquidez adicional.
- 2026-09-25|ny_am_0930_1100|prev_day_high|1m|930: Reconstrucción MNQ 1m: PDH 30,827.50; primera penetración 01:32, reclaim 09:30 e IFVG 09:31. El FVG 30,809.25-30,820.25 queda disponible a la 01:32 y tiene 478 minutos de antigüedad al reclaim. El precio vuelve desde arriba hacia la zona en la apertura; la penetración original queda fuera de NY AM y exige adjudicación manual, sin veto automático por edad.
- 2026-09-25|ny_am_0930_1100|prev_day_high|5m|192: Variante 5m del mismo PDH/reclaim: FVG 30,809.25-30,838.00 disponible 01:40 e IFVG 10:05; 470 minutos de edad al reclaim. Llega 34 minutos después del IFVG 1m 09:31 y no representa un nuevo sweep.
- 2026-10-07|ny_am_0930_1100|prev_week_high|1m|987: Reconstrucción MNQ 1m: PWH 31,282.75; penetración/reclaim en la misma vela a las 10:26; FVG 31,255.50-31,260.75 disponible 10:23 e IFVG 10:28. Los paneles semanales/diarios muestran avance reciente, mientras 4H/1H muestran retroceso o descenso hacia el evento; 15m es mixto. La alineación 1H/4H/15m debe seguir manual.
- 2026-10-14|asia_0800_0930|prev_day_low|1m|886: Reconstrucción MNQ 1m: PDL 30,591.25; penetración/reclaim a las 08:36; FVG 30,585.25-30,588.50 disponible 08:43, siete minutos después del reclaim, e IFVG 08:47. Ese FVG no puede tratarse como el POI que causó el sweep anterior. Los paneles muestran semanal al alza, debilidad diaria reciente y contexto 4H/15m más débil; sigue sin adjudicarse.

Los once gráficos tienen cinco paneles de contexto (semanal, diario, 4H, 1H y 15m) con recuentos cotejados contra las velas completas disponibles al IFVG. Las once inspecciones de esta sección se realizaron sobre reconstrucciones locales de MNQ, no sobre capturas del video original de Fede; por eso no se consideran once cotejos de fuente. El panel semanal del 3 de junio solo tiene una vela completa y no permite adjudicar tendencia semanal. Los paneles OHLC no contienen etiquetas de Daily Bias, swing externo, estructura ni POI; las notas describen lo visible sin completar esos campos discrecionales.

## Límite metodológico de la fuente

La estrategia definitiva 2026 exige comprender el contexto de 1H, 4H y 15m y usar un FVG/POI relevante seguido de un IFVG como referencia de entrada. La fuente revisada no define una antigüedad máxima universal para un FVG. El detector que generó los IFVG candidatos usa el cierre corporal estricto de la lección histórica Bootcamp Day 28 / 2025. El video definitivo 2026 dice que el FVG se invalida, pero no especifica en el pasaje revisado si exige cierre de cuerpo o si basta una penetración por mecha. Por tanto, el cierre corporal es un proxy de ingeniería heredado, no una regla 2026 confirmada. El chequeo OHLC solo verifica geometría y cronología.

Los conteos de FVG geométricos y sin tocar son diagnósticos, no etiquetas de claridad ni filtros de Fede. El Daily Bias, la estructura HTF, el POI relevante, el modelo M1/M2/M3, el objetivo real, la entrada, el stop, BE y TP siguen sin adjudicarse.

## Integridad y estado operativo

- Variantes de cronología: reports\fede_b2026_same_sweep_chronology_11_variants_2026-12-05.csv.
- Contexto causal de seis eventos: reports\fede_b2026_same_sweep_event_time_context_6_unique_2026-12-05.csv.
- Índice de once gráficos: reports\fede_b2026_same_sweep_variant_chart_index_11_2026-12-05.csv.
- Paquete manual de seis eventos/once variantes: reports\fede_b2026_manual_adjudication_packet_6_unique_11_variants_2026-12-05.csv.
- Los 35 campos manuales por evento permanecen vacíos.
- Señales: 0; operaciones de backtest: 0; trading real: deshabilitado.
