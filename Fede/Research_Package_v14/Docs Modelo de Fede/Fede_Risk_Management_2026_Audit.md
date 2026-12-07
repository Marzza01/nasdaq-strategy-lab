# Fede — Auditoría de gestión operativa y riesgo (estrategia definitiva 2026)

**Fecha de revisión:** 5 de diciembre de 2026  
**Estado:** hallazgos documentales; todavía no implementados en el repositorio.

## Fuente primaria revisada

- Audio original de la estrategia definitiva 2026, duración aproximada 22:26.
- Proyecto de Descript: https://web.descript.com/7ed08016-2e15-4725-b320-2f77bd61776f/a06d3
- Transcripción exportada con marcas de tiempo. La transcripción automática contiene errores ASR en términos como IFVG/IFBG; verificar el audio cuando la palabra exacta afecte una regla.

## Reglas confirmadas por la fuente 2026

| Área | Evidencia de la fuente | Marca de tiempo | Estado de interpretación |
|---|---|---:|---|
| Riesgo por operación | Fede indica arriesgar entre 0.5% y 0.7% en cada trade. | 20:05–20:30 | Regla explícita. La transcripción repite parcialmente el extremo superior; conservar el rango como 0.5–0.7% y cotejar el audio si se requiere precisión literal. |
| Frecuencia | Un trade por día; si opera ambas sesiones, un trade por sesión. | 20:05–20:30 | Regla explícita. No se deduce un límite agregado diario para ambas sesiones. |
| Salida | Un TP y se retira; o un SL y se retira. | 18:24–18:40; 20:05–20:30 | Regla explícita. |
| Break-even | Suele mover el SL cuando el precio alcanza el primer máximo/mínimo intermedio que no es el objetivo final. | 17:51–18:24 | Regla explícita, pero el nivel exacto de desplazamiento no queda cuantificado. No asumir que siempre se coloca exactamente en el precio de entrada. |
| SL de ejemplo | En un ejemplo bajista, SL por encima del máximo y objetivo en el mínimo. | 18:00–18:24 | Ejemplo, no fórmula universal. |
| Objetivo | Debe existir un objetivo claro; se apuntan POI aún no alcanzados, incluidos FVG no alcanzados en los ejemplos. | 10:02–10:30; 15:00–15:30 | Requisito explícito de objetivo claro; no hay regla universal de distancia ni RR fijo. |
| RR | En ejemplos aparecen 1:1 y 1:1.3. | 15:11–15:30; 19:30–20:00 | Ejemplos, no objetivos universales. |
| Horarios | Asia: el audio dice “08:00–09:30 ET” pero omite AM/PM; NY AM: 09:30–11:00 ET. | 07:24–08:36 | NY AM queda definida. La hora Asia no queda operacionalmente resuelta; 20:00–21:30 ET es plausible, no confirmado. El guardrail local bloquea Asia. |
| Preparación/cierre | Analizar 15 minutos antes y cerrar los gráficos al terminar la sesión. | 08:19–08:36 | Recomendación explícita. |
| Contexto HTF | Empezar en temporalidades grandes; incluso para una operación en 1m, comprender la tendencia de 1H, 4H y 15m. | 13:28–13:53 | Regla explícita. |
| No operar | Si el día presenta malas condiciones generales, no operar. Los mercados laterales/acumulativos son malos contextos; operar cuando hay claridad en los tres pilares y cinco puntos. | 12:21–12:39; 26:41–28:02 | Regla explícita de abstención. El video 2026 menciona los tres pilares y cinco puntos, pero no los enumera en esa sección. |

## Tres modelos de entrada: lectura del video 2026

1. **Modelo 1 — Manipulación en la apertura.** En la apertura, el precio toma liquidez/manipula, reacciona a un POI/FVG y produce un IFVG que sirve de entrada. El objetivo debe estar claro. La ventana de ejemplo es aproximadamente 09:30–10:00 ET.
2. **Modelo 2 — Continuación.** Si no aparece la manipulación/entrada temprana, el precio puede expandir; se espera un retroceso y continuación. En el ejemplo, el precio entra en un POI de 4H/5m, produce un IFVG de 1m y existe un único FVG en el camino hacia el objetivo. El ejemplo ocurre aproximadamente 10:00–11:00 ET.
3. **Modelo 3 — Retroceso.** Si hubo expansión pero no una buena entrada de continuación, se espera un retroceso. El ejemplo mostrado utiliza toma de liquidez, reacción a un POI y IFVG, apuntando a POI/FVG que el mercado aún no alcanzó. La explicación resumida es menos precisa que la de los modelos 1 y 2; no completar sus condiciones faltantes por inferencia.

Fede dice que las tres variables comparten toma de liquidez e IFVG (12:07–12:21). Si ya se tomó una variable en la sesión, no se sigue buscando otra: con TP o SL se termina (18:24–18:40). Por tanto, los modelos son alternativas de la sesión, no entradas acumulativas.

## Reglas de integridad para el backtest

- No crear una entrada solo porque haya ocurrido un sweep: se requiere la secuencia de POI/FVG, IFVG y objetivo claro descrita en la fuente.
- No contar más de una operación por sesión; si se simulan ambas sesiones, respetar una por sesión.
- Después del primer TP o SL de esa sesión, no aceptar otra variable como una segunda oportunidad.
- Registrar el movimiento a break-even como evento condicionado al primer swing intermedio que no sea el objetivo; la ubicación exacta del nuevo SL sigue pendiente de especificación.
- No fijar RR universal a partir de los ejemplos 1:1 y 1:1.3.
- No derivar un máximo agregado diario de riesgo cuando se operan ambas sesiones: la fuente no lo declara.
- No operar cuando las condiciones generales sean malas o el contexto esté lateral/acumulativo.
- Mantener las marcas horarias en hora de Nueva York (ET) hasta convertirlas con una regla de zona horaria y horario de verano explícita.

## Diferencias históricas que deben permanecer separadas

- La gestión de riesgo de 0.5–0.7% por trade corresponde a la transcripción de la estrategia definitiva 2026.
- Las reglas de gestión de clases anteriores del Bootcamp (Day 15, Day 17 y Day 19 de 2025) no se deben importar automáticamente como reglas vigentes de 2026.
- Los tres pilares/cinco puntos se mencionan en el video 2026, pero la lista detallada encontrada en Day 37 pertenece a material histórico; su equivalencia exacta con 2026 requiere cotejo adicional.

## Pendientes

1. Recuperar las transcripciones completas de Day 15, Day 17 y Day 19 para documentar la evolución histórica, sin mezclarlas con la regla 2026.
2. Verificar visualmente en el audio/video la colocación exacta del SL y el movimiento a break-even.
3. Especificar cómo medir el riesgo monetario y el tamaño de posición por contrato, según los datos y reglas de Day 19 y del instrumento.
4. Aplicar estas reglas a los seis eventos B-2026 solo después de la adjudicación manual de cada secuencia.
5. No marcar ningún test ni cambio de código como completado: el repositorio NASDAQ Strategy Lab no estaba accesible en el equipo remoto conectado durante esta revisión.

**Conclusión:** la gestión de riesgo 2026 ya tiene reglas claras de porcentaje por trade, frecuencia, salida y ventanas horarias. El cálculo de tamaño de posición y la ubicación exacta del stop/BE siguen sin estar suficientemente especificados para automatizarlos sin introducir supuestos.

## Referencias históricas del Bootcamp 2025 pendientes de transcripción

Estas clases se mantienen como evidencia histórica y no sustituyen las reglas de la estrategia definitiva 2026:

- Day 15 — Risk Management (3 de marzo de 2025): https://www.youtube.com/watch?v=pYtvoK5y_Uk
- Day 17 — Where to Place Your Stop Loss and Take Profit (5 de marzo de 2025): https://www.youtube.com/watch?v=nDY8aNVU0mA
- Day 19 — Calculate Risk and Entry Types (7 de marzo de 2025): https://www.youtube.com/watch?v=-FO1uJdtWPU

Los títulos y las fechas de publicación se comprobaron en las páginas públicas de YouTube. Las transcripciones completas todavía no se han recuperado; por ello no se atribuyen a estas clases reglas numéricas adicionales.

## Cruce preliminar con los seis eventos B-2026

Este cruce utiliza los hallazgos del expediente visual anterior. No constituye adjudicación final de ninguna operación.

| Evento | Hallazgo previo | Implicación de la fuente 2026 | Decisión actual |
|---|---|---|---|
| 03-06-2026 | Penetración y reclaim en la misma vela; FVG posterior al reclaim. | La toma de liquidez descrita en 2026 es una penetración que no consigue cerrar más allá del nivel; por ello, la coincidencia en una vela no invalida automáticamente el sweep. | Revisar POI, reacción e IFVG posterior. No descartar por la vela compartida. |
| 31-07-2026 | Reclaim retrasado; dos IFVG en la secuencia. | La fuente 2026 no define un tiempo máximo universal entre sweep y reclaim. | Revisar continuidad de la secuencia, validez del POI y cuál IFVG cumple la condición. No inventar un timeout. |
| 07-08-2026 | Penetración durante una franja previamente etiquetada Asia, aunque el candidato estaba etiquetado NY AM; empate 5m/15m a las 10:00 en una variante. | Asia no puede darse por válida hasta resolver AM/PM. NY AM 09:30–11:00 ET sí está definida. La fuente no define preferencia para empate 5m/15m. | Recalcular la elegibilidad temporal sin asumir que 08:00–09:30 AM es Asia; conservar el empate para adjudicación. |
| 25-09-2026 | Primera penetración 01:32 ET; candidato 1m 09:31 ET; FVG creado 01:31 y disponible 01:32, con 478 minutos hasta reclaim. | La sesión limita el horario operativo, pero la fuente no dice expresamente que el sweep deba ocurrir dentro de la misma ventana que la entrada. Tampoco establece una antigüedad máxima universal del FVG. | Mantener abierto: comprobar si el POI seguía relevante y si la secuencia de entrada a las 09:31 satisface los requisitos. No descartar solo por hora o edad. |
| 07-10-2026 | FVG previo al sweep por 4 minutos; sweep y reclaim en la misma vela. | La fuente exige toma de liquidez, reacción a POI/FVG e IFVG, pero no declara que el FVG deba haberse creado después del sweep. | Comprobar que el precio reaccionó al POI después del sweep y que el IFVG de entrada se formó en orden causal. |
| 14-10-2026 | Penetración y reclaim en la misma vela durante una franja etiquetada Asia; FVG posterior al reclaim. | La validez de la ventana Asia sigue sin resolverse por AM/PM. Un sweep/reclaim en una vela no es inválido por sí solo. | Revisar POI, reacción e IFVG, pero mantener bloqueada la elegibilidad de sesión hasta confirmar el horario. |

### Límites de esta evaluación

- Los horarios y secuencias de los eventos son reconstrucciones MNQ, no operaciones originales de Fede.
- La clase 2026 no resuelve por sí sola si un sweep ocurrido antes de la ventana puede alimentar una entrada posterior dentro de la ventana. Esa condición queda abierta.
- La clase no define un timeout universal del reclaim, una edad máxima del FVG ni un desempate obligatorio 5m/15m.
- La clase no establece que todo FVG deba nacer después del sweep; la causalidad que sí debe comprobarse es que el precio reaccione al POI y produzca la señal IFVG antes de la entrada.
- Ninguno de los seis eventos queda adjudicado con este cruce. Se requieren revisión visual y campos manuales por evento.


## 7. Actualizaci?n de disponibilidad hist?rica ? 7-dic-2026

Las captions autom?ticas oficiales de Day15, Day17 y Day19 ya est?n disponibles en el corpus Bootcamp 50/50:
- Day15: 960 cues; revisi?n ASR pendiente.
- Day17: 1,898 cues; revisi?n ASR preliminar realizada; visual/audio pendiente.
- Day19: 794 cues; revisi?n ASR pendiente.

Esto resuelve el bloqueo de disponibilidad documental, no el de adjudicaci?n metodol?gica. Day17 ofrece ejemplos hist?ricos de SL por invalidaci?n/liquidez, ubicaciones swing/vela IFVG/FVG, TP en liquidez, BE estructural y parciales opcionales. Todo se conserva como HISTORICAL_2025_ONLY. Ninguna regla de Day15/17/19 se importa autom?ticamente al modelo 2026.

El repositorio privado ya es accesible y est? sincronizado; falta auditar la implementaci?n real y sus pruebas. No hubo cambios de c?digo ni backtests.
