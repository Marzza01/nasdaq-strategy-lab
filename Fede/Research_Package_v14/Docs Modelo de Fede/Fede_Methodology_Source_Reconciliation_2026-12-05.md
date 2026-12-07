# Fede — Reconciliación de fuentes y corrección de auditoría

**Fecha:** 5 de diciembre de 2026  
**Estado:** revisión documental completada parcialmente; pendiente aplicar al repositorio y adjudicar los eventos B-2026.

## 1. Corrección importante respecto a la auditoría anterior

La versión anterior de `Fede_Risk_Management_2026_Audit.md` atribuía al audio de la estrategia definitiva 2026 los apartados sobre:

- tres pilares y cinco puntos;
- temporalidades 1D/4H/1H, 15m/30m y 5m/3m/1m;
- lateralización y acumulación como condiciones explícitas de no operar;
- referencias temporales 26:41–28:02.

Esa atribución era incorrecta. La transcripción del audio definitivo 2026 termina aproximadamente en 22:16 y el archivo de audio dura 22:25.9. Los pasajes de 26–28 minutos corresponden a **Bootcamp Day 37 — Cuándo NO hacer Trading**, cuya duración es 28:28.1.

Por tanto, los tres pilares, los cinco puntos y la explicación explícita sobre lateralización/acumulación deben clasificarse como evidencia histórica de Day 37 (2025), no como reglas demostradas de la estrategia definitiva 2026.

Esta versión corrige esa atribución y debe sustituir a la auditoría anterior para futuras decisiones metodológicas.

## 2. Inventario de fuentes efectivamente revisadas

| Fuente | Audio/transcripción | Estado |
|---|---|---|
| Estrategia definitiva 2026 | `definitive_2026_strategy.f140.m4a`, duración 22:25.9 | Transcripción completa exportada y revisada |
| Bootcamp Day 22 — Daily Bias | `fede_day22_daily_bias_audio.m4a`, duración 35:01.2 | Transcripción completa exportada y revisada |
| Bootcamp Day 37 — Cuándo NO hacer Trading | `Day 37 original audio.m4a`, duración 28:28.1 | Transcripción completa exportada y revisada; contiene errores de reconocimiento/idioma |
| Bootcamp Day 15 — Risk Management | YouTube: https://www.youtube.com/watch?v=pYtvoK5y_Uk | Título y fecha comprobados; transcripción no recuperada |
| Bootcamp Day 17 — Where to Place Your Stop Loss and Take Profit | YouTube: https://www.youtube.com/watch?v=nDY8aNVU0mA | Título y fecha comprobados; importación directa a Descript falló porque YouTube devolvió una página HTML, no un archivo multimedia directo |
| Bootcamp Day 19 — Calculate Risk and Entry Types | YouTube: https://www.youtube.com/watch?v=-FO1uJdtWPU | Título y fecha comprobados; transcripción no recuperada |

Las clases Day 15, Day 17 y Day 19 se conservan como fuentes históricas pendientes. No se atribuyen reglas adicionales a esas clases hasta recuperar sus transcripciones o sus archivos de audio/video.

## 3. Estrategia definitiva 2026: reglas confirmadas por su propia transcripción

### 3.1 Contexto y temporalidades

- El análisis comienza en temporalidades grandes y desciende a las pequeñas.
- Incluso al ejecutar en 1 minuto, Fede pide comprender qué hace la tendencia de 1H, 4H y 15m (13:28–13:53).
- La fuente 2026 revisada no formula un requisito explícito de Daily Bias, temporalidad semanal, PDH, PDL o PDCC.
- Esto no demuestra que Fede haya abandonado esas herramientas; significa que este audio 2026 no las establece como filtros obligatorios.

### 3.2 Ventanas operativas

| Sesión | Horario indicado por Fede (ET) |
|---|---:|
| Asia | “08:00–09:30 ET” sin AM/PM; hora operacional no resuelta (`ASIA_WINDOW_UNRESOLVED`) |
| Nueva York AM | 09:30–11:00 |

Fede recomienda conectarse 15 minutos antes para analizar y cerrar los gráficos al terminar la ventana (07:24–08:36).

### 3.3 Tres modelos

1. **M1 — Manipulación en la apertura.** La apertura produce una toma de liquidez/manipulación, el precio reacciona a un POI/FVG y se forma un IFVG utilizado para la entrada. Se busca un objetivo claro. La explicación sitúa el ejemplo temprano después de la apertura.
2. **M2 — Continuación.** Si no aparece la manipulación/entrada temprana, el precio puede expandir; se espera el retroceso y la continuación desde un POI. El ejemplo muestra un POI de 4H/5m, un IFVG de 1m y un único FVG en el camino al objetivo (17:18–17:35). La presencia de un único FVG aparece en ese ejemplo; no debe convertirse por sí sola en una regla universal sin cotejar el resto de la metodología.
3. **M3 — Retroceso.** Si hubo expansión pero no una buena entrada de continuación, se espera el retroceso. El ejemplo usa toma de liquidez, reacción a un POI y un IFVG, con objetivo en POI/FVG todavía no alcanzados (11:51–12:21; 14:00–15:30).

Fede resume que las entradas se componen de toma de liquidez, IFVG y objetivo claro (10:02–10:30; 12:07–12:21). El reconocimiento automático transcribe a veces IFVG como “IFBG” y FVG como “fair value up”; cuando la palabra exacta sea determinante, cotejar con el audio.

Los modelos son alternativas, no oportunidades acumulativas: una vez que se toma una variable, no se sigue buscando otra en esa misma sesión; con TP o SL se termina la sesión (18:24–18:40).

### 3.4 Riesgo y gestión

| Área | Evidencia 2026 | Marca de tiempo | Alcance |
|---|---|---:|---|
| Riesgo por operación | Entre 0.5% y 0.7% por trade | 20:05–20:30 | Regla explícita; el reconocimiento repite parcialmente el extremo superior |
| Frecuencia | Un trade al día; si opera ambas sesiones, uno por sesión | 20:05–20:30 | Regla explícita |
| Límite de sesión | Un TP y se retira; o un SL y se retira | 18:24–18:40; 20:05–20:30 | Regla explícita |
| Break-even | Suele mover el SL cuando el precio alcanza el primer máximo/mínimo intermedio que no es el objetivo final | 17:51–18:24 | Regla explícita; el nivel exacto del nuevo SL no queda cuantificado |
| SL de ejemplo | En el ejemplo bajista, SL por encima del máximo y objetivo en el mínimo | 18:00–18:24 | Ejemplo, no fórmula universal |
| Objetivo | Debe existir un objetivo claro; el ejemplo de retroceso apunta a POI/FVG no alcanzados | 10:02–10:30; 15:00–15:30 | Requisito explícito; no hay distancia universal |
| RR | Se muestran ejemplos 1:1 y 1:1.3 | 15:11–15:30; 19:30–20:00 | Ejemplos, no ratios obligatorios |
| Abstención | Si el día presenta malas condiciones en general, Fede no opera | 12:21–12:39 | Regla general explícita; el audio 2026 no define allí lateralización/acumulación como filtros concretos |

No se debe asumir que “break-even” significa siempre mover exactamente al precio de entrada: Fede habla de mover el stop a una zona que evite terminar en pérdida, pero no cuantifica el nivel.

Tampoco se debe deducir un límite agregado diario de riesgo cuando se operan ambas sesiones. El audio establece un trade por sesión, pero no formula una regla adicional de pérdida máxima diaria.

## 4. Bootcamp Day 22 (2025): Daily Bias y jerarquía histórica

La transcripción de Day 22 sí documenta Daily Bias y una jerarquía temporal más extensa:

- Weekly: contexto de las semanas anteriores y posibles zonas de liquidez semanal; Fede dice que suele hacer esta lectura los lunes (02:00–02:30).
- Daily: identificar la tendencia/dirección del día y revisar FVG, zonas de liquidez, previous day high y previous day low (02:30–03:02; 10:21–10:37).
- 4H y 1H: estructura, BOS, puntos de interés y liquidez (03:02–03:42).
- 15m: lectura de order flow y confirmación (03:42–05:30).
- 5m/3m/1m: temporalidades inferiores para ejecución cuando existe claridad en las superiores (06:42–07:06).
- Si Daily y Weekly difieren, Fede indica operar sobre Daily y 4H (08:00–08:40).
- Define PDH/PDL como el máximo y mínimo de la vela diaria anterior y PDCC como Previous Day Candle Close (10:30–12:30).
- Los BOS/MSS de temporalidades inferiores pueden ser retrocesos respecto a la tendencia de temporalidades superiores (09:24–10:21).
- Si 4H/1H no ofrecen claridad, no se debe bajar a temporalidades menores para forzar una entrada (06:27–07:22).

**Clasificación:** reglas históricas de Day 22 (2025). No trasladarlas automáticamente a la estrategia definitiva 2026 sin una fuente 2026 que confirme su vigencia.

## 5. Bootcamp Day 37 (2025): cinco puntos, tres pilares y cuándo no operar

La transcripción recuperada de Day 37 enumera cinco puntos de evaluación (00:42–01:30):

1. Daily Bias.
2. Continuación o retroceso.
3. Contexto de temporalidades superiores.
4. Puntos de interés (POI).
5. Order Flow.

También describe tres pilares de temporalidades (08:27–08:47):

| Pilar | Temporalidades |
|---|---|
| Superior | 1D, 4H, 1H |
| Intermedio | 15m, 30m |
| Inferior | 5m, 3m, 1m |

Day 37 añade que no se debe descender a temporalidades menores si no existe claridad en las superiores (14:11–14:30). Identifica como mal momento para operar una acumulación o tendencia lateral, y como buen momento la claridad en los tres pilares y cinco puntos (27:41–28:02).

**Clasificación:** evidencia histórica de Day 37 (2025), no evidencia directa de la estrategia definitiva 2026. La transcripción está en inglés y presenta errores de reconocimiento/traducción en algunos términos; validar contra el audio antes de automatizar nombres o reglas ambiguas.

## 6. Reglas de integridad para la investigación B-2026

- Mantener separadas las reglas 2026 y las reglas históricas de Day 22/Day 37.
- No etiquetar Daily Bias, Weekly, PDH/PDL/PDCC, tres pilares o cinco puntos como obligatorios en 2026 basándose solo en los Bootcamps 2025.
- Sí conservar como requisito 2026 el contexto de 1H/4H/15m para operaciones ejecutadas en 1m.
- No crear una entrada solo por un sweep: verificar la secuencia de toma de liquidez, reacción a POI/FVG, IFVG y objetivo claro.
- No convertir el único FVG observado en el ejemplo M2 en un filtro universal sin confirmación adicional.
- Respetar una operación por sesión y terminar esa sesión tras TP o SL.
- Registrar el movimiento a BE como condicionado al primer swing intermedio que no sea el objetivo; dejar la ubicación exacta pendiente.
- No fijar RR universal a partir de los ejemplos 1:1 y 1:1.3.
- No inventar edad máxima de FVG, timeout de reclaim, ni desempates entre temporalidades.
- Recordar que los seis eventos B-2026 son reconstrucciones independientes de datos MNQ, no operaciones originales de Fede.

## 7. Estado de los seis eventos B-2026

| Evento | Hallazgo previo | Qué puede afirmarse con las fuentes revisadas | Pendiente |
|---|---|---|---|
| 03-06-2026 | Sweep/reclaim en la misma vela; FVG posterior al reclaim | La definición 2026 de toma de liquidez contempla penetración que no logra cerrar más allá del nivel; la vela compartida no invalida automáticamente el sweep | POI, reacción e IFVG posterior |
| 31-07-2026 | Reclaim retrasado; dos IFVG | La fuente 2026 no define timeout universal | Continuidad, relevancia del POI y selección de IFVG |
| 07-08-2026 | Penetración en una franja previamente etiquetada Asia; empate 5m/15m a las 10:00 en una variante | Asia no puede darse por válida hasta resolver AM/PM; NY AM 09:30–11:00 ET sí está definida. No hay regla 2026 de desempate 5m/15m | Recalcular elegibilidad temporal sin asumir 08:00–09:30 AM; conservar empate para adjudicación |
| 25-09-2026 | Penetración 01:32 ET; candidato 1m 09:31 ET; FVG creado 01:31 y disponible 01:32 | No se ha establecido que el sweep deba ocurrir dentro de la misma ventana de la entrada ni una edad máxima universal del FVG | Relevancia del POI y continuidad causal de la secuencia |
| 07-10-2026 | FVG previo al sweep por 4 minutos; sweep/reclaim en una vela | La fuente 2026 no exige que el FVG nazca después del sweep | Confirmar reacción al POI después del sweep e IFVG antes de entrar |
| 14-10-2026 | Sweep/reclaim en una vela durante una franja etiquetada Asia; FVG posterior | La validez de la ventana Asia sigue sin resolverse por AM/PM; coincidencia en una vela no invalida automáticamente el sweep | Revisar POI, reacción e IFVG, manteniendo pendiente la elegibilidad de sesión |

Ninguno de estos seis eventos queda adjudicado por este documento. La reconstrucción MNQ no demuestra por sí sola que Fede hubiera aceptado una operación.

## 8. Acceso al código y siguiente trabajo

- El equipo que contiene el repositorio, `DESKTOP-VA9BGV3`, aparece desconectado.
- Hay otro dispositivo online (`DESKTOP-NE02F0F`), pero no se asume que contenga el repositorio ni se inspecciona como sustituto.
- La búsqueda de repositorios instalados en GitHub no encontró `nasdaq-strategy-lab`; el estado de proyecto previamente aportado indica que no había remoto Git configurado.
- No se han realizado commits, cambios de código ni pruebas nuevas en esta continuación.

Siguientes pasos cuando se recupere el acceso:

1. Reabrir el paquete de adjudicación manual de seis eventos y sus 35 campos por evento.
2. Incorporar las correcciones de procedencia: Day 22/Day 37 son históricos; el audio definitivo 2026 es una fuente distinta.
3. Revisar las secuencias de cada evento sin rellenar campos que no tengan evidencia.
4. Diagnosticar los diez fallos de la suite completa que constaban en el último checkpoint, sin confundirlos con las pruebas focalizadas aprobadas.
5. Recuperar las transcripciones de Day 15, Day 17 y Day 19 antes de adjudicar reglas históricas adicionales de gestión de riesgo y tipos de entrada.
6. Implementar solo reglas que hayan sido reconciliadas y ejecutar regresiones antes de marcar cada bloque como terminado.

**Conclusión:** la estrategia definitiva 2026 tiene reglas confirmadas de riesgo, frecuencia, sesiones, tres modelos, contexto 1H/4H/15m y una condición general de abstención ante malas condiciones. Los cinco puntos, tres pilares y reglas explícitas sobre lateralización/acumulación pertenecen a Day 37 (2025). Daily Bias, Weekly, PDH/PDL y PDCC están documentados en Day 22 (2025). Su vigencia en 2026 queda sin confirmar.
