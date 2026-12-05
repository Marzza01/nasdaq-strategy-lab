# Fede F01-07 - refinamiento de precedencia y coocurrencia de M1/M2/M3

Fecha: 2026-12-05

## Resultado principal

La secuencia M1 -> M2 -> M3 es un orden de evaluacion/fallback, pero no significa que solo pueda aparecer un modelo en una jornada. En 13:20-13:27 el orador dice que en el ejemplo se dieron dos variables y que, si se perdia una operacion, quedaba la posibilidad de tomar la otra. En 16:04-16:21 identifica que se dio M3 y tambien M1.

La limitacion operativa es distinta: una vez tomada una variable, el orador dice que no busca otra; con TP o SL se retira del mercado (18:30-18:45). El plan mostrado indica un trade al dia y, si se operan ambas sesiones, uno por sesion (20:05-20:30). La coocurrencia no autoriza a apilar operaciones.

## Matriz de escenarios basada en la fuente 2026

| Modelo | Condicion descrita | Secuencia resumida | Direccion/contexto |
|---|---|---|---|
| M1 | Apertura con manipulacion/toma de liquidez | Liquidez -> reaccion a POI/FVG -> IFVG -> objetivo claro | Ejemplo temprano 09:30-10:00 ET; M1/M2 idealmente a favor de tendencia |
| M2 | No hubo entrada valida de M1; hubo expansion | Expansion -> retroceso a POI/FVG -> continuacion con IFVG | M1/M2 idealmente a favor de tendencia; ejemplo POI 5m FVG -> 1m IFVG sell |
| M3 | Expansion sin buena entrada de continuacion | Retroceso -> toma de liquidez -> reaccion a FVG/POI -> IFVG -> FVGs no alcanzados como objetivo | Un ejemplo 20-ago es long 30s con contexto global mas bajista; no generalizar |

Si las condiciones generales son malas, no operar (12:21-12:39).

## Evidencia nueva que corrige la lectura de precedencia

- 13:20-13:27: dos variables se presentaron en el mismo dia; perder una oportunidad no elimina necesariamente la siguiente.
- 16:04-16:21: el orador identifica que se dio la tercera variable y tambien la primera. Describe M1 como una venta a favor de la tendencia bajista.
- 18:30-18:45: si ya se tomo una variable al inicio, no se sigue buscando otra; con TP o SL se abandona el mercado.
- 19:29-19:30: el orador dice que lo ideal es que M1 y M2 vayan a favor de la tendencia. Se conserva como preferencia expresada, no como veto matematico universal.

La lectura correcta es: M1/M2/M3 son escenarios con orden de evaluacion, pueden coocurrir en la jornada, pero la ejecucion respeta el limite de una operacion por dia/sesion y la salida despues de TP o SL.

## Contexto HTF, temporalidades y POI

- 13:28-13:53: si la entrada se ejecuta en 1m, el orador pide comprender la tendencia/contexto de 1H, 4H y 15m.
- M3: el ejemplo 20-ago esta visualmente en 30s. No se debe convertir la referencia a 1m en un timeframe universal de ejecucion.
- M2: el ejemplo 17:18-17:45 usa FVG de 5m como POI y un IFVG de 1m para venta; se menciona un unico FVG en el camino al objetivo. Es un ejemplo concreto, no una regla universal de temporalidades ni un algoritmo general de ranking de FVG.
- M3: el ejemplo long contradirreccional 20-ago es una ilustracion; no define una excepcion general a la tendencia ni un override de Daily Bias.

## Calidad de transcripcion y cotejo

El audio original esta adquirido. La transcripcion de Descript y los subtitulos espanoles de YouTube son procesos automaticos, no verificacion humana. Se detectan errores ASR: Descript puede renderizar IFVG como IFBG y el FVG de 5 minutos como una frase semejante a 4H; los subtitulos y el frame 4K de 5m resuelven el segundo caso. No se presenta el texto ASR como transcripcion literal verificada.

## Pendientes que no se resuelven con este refinamiento

- Verificacion humana del audio.
- Replay 1H/4H continuo y emparejado con las entradas.
- Precios exactos y limites seleccionados de swing/POI.
- Regla general de seleccion entre varios FVG.
- Elegibilidad general de M3 y relacion con Daily Bias.
- Invalidation IFVG 2026: cuerpo vs mecha.
- Replay fuente-cotejado de los seis eventos locales.

F01-07 permanece parcial. No se modifican detectores, senales, backtests ni ejecucion real.

## Activos y hashes de fuente

- FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md - 29978 bytes; SHA-256 90d74398d93b65da2962a99a784b919ad08c3830fa085d9c5305ed59ef47fa50.
- reports\_source_caption_temp\IzV6U0RjU7k.es.vtt - 252562 bytes; SHA-256 d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e.
- reports\fede_definitive_2026_primary_visual_evidence_2026-12-05\manifest.json - 25690 bytes; SHA-256 5269cc6b9589e1cf067f5505e97f3ec32c91689f74403648c6888f604a1380e0.
- reports\fede_definitive_2026_model3_context_sequence_2026-12-05\manifest.json - 3646 bytes; SHA-256 6e174d74c7e55deb5e2ac36c4abcf7c71b2994014fd2f27e2e67ba6d1b28db9c.
- reports\fede_definitive_2026_model2_poi_visual_evidence_2026-12-05\manifest.json - 4916 bytes; SHA-256 597fc4cbcf41365c2a124466f1345fffa5152a553b56f137fd04c58122f00e10.

Referencias visuales: reports/fede_definitive_2026_primary_visual_evidence_2026-12-05/manifest.json; reports/fede_definitive_2026_model3_context_sequence_2026-12-05/manifest.json; reports/fede_definitive_2026_model2_poi_visual_evidence_2026-12-05/manifest.json.
