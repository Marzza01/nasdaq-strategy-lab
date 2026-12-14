# Fede B-2026  auditoria geometrica de POI entre temporalidades

Fecha: 2026-12-05
Tarea: F01-03 / F01-07  seleccion de POI y contexto HTF

## Alcance y limites

Se comparan exclusivamente los limites geometricos de los 11 FVG candidatos ya registrados en los seis grupos de barrido. El analisis calcula solapamiento, contencion y separacion entre zonas de distintas temporalidades.

La estrategia definitiva 2026 contiene un ejemplo concreto de 5m FVG como POI seguido de 1m IFVG como referencia de entrada. La fuente no establece que el solapamiento geometrico sea un requisito universal, ni un ranking entre zonas 5m/15m. Por ello, los resultados siguientes son candidatos de revision, no POI validados.

Los candidatos IFVG conservan el limite de procedencia ya documentado: el detector usa el cierre corporal estricto de Day 28 / 2025; la fuente definitiva 2026 no resuelve cuerpo frente a mecha. Los seis eventos son reconstrucciones independientes de MNQ y no tienen replay emparejado en el video revisado de Fede (0/6).

## Resumen

- Variantes: 11 en 6 eventos unicos.
- Grupos con mas de una temporalidad: 3; grupos de una sola temporalidad: 3.
- Comparaciones geometricas por pares: 7; solapadas: 4; disjuntas: 3.
- Eventos con interseccion positiva comun entre todas sus variantes: 1.

## Zonas y cronologia por evento

| Fecha | TF | FVG [inferior, superior] | FVG disponible ET | IFVG disponible ET | Edad al reclaim (min) |
|---|---:|---:|---|---|---:|
| 2026-06-03 | 1m | [30585.75, 30593.75] | 09:54 | 09:55 | -4 |
| 2026-07-31 | 1m | [28259.00, 28264.25] | 10:06 | 10:36 | 15 |
| 2026-07-31 | 5m | [28192.25, 28240.50] | 10:15 | 10:30 | 6 |
| 2026-08-07 | 1m | [29623.25, 29630.50] | 08:02 | 10:05 | 116 |
| 2026-08-07 | 5m | [29685.50, 29738.00] | 08:40 | 10:00 | 78 |
| 2026-08-07 | 15m | [29685.50, 29801.75] | 09:00 | 10:00 | 58 |
| 2026-09-25 | 1m | [30809.25, 30820.25] | 01:32 | 09:31 | 478 |
| 2026-09-25 | 5m | [30809.25, 30838.00] | 01:40 | 10:05 | 470 |
| 2026-09-25 | 15m | [30813.00, 30846.25] | 02:00 | 10:15 | 450 |
| 2026-10-07 | 1m | [31255.50, 31260.75] | 10:23 | 10:28 | 3 |
| 2026-10-14 | 1m | [30585.25, 30588.50] | 08:43 | 08:47 | -7 |

## Comparaciones entre temporalidades

| Fecha | Par TF | Relacion geometrica | Solapamiento (puntos) | Separacion (puntos) |
|---|---|---|---:|---:|
| 2026-07-31 | 1m / 5m | disjoint | 0.00 | 18.50 |
| 2026-08-07 | 1m / 5m | disjoint | 0.00 | 55.00 |
| 2026-08-07 | 1m / 15m | disjoint | 0.00 | 55.00 |
| 2026-08-07 | 5m / 15m | a_contained_in_b | 52.50 | 0.00 |
| 2026-09-25 | 1m / 5m | a_contained_in_b | 11.00 | 0.00 |
| 2026-09-25 | 1m / 15m | partial_overlap | 7.25 | 0.00 |
| 2026-09-25 | 5m / 15m | partial_overlap | 25.00 | 0.00 |

## Hallazgos relevantes

### 31 de julio  5m y 1m no comparten zona

El FVG 5m [28,192.25, 28,240.50] y el FVG 1m [28,259.00, 28,264.25] estan separados por 18.50 puntos. El IFVG 5m esta disponible a las 10:30 y el IFVG 1m a las 10:36. Por geometria, la zona 1m no es una subzona del FVG 5m de esta variante. Esto no descarta que hubiera otro POI relevante: solo impide afirmar que estas dos zonas son la misma zona o que se solapan.

### 7 de agosto  solapamiento 5m/15m y empate temporal

El FVG 5m [29,685.50, 29,738.00] queda contenido en el FVG 15m [29,685.50, 29,801.75], con 52.50 puntos de solapamiento. Ambos IFVG estan disponibles a las 10:00 ET. El FVG 1m [29,623.25, 29,630.50] esta separado de ambos por 55.00 puntos. La geometria respalda una confluencia 5m/15m, pero no decide cual temporalidad debe prevalecer ni convierte el 1m en trigger de esas zonas.

### 25 de septiembre  interseccion comun 1m/5m/15m

El FVG 1m [30,809.25, 30,820.25] queda contenido en el FVG 5m [30,809.25, 30,838.00]. El FVG 15m [30,813.00, 30,846.25] se solapa parcialmente con ambos. La interseccion comun de las tres zonas es [30,813.00, 30,820.25], de 7.25 puntos. El IFVG 1m aparece a las 09:31 ET, antes que el 5m (10:05) y el 15m (10:15).

La posible secuencia 5m FVG POI -> 1m IFVG merece inspeccion prioritaria por su solapamiento geometrico. Sin embargo, el FVG 5m estaba disponible desde las 01:40 ET y tenia 470 minutos al reclaim de las 09:30; el FVG 1m estaba disponible desde la 01:32 y tenia 478 minutos. La penetracion inicial tambien fue a la 01:32, fuera de las ventanas de estrategia revisadas. La fuente no define un maximo universal de antiguedad del FVG, por lo que no corresponde descartarlo por edad ni aceptarlo automaticamente.

### 3 de junio, 7 de octubre y 14 de octubre  comparacion multi-TF no disponible

Cada uno de estos eventos tiene una sola variante IFVG en el paquete actual. No puede afirmarse con este conjunto si existe una zona FVG coincidente en otra temporalidad.

## Orden de revision POI recomendado

1. **25 de septiembre:** comprobar visualmente si el precio reacciona desde la interseccion 1m/5m/15m antes del IFVG 1m de las 09:31; conservar explicitamente el problema de antiguedad y el barrido fuera de ventana.
2. **7 de agosto:** revisar el empate 5m/15m de las 10:00 y la confluencia de zonas; no introducir un desempate metodologico no documentado.
3. **31 de julio:** revisar la reaccion real en la zona 5m y la variante IFVG 1m posterior; las zonas de los dos candidatos no se solapan.
4. **3 de junio, 7 de octubre y 14 de octubre:** requieren evidencia de otra temporalidad antes de cualquier comparacion multi-TF.

Este orden es una prioridad de investigacion geometrica, no un ranking de entradas ni una recomendacion de trading.

## Decision de ingenieria

- No se modifica el paquete manual ni se rellena ninguno de los 35 campos de decision por evento.
- No se cambia la seleccion de variantes ni se declara valido un POI.
- Daily Bias, alineacion HTF, modelo M1/M2/M3, entry, stop, BE y TP permanecen manuales o sin adjudicar.
- Senales: 0; operaciones de backtest: 0; ejecucion real: deshabilitada.
