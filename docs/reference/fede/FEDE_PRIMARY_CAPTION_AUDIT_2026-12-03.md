# Fede - auditoría ampliada de diez fuentes primarias

Fecha: 2026-12-03

## Resultado de adquisición

Se recuperaron subtítulos automáticos en español para diez fuentes del canal oficial previamente identificadas en el proyecto. La colección incluye lecciones Bootcamp y el video de la estrategia definitiva de agosto de 2026.

| Fuente | Tema | Duración aprox. | Cues | Video |
|---|---|---:|---:|---|
| Día 18 | Order Blocks | 32:30 | 2.100 | https://www.youtube.com/watch?v=cxOu2bcgDjo |
| Día 22 | Daily Bias | 35:03 | 2.292 | https://www.youtube.com/watch?v=pF3-VLd0Tgg |
| Día 26 | SMT y Protected High/Low | 19:07 | 1.152 | https://www.youtube.com/watch?v=l568b_-taTY |
| Día 28 | IFVG | 15:55 | 906 | https://www.youtube.com/watch?v=NTnjdu_rwWI |
| Día 32 | Estructura interna y externa | 22:59 | 1.378 | https://www.youtube.com/watch?v=f6s15gIdifA |
| Día 34 | CISD | 20:09 | 1.270 | https://www.youtube.com/watch?v=9p50OI_ZkOQ |
| Día 37 | Cuándo no operar | 28:30 | 1.550 | https://www.youtube.com/watch?v=nc1xNRpbQqk |
| Día 38 | Estrategia / setup A+ | 37:59 | 2.350 | https://www.youtube.com/watch?v=VYPi2B-B7aw |
| Día 47 | Top-down analysis | 28:48 | 1.630 | https://www.youtube.com/watch?v=IBQs-wdBQ6g |
| Estrategia definitiva 2026 | Tres modelos y plan operativo | 22:28 | 1.426 | https://www.youtube.com/watch?v=IzV6U0RjU7k |

**10/10 fuentes disponibles; 16.054 cues indexados.** El manifest reproducible está en reports/fede_primary_caption_audit_2026-12-03.json. Registra bytes, duración, cantidad de cues y SHA-256 por VTT. El parser está en fede_primary_caption_audit.py y sus cinco pruebas unitarias cubren formato, cronología, ausencia de cues y cierre ante fuentes faltantes.

Los subtítulos originales no se copiaron al repositorio como texto. Permanecen en reports/_source_caption_temp/ y en el archivo externo ../nasdaq-strategy-lab-source-captions-2026-12-03-expanded.zip (10 archivos; SHA-256 74CA46A9EA8263BB7C47115F56E2E60644764661BE33C192BD457B5DB25218C2). El ZIP anterior de cinco fuentes se conserva como checkpoint separado.

## Jerarquía de fuentes

La estrategia definitiva de agosto de 2026 tiene prioridad para reglas operativas actuales: horarios, modelos, riesgo y ejecución. Las lecciones Bootcamp anteriores son útiles para definir conceptos y ejemplos, pero no deben imponerse como filtros obligatorios cuando contradigan la estrategia definitiva.

Los subtítulos son automáticos. Los timestamps permiten regresar al pasaje original, pero no sustituyen la revisión de audio, gráficos, niveles y ejemplos visuales.

## 1. Día 18 - Order Blocks

**Marcas de tiempo:** 02:57–03:51; 05:58–06:55; 08:16–08:48; 09:58–10:25.

- El OB se relaciona con la última vela o serie de velas contrarias antes del cambio de tendencia/desplazamiento.
- La explicación distingue un OB extremo, previo al movimiento completo, de un OB decisional, inmediatamente antes del BOS.
- Para el modelo antiguo de OB de alta calidad, Fede enumera condiciones: dejar una ineficiencia/FVG, liderar a un BOS que produzca MSS, haber tomado liquidez antes de volver a la zona y no haber sido mitigado previamente.
- Después de un uso, la zona deja de ser considerada el mismo punto de interés para una nueva reacción.
- El dibujo del rectángulo y el límite exacto entre cuerpo y mecha no quedan estandarizados.
- La misma lección dice que el enfoque anterior de esperar obligatoriamente el regreso a un OB HTF podía producir muy pocas operaciones y hacer perder reacciones en FVG; no se presenta como condición obligatoria del enfoque actual.

**Estado:** VERIFIED como descripción histórica del concepto. PENDING para decidir qué condiciones siguen siendo obligatorias en la estrategia definitiva 2026. No añadir los filtros antiguos automáticamente al modelo B-2026.

## 2. D?a 22 - Daily Bias

**Marcas de tiempo:** 10:21?11:51; 12:46?13:53; 14:45?15:55; 16:36?17:12; 27:15?32:22.

- PDH y PDL son referencias de liquidez tomadas del m?ximo y m?nimo de la vela diaria anterior.
- PDCC significa el cierre de la vela diaria anterior.
- La lectura compara ese cierre y el desplazamiento conseguido ?o fallido? respecto a los extremos del d?a anterior y otros swings relevantes.
- En premarket se pregunta a qu? lado de liquidez tiene m?s sentido que se dirija el precio; la proximidad por s? sola no es una orden.
- El sweep y la confirmaci?n estructural en temporalidades inferiores pueden aportar confluencia para continuar o revertir.
- La lecci?n describe liquidez externa diaria como m?ximos/m?nimos relevantes y liquidez interna diaria como FVGs.

**Ejemplo adicional de 4H (27:15?32:22):** el presentador dice que no se debe operar contra la tendencia solo para predecir un giro. En el ejemplo llama al m?nimo relevante de 4H liquidez externa y al movimiento dentro del ?ltimo m?ximo/m?nimo relevante liquidez interna. No buscar?a compras contratendencia sin un quiebre relevante en 1H/4H, o un quiebre en 15m que venga de una zona muy relevante. Prefiere sumarse a la tendencia ya demostrada por el precio. En 32:07?32:22 resume marcar liquidez, estructura, PDCC, PDH y PDL, y despu?s escalar temporalidades.

**Guardia de interpretaci?n:** este ejemplo de 4H est? ligado a ese rango y no debe colapsarse en una definici?n universal. El D?a 32 posterior define expl?citamente sus t?rminos interno/externo en marco diario. Cada etiqueta debe conservar su temporalidad.

**Estado:** VERIFIED como explicaci?n de PDH/PDL y PDCC y como ejemplo verbal de 4H. PENDING para asignar Daily Bias o seleccionar swings exactos de 4H/diarios en cualquiera de los seis eventos; cada fecha requiere adjudicaci?n del gr?fico y contexto.

## 3. Día 26 - SMT y Protected High/Low

**Marcas de tiempo:** 04:06–05:21; 09:00–10:51; 15:31–18:04.

- SMT es una divergencia entre instrumentos correlacionados: uno toma un máximo/mínimo que el otro no alcanza. NQ/ES es el ejemplo principal para futuros.
- Fede trata SMT como confluencia adicional, no como señal de entrada independiente.
- En el ejemplo bajista, la dirección HTF, una SMT en temporalidad baja, un quiebre estructural bajista y la reacción a otro FVG respaldan tratar el máximo relevante como protegido; el stop se coloca más allá de ese máximo.
- La referencia SMT/Protected Swing es válida para el movimiento buscado. Cuando se alcanza el objetivo —en el ejemplo, el low— deja de mantenerse activa.
- Fede recomienda buscar SMT a favor de la dirección de temporalidades superiores y no forzar divergencias contratendencia.
- Se menciona un concepto de failed BOS/protected high de otro mentor, pero Fede aclara que lo estudió y no lo utiliza.

**Estado:** VERIFIED como descripción del ejemplo y de la expiración de la SMT al alcanzar el objetivo. PROVISIONAL como regla universal de selección de Protected High/Low: la fuente ilustra una secuencia, pero no da un algoritmo determinista para seleccionar el swing. No implementar el concepto de failed BOS ajeno a Fede.

## 4. Día 28 - IFVG

**Marcas de tiempo:** 01:40–02:55; 03:53–04:21; 06:38–07:51; 09:36–10:02; 11:13–14:15.

- Un FVG es el desequilibrio de tres velas entre la primera y la tercera.
- Un IFVG se forma cuando el cuerpo de una vela cierra más allá del límite relevante del FVG; una mecha por sí sola no invalida la zona.
- Un FVG puede recibir una mecha y seguir respetado mientras el cuerpo no cierre más allá de su límite.
- El camino hacia la liquidez objetivo debe contener un único FVG claro. Si hay varios, se cambia de temporalidad; si no se obtiene claridad, no se fuerza la operación.
- El IFVG debe ser visualmente claro y estar respaldado por contexto de temporalidades superiores, liquidez y objetivo.

**Estado:** VERIFIED para el cierre corporal y la necesidad de claridad del IFVG. PENDING para adjudicar qué gap es visualmente claro y relevante en cada evento.

## 5. D?a 32 - Estructura interna y externa

**Marcas de tiempo:** 00:30?01:11; 01:43?02:45; 06:40?07:10; 07:44?08:13; 09:36?11:56; 13:15?15:06; 18:55?19:20; 20:02?20:56; 22:06?22:10.

En el marco diario, que el presentador explicita como alcance de estas definiciones:
- Liquidez interna: FVG de tres velas.
- Liquidez externa: swing high o swing low diario relevante.
- Los ejemplos describen desplazamientos de liquidez externa a interna y luego hacia otro nivel externo; es un patr?n ilustrado, no una secuencia garantizada.
- Al escalar desde Daily a 4H/1H aparecen estructuras y ?reas de liquidez adicionales dentro del marco diario; no todo pivote de temporalidad inferior se convierte por ello en liquidez externa diaria.
- En varios ejemplos, un cierre de vela m?s all? de un swing relevante se describe como quiebre de estructura. No se proporciona un ancho de pivote ni un selector determinista de swings.
- La lecci?n tambi?n muestra SMT entre NQ y ES como confluencia alrededor de eventos de liquidez externa.

**Ejemplos adicionales:** 07:44?08:13 describe un barrido de low semanal, cierre sobre un swing high y retorno a liquidez interna. 09:36?11:56 muestra una estructura diaria bajista, toma de un swing high y reacci?n/objetivo condicionado por el desplazamiento observado. 13:15?15:06 describe un cierre diario sobre un swing high como se?al de posible agotamiento de la tendencia bajista, no como regla mec?nica de reversi?n. 18:55?19:20 vuelve a enfatizar swings diarios y SMT en liquidez externa.

**Guardia de interpretaci?n:** el D?a 22 presenta un ejemplo separado donde un low de 4H es llamado externo respecto al rango de 4H. Mantener siempre la temporalidad en la etiqueta; no confundir definiciones diarias con un rango 4H.

**Estado:** VERIFIED como definiciones diarias y como descripci?n de ejemplos multi-temporales. PENDING para seleccionar cu?l swing/rango exacto define la estructura externa de cada evento.

## 6. Día 34 - CISD

**Marcas de tiempo:** 00:30–01:55; 02:37–02:58; 03:43–04:36; 05:06–06:40; 09:37–09:55.

- CISD significa Change in State of Delivery y describe un cambio en el estado de entrega del precio.
- La secuencia explicada incluye toma de liquidez en un nivel relevante y reversión.
- Fede dice que normalmente marca el cierre de la última vela contraria antes de la primera vela que avanza en la nueva dirección.
- También menciona la apertura de la vela relevante o el cierre de la vela anterior como alternativas; no establece una única ancla universal.
- La confirmación requiere que el cuerpo cierre más allá del nivel; una mecha no es suficiente.
- CISD puede aparecer sin un CHOCH/BOS completo, por lo que no equivale automáticamente a ruptura estructural confirmada.

Los subtítulos automáticos reconocen el acrónimo de distintas maneras (SIST/SIB/SIS). Se interpreta como CISD por el título de la lección y la expansión hablada.

**Estado:** VERIFIED para el cierre corporal y la relación con la última vela/serie opuesta. PROVISIONAL para el ancla preferida. PENDING para elegir entre cierre, apertura y serie de velas mediante revisión de gráficos.

## 7. Día 37 - Cuándo no operar

**Marcas de tiempo:** 02:24–04:47; 06:35–09:20; 11:39–14:36; 15:18–20:29; 26:53–28:14.

- Si no aparece una entrada a favor de la dirección de temporalidades superiores, Fede recomienda retirarse de los gráficos en vez de forzar una operación contratendencia por FOMO.
- Si la estructura superior está poco clara o dividida entre 4H/1H/15m, no se debe bajar de temporalidad únicamente para fabricar una entrada.
- Los periodos laterales/de acumulación son descritos como entornos desfavorables; se prefiere claridad direccional, toma de liquidez y reacción a POI.
- La lección diferencia operar el impulso direccional de intentar operar el retroceso hacia el POI.
- No se debe exigir al precio un objetivo o continuación que el contexto HTF no respalda.

**Estado:** VERIFIED como reglas descriptivas de disciplina y no-forzar. PROVISIONAL para traducirlas a filtros numéricos; el video no define umbrales objetivos para lateralidad o sesgo dividido. Las reglas de los modelos definitivos 2026 prevalecen si existe conflicto.

## 8. Día 38 - Estrategia / setup A+

**Marcas de tiempo:** 03:31–05:04; 08:34–09:59; 15:23–16:46.

- Se marcan áreas de liquidez cercanas a la apertura y se espera una toma de liquidez relevante.
- En el camino al objetivo debe existir un único FVG claro. Si aparecen varios, se cambia de temporalidad; no se fuerza un gap.
- La inversión de un FVG exige un cierre corporal más allá del extremo lejano.
- El esquema hablado combina Daily Bias, sweep, reacción a POI (FVG/OB/Breaker), continuación, liquidez contraria, IFVG, CISD, retesteo de FVG y SMT.
- El presentador llama al desglose ocho pasos aunque la secuencia hablada contiene más elementos; no se impone un conteo rígido.
- Breaker se nombra como posible categoría de POI, pero no se explican condiciones completas de formación, invalidación y retesteo.

**Estado:** VERIFIED para la regla descriptiva de un FVG claro y el cierre corporal del IFVG. PENDING para claridad visual, selección del POI y ciclo de vida de Breaker. La estrategia definitiva 2026 tiene prioridad.

## 9. Día 47 - Top-down analysis

**Marcas de tiempo:** 00:34–02:22; 03:08–04:54; 06:21–08:03; 08:19–12:12; 20:19–21:45; 26:12–28:25.

- El análisis top-down recorre semanal, diario, 4H, 1H, 15m, 5m y 1m.
- La idea central es unir contexto HTF, toma de liquidez relevante y reacción a un punto de interés, y después ejecutar en temporalidades inferiores.
- Se consideran objetivos de liquidez externa y se revisan los FVG que actúan como obstáculos entre entrada y objetivo.
- IFVG, CISD, respeto/retest de FVG y SMT se discuten como confirmaciones posibles; la lección dice que ninguna de ellas es obligatoria en cada operación.
- SMT en un swing externo relevante es más significativa que forzar una divergencia en un swing interno arbitrario; la dirección HTF sigue siendo importante.
- Si temporalidades superiores y medias no ofrecen claridad o están acumulando, la ejecución en temporalidades bajas es más riesgosa y no debe forzarse.

**Estado:** VERIFIED como descripción del proceso top-down y de las confluencias opcionales de esa lección. La estrategia definitiva 2026 prevalece para el modelo operativo actual; la selección del swing externo sigue siendo manual.

## 10. Estrategia definitiva 2026

**Marcas de tiempo:** 07:19–08:48; 09:24–12:56; 13:37–15:42; 17:42–20:32.

### Horarios

La fuente define dos ventanas en hora de Nueva York:
- Asia: 08:00–09:30.
- New York AM: 09:30–11:00.

Recomienda conectarse 15 minutos antes para preparar el análisis y cerrar los gráficos al terminar la ventana.

### Núcleo y modelos

La estrategia resume su núcleo en tres elementos:
1. Manipulación/toma de liquidez.
2. IFVG.
3. Objetivo claro.

El video describe tres modelos:
- Modelo 1: manipulación en la apertura y entrada con IFVG.
- Modelo 2: continuación después de una expansión de apertura y un retroceso a POI.
- Modelo 3: escenario de retroceso cuando no aparece una entrada en los escenarios de manipulación de apertura ni de expansión/continuación.

**Nueva precisión de subtítulos (12:54-15:42):** Fede explica que, si no aparece una oportunidad de manipulación ni una entrada de continuación tras la expansión, se busca un retroceso. La justificación verbal es que el mercado no habría equilibrado las posiciones compradoras/vendedoras y podría regresar a un área de equilibrio. En el ejemplo de Modelo 3 se describe un mínimo liquidado, reacción a un POI e IFVG; el objetivo ilustrado son FVG todavía no alcanzados. En ese mismo ejemplo, Fede dice que la dirección global era más bajista que alcista.

**Interpretación prudente:** el ejemplo es compatible con un retroceso potencialmente contrario a la dirección global descrita, pero el subtítulo no establece inequívocamente la dirección del trade, su relación exacta con Daily Bias ni una regla universal de elegibilidad. La condición de fallback está **VERIFIED como descripción verbal de la fuente automática**; la traducción a una condición operativa completa sigue **PROVISIONAL**; la dirección/eligibilidad general, niveles y secuencia de cada gráfico siguen **PENDING**. No se codifica ni se habilita el modelo hasta la adjudicación visual y de audio original.

### Gestión de riesgo descrita

- Riesgo indicado: 0,5%–0,7% por operación.
- Una operación por sesión.
- Después de un TP o un SL, se termina esa sesión.
- Si se operan ambas ventanas, el límite es una operación en cada una.

Estos son parámetros expresados en la fuente, no una autorización para operar dinero real ni una validación de edge. Las afirmaciones de rendimiento del presentador no se usan como evidencia estadística.

**Estado:** VERIFIED para ventanas horarias, núcleo de tres elementos y plan de riesgo expresado. PROVISIONAL para los límites exactos del modelo 3. PENDING para adjudicar los tres modelos sobre eventos históricos y validar su ejecución.

## Síntesis y consecuencias técnicas

| Área | Evidencia actual | Pendiente |
|---|---|---|
| Daily Bias | PDH/PDL, PDCC y lectura de desplazamiento | Daily Bias por evento |
| Estructura externa/interna | Daily FVG interno y swing relevante externo | Selección del swing y rango por evento |
| SMT / Protected Swing | Divergencia correlacionada; ejemplo con SMT, BOS y reacción FVG; expira al alcanzar objetivo | Selección visual y dirección exacta por evento |
| OB | Criterios históricos de calidad y extremo/decisional | Aplicabilidad a la estrategia 2026 y límites de zona |
| Breaker | Solo aparece como categoría de POI en las fuentes recuperadas | Formación, invalidación, retesteo y expiración |
| CISD | Cierre corporal y ancla usual en última vela contraria | Ancla universal |
| IFVG | Cierre corporal más allá del FVG; mecha sola no invalida | Adjudicación de claridad por evento |
| No-trade | No forzar entrada, evitar HTF dividido y lateralidad | Umbrales numéricos y compatibilidad exacta con Modelo 3 |
| Top-down | W/D/4H/1H/15m/5m/1m; contexto + sweep + POI | Selección objetiva de POI y objetivo |
| Modelos 2026 | Manipulación, continuación y retroceso; dos ventanas | Trigger exacto y adjudicación del Modelo 3 |

### Reglas para el desarrollo

1. La estrategia definitiva 2026 manda en horarios, modelos y riesgo; las lecciones Bootcamp sirven como definiciones y ejemplos, no como filtros automáticos si contradicen la fuente actual.
2. No convertir los criterios históricos de OB del Día 18 en filtros obligatorios.
3. Mantener Protected High/Low y rango externo como decisiones manuales hasta revisar los gráficos.
4. Mantener las cuatro alternativas de ancla CISD; no elegir una por conveniencia estadística.
5. No etiquetar las 24 secuencias geométricas de cierre más allá de una zona y reentrada como Breakers.
6. Mantener el filtro de un único FVG claro como requisito de revisión visual, no como simple conteo geométrico.
7. No tratar SMT, CISD ni un retest aislado como señal autónoma; el contexto y el objetivo siguen siendo necesarios.
8. No implementar el Modelo 3 hasta resolver su trigger y dirección mediante evidencia visual.

## Estado final

- 10/10 archivos VTT recuperados, ordenados y con SHA-256 registrado; los 10 archivos del ZIP coinciden con el manifest.
- 16.054 cues indexados.
- 5/5 pruebas focalizadas del parser aprobadas.
- Suite completa: 881/881 pruebas aprobadas (c?digo de salida 0); git diff --check correcto.
- No se rellenó ninguna decisión manual.
- Cero señales, cero operaciones de backtest y cero órdenes reales.

VERIFIED: disponibilidad/procedencia local, timestamps y descripciones expresadas en los subtítulos.

PROVISIONAL: interpretación de siglas mal reconocidas, límites del modelo 3 y algunos ejemplos de estructura/protección.

PENDING: gráficos originales, selección por evento, reglas de Breaker y cualquier decisión visual no expresada inequívocamente en las fuentes.
