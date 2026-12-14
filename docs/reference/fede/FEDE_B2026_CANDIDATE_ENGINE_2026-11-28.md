# Fede 2026 - candidato independiente B-2026

Fecha: 2026-11-28

## Estado y alcance

Se implemento un primer motor de evaluacion de evidencia y dos manifiestos de revision. **No es todavia una reproduccion completa de la estrategia, no es un backtest y no genera ordenes.** El motor solo acepta evidencia anotada; no convierte automaticamente OHLCV en Daily Bias, claridad visual, POI ni seleccion discrecional de liquidez.

B-2025 y los resultados historicos permanecen congelados. El hibrido tampoco se modifica.

## Reglas derivadas de las fuentes

La fuente de mayor prioridad es el video oficial de estrategia definitiva de Fede, publicado el 2026-08-27, especialmente 06:00-14:00 (ventanas y tres modelos), 14:00-20:00 (ejemplos y break-even) y 20:00-22:00 (riesgo). El Rulebook conserva los enlaces y marcas de tiempo.

- Ventanas ET: Asia 08:00-09:30 y NY AM 09:30-11:00.
- Orden de oportunidad: manipulacion; si no aparece, continuacion; si tampoco, retroceso.
- Manipulacion: toma de liquidez en la apertura, reaccion en POI e IFVG para dirigirse a un objetivo claro.
- Continuacion: si no aparece manipulacion/entrada temprana, la apertura puede expandir; esperar retroceso a POI y continuacion con IFVG.
- Retroceso: solo despues de no encontrar oportunidad valida en las dos primeras; esperar zona significativa y el modelo correspondiente. La transcripcion no formaliza completamente este tercer caso.
- Riesgo de la version 2026: 0,5%-0,7%; maximo un trade por sesion/ventana elegida.
- El contexto HTF/Daily Bias y las condiciones generales del dia siguen siendo necesarios. No forzar entradas cuando no hay claridad.
- Dia 28: IFVG requiere cierre del cuerpo mas alla del gap; la mecha sola no basta. El creador describe un unico FVG claro en el camino a la liquidez objetivo y propone cambiar de temporalidad si hay varios. Esta claridad debe revisarse visualmente; un conteo geometrico no la demuestra.

El detalle del Bootcamp 2025 se conserva como explicacion historica, pero no se impone como requisito nuevo cuando la estrategia 2026 no lo exige. SMT y CISD no se convirtieron en gates universales.

## Motor implementado

Archivo: `fede_b2026_candidate.py`.

- `B2026Evidence` representa cada condicion como `True`, `False` o `None`. `None` significa desconocido y no se convierte silenciosamente en ausencia de oportunidad.
- `evaluate_b2026_candidate()` aplica ventanas, riesgo, limite de una operacion, direccion del Daily Bias y evidencia comun: dia apto, HTF claro, contexto de liquidez, IFVG, objetivo claro y un FVG visualmente claro en el camino.
- Manipulacion tiene prioridad y requiere sweep y reaccion en POI.
- Continuacion solo se evalua cuando la ausencia de manipulacion esta explicitamente anotada; requiere expansion de apertura y retroceso a POI.
- El tercer modelo solo se evalua cuando las dos oportunidades anteriores estan explicitamente ausentes. Incluso con evidencia positiva devuelve `manual_review_required`, porque la fuente no define mecanicamente el modelo completo.
- Una oportunidad anterior desconocida o incompleta no permite saltar al siguiente modelo.
- Un resultado aceptado significa `eligible_for_backtest_only`; no habilita broker, ejecucion ni dinero real.

### Decisiones de ingenieria, no afirmaciones textuales de Fede

1. Gate fail-closed: evidencia desconocida produce revision manual.
2. El motor mantiene como gate conservador la alineacion de direccion con Daily Bias para manipulacion y continuacion. El video 2026 dice que los modelos 1 y 2 idealmente vayan a favor de tendencia; no establece la misma regla para modelo 3. Un posible desacuerdo direccional en pullback devuelve manual_review_required y nunca habilita backtest.
3. `single_clear_fvg_on_path` es una etiqueta manual. No se aprueba por el numero de zonas que devuelve el detector.
4. PDH/PDL/PWH/PWL se usan solo como targets candidatos de investigacion. No equivalen a un mapa completo de liquidez externa ni a un target oficial confirmado.
5. El tercer modelo no se automatiza hasta resolver su definicion con la fuente.

## Manifiestos historicos generados

### Ventanas de contexto

`reports/fede_b2026_candidate_review_manifest_132.csv` contiene 264 filas: 132 fechas por dos ventanas. Hay 256 filas con contexto previo completo y 8 incompletas; faltan 2 contextos de dia anterior y 8 contextos de semana anterior (pueden solaparse). No se hace forward-fill ni se inventan etiquetas. Las columnas de estrategia siguen vacias.

### Eventos para revision visual

`reports/fede_b2026_event_review_candidates_132.csv` contiene 41 pares estructurales sweep/IFVG de la auditoria anterior:

| Timeframe del IFVG | Candidatos | Sesiones con candidato |
|---|---:|---:|
| 1m | 28 | 24 |
| 5m | 9 | 9 |
| 15m | 4 | 4 |

Los eventos pertenecen a 24 fechas unicas; 10 son de Asia y 31 de NY AM. Los 41 tienen contexto pre-ventana y contexto HTF al momento del IFVG disponible, usando solo barras completas con `bucket_end <= ifvg_available_at`. Esto evita que una barra HTF futura entre en la revision.

Siete candidatos se priorizan unicamente para inspeccion grafica por sensibilidad geometrica de mitigacion; **no pasan automaticamente la regla de "un FVG claro"**:

| TF | Fecha | Nivel candidato barrido | Sweep ET | IFVG ET | Target proxy |
|---|---|---|---|---|---|
| 1m | 2026-06-03 | PWH | 09:50 | 09:55 | PDL 30317.75 |
| 5m | 2026-07-31 | PWL | 10:21 | 10:30 | PDH 28410.00 |
| 5m | 2026-08-07 | PDH | 09:58 | 10:00 | PDL 29241.00 |
| 5m | 2026-09-25 | PDH | 09:30 | 10:05 | PDL 30370.75 |
| 15m | 2026-09-25 | PDH | 09:30 | 10:15 | PDL 30370.75 |
| 1m | 2026-10-07 | PWH | 10:26 | 10:28 | PWL 30356.50 |
| 1m | 2026-10-14 | PDL | 08:36 | 08:47 | PDH 30905.50 |

PWH/PWL = maximo/minimo de la semana anterior; PDH/PDL = maximo/minimo del dia anterior. Los horarios de la tabla son hora de Nueva York. Los targets son proxies del analisis anterior.

En las 41 filas, Daily Bias, calidad del dia, relevancia del POI, claridad HTF, objetivo confirmado, claridad visual del FVG y clasificacion de los tres modelos siguen sin anotar. El CSV sirve para revision manual; no representa 41 operaciones ni 41 senales.

## Pruebas

`test_fede_b2026_candidate.py`: 35 pruebas que cubren prioridad de modelos, ausencia explicita, estados desconocidos, requisitos de cada secuencia, riesgo, ventanas y DST, limite de un trade, datos faltantes, timestamps sin zona horaria, duplicados, target al lado incorrecto y prevencion de fuga de barras HTF futuras.

Comandos:

```powershell
py -3 fede_b2026_candidate.py
py -3 -m unittest test_fede_b2026_candidate.py -v
```

## Proximas puertas antes de un backtest

1. Abrir los 25 casos del paquete visual y contrastar sweep, POI, IFVG, objetivo y claridad de FVG con ejemplos visuales de las fuentes de Fede. El manifiesto aporta horas y contexto; aun no se ha hecho esa validacion visual.
2. Anotar Daily Bias manualmente desde estructura semanal/diaria/4H/1H, no desde PDCC aislado; marcar dias de no-operacion y claridad HTF.
3. Confirmar el objetivo de liquidez real y el POI; los niveles diarios/semanales son proxies incompletos.
4. Resolver con la fuente el tercer modelo 2026 y cualquier ambiguedad de la secuencia antes de automatizarlo.
5. Solo despues generar trades historicos, stops/targets basados en estructura, costes y replay quote-aware. Mantener holdout cronologico intacto.

Sin broker, sin ordenes y sin dinero real.


## Revision visual y antiguedad IFVG - avance 2026-11-28

Se creo `fede_b2026_visual_review.py` y el paquete `reports/fede_b2026_visual_review/`.

- Se resolvio el timestamp real de creacion y el cierre de inversion para los 41 pares sweep/IFVG; se comprobo que la disponibilidad IFVG coincide con el cierre de la barra invertida.
- Distribucion de edad del FVG al cierre del sweep: 16 creados despues del sweep; 14 creados entre 0 y 15 minutos antes; 3 entre 15 y 60 minutos antes; 8 mas de 60 minutos antes.
- Los ocho casos antiguos incluyen tres del 2026-09-25 (1m, 5m y 15m, entre 465 y 479 minutos), tres del 2026-08-07 (1m, 5m y 15m, entre 73 y 117 minutos), uno del 2026-06-18 (15m, 61 minutos) y uno del 2026-08-14 (15m, 65 minutos).
- Se prepararon 25 graficos SVG: los candidatos con prioridad geometrica, los 8 casos con IFVG de mas de 60 minutos y todos los pares pertenecientes a 9 sweeps con confirmacion multi-TF (22 pares; 4 grupos en tres TF y 5 grupos en dos TF). Por antiguedad, 4 grupos tienen todos sus IFVG creados despues o hasta 15m antes del sweep, 1 grupo tiene todos dentro de 60m, 2 son mixtos y 2 tienen todos sus IFVG con mas de 60m. Cada grafico incluye timeframe candidato, detalle 1m, niveles previos, target proxy, seis semanas y doce sesiones diarias completas, mas paneles 4H/1H/15m con velas completas disponibles al IFVG. La matriz `fede_b2026_htf_context_matrix_25.csv` agrega las ultimas tres velas completas de cada temporalidad y OHLC del dia/semana previos; direccion y posicion de cierre son descriptores, no Daily Bias.
- El HTML `reports/fede_b2026_visual_review/index.html` organiza la galeria; `fede_b2026_event_temporal_audit_41.csv` conserva los 41 casos y `fede_b2026_visual_annotations_template.csv` mantiene vacias las etiquetas manuales.
- No se impuso un maximo de edad: la fuente revisada no define un limite universal. Los IFVG antiguos quedan marcados para revision, no descartados.
- No se anoto Daily Bias ni se generaron senales. Las barras posteriores al evento se muestran solo como inspeccion historica y no son evidencia previa a la entrada.

La revision visual aun no equivale a validacion manual de los graficos ni a un backtest. Las 14 pruebas del paquete visual comprueban timestamps, causalidad HTF, graficos SVG y que no se rellenen etiquetas de bias.

## Investigacion de objetivos candidatos - 2026-11-28

Se anadio una investigacion separada de objetivos proxy. `fede_b2026_alternative_targets.py` usa pivotes 2x2, micro-pivotes 1x1 y extremos de apertura 5m/15m confirmados antes del IFVG. Los proxies PDH/PDL/PWH/PWL se excluyen por falta de barras MNQ 1m de Globex completo. La sensibilidad fue alta: 2x2 toco 8/30 niveles elegibles (26,7 %) y 1x1 toco 18/34 (52,9 %) hasta el cierre de la ventana. No son win rates ni reglas de Fede. Siete graficos SVG comparan ambos niveles. Ver `FEDE_B2026_TARGET_RESEARCH_2026-11-28.md`.


## Consola manual integrada con el motor - 2026-11-29

La primera consola de 24 campos no cubria toda la estructura REVIEW_FIELDS del motor. Se creo el esquema centralizado fede_b2026_review_schema.py y la plantilla v3 con 35 campos, que cubre las 17 dimensiones del motor y conserva 7 candidatos sin etiquetas. Cada fila incluye candidate_timestamp copiado del ifvg_available_at del manifiesto original; el validador confirma zona horaria, fecha y ventana.

fede_b2026_review_validation.py traduce las anotaciones a B2026Evidence y ejecuta evaluate_b2026_candidate() para validar setups de manipulacion y continuacion. Exige que los modelos previos esten explicitamente ausentes antes de avanzar en la secuencia, que la direccion coincida con Daily Bias, riesgo de 0,5%-0,7%, una sola oportunidad valida por fecha/ventana y evidencia de entrada/stop/BE/TP. El tercer modelo puede quedar documentado, pero el backtest gate permanece bloqueado porque su definicion sigue incompleta en la fuente 2026.

No se rellenan automaticamente Daily Bias, sweep, POI, IFVG visual ni seleccion de modelo. Los 7 casos siguen pendientes de adjudicacion humana. Esto mejora la calidad de la puerta de evidencia, no demuestra rentabilidad ni constituye un backtest.


## Reconciliacion de direccion y gestion por sesion - 2026-11-29

El video primario 2026 (00:56-02:07, 18:32-18:56, 19:20-19:54 y 20:05-20:30) confirma que psicologia/plan de riesgo son esenciales, que tras un TP o SL se termina la sesion y no se busca otro modelo, y que si se operan ambas ventanas se limita a un trade por ventana. El motor conserva el limite de una operacion por ventana.

La fuente recomienda que los modelos 1 y 2 sean idealmente a favor de tendencia. Por eso el motor conserva su filtro conservador de direccion para manipulacion/continuacion. No se debe extender esa afirmacion al modelo 3: una direccion distinta al Daily Bias en pullback ahora se devuelve como manual_review_required con blocker de direccion no definida por la fuente, y el modelo sigue no elegible para backtest. La evidencia primaria y sus limites estan en FEDE_PRIMARY_VIDEO_RULE_AUDIT_2026-11-29.md.

La gestion de break-even aparece como ejemplo frecuente al llegar a un primer swing intermedio que no es el TP (17:52-18:23), pero no define una regla universal. La consola registra la regla manualmente; el simulador aun no implementa movimiento automatico de stop. No se fijan R:R universales a partir de ejemplos 1:1 o 1:1.3.
