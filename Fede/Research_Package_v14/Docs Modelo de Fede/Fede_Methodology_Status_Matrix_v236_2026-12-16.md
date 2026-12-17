# Fede — matriz maestra de estado v236

16 de diciembre de 2026 · [Código probado 8e6b710](https://github.com/Marzza01/nasdaq-strategy-lab/commit/8e6b710277838a640ceb0e810750f2abcca2de95) · [Matriz v235 y referencias anteriores](Fede_Methodology_Status_Matrix_v235_2026-12-16.md)

## Aceptación técnica de las cinco herramientas

Los cinco grupos pasaron en una sola ejecución de la prueba nativa v3 en Windows con Python 3.14.10. El ejecutor comprobó el commit y el estado limpio de Git antes y después de cada módulo. Se conservaron los casos sintéticos, las simulaciones de algunos componentes y las muestras históricas de cada prueba original. La validación cubre los escenarios programados. No acredita la metodología de Fede, una cuenta real ni resultados de mercado.

| Grupo | Módulos aprobados | Métodos propios | Métodos importados | Total aprobado |
|---|---:|---:|---:|---:|
| Cronología de bloques | 7/7 | 25 | 5 | 30 |
| Take profit | 14/14 | 44 | 0 | 44 |
| Stop loss | 12/12 | 43 | 0 | 43 |
| Break-even FIFO | 8/8 | 36 | 0 | 36 |
| Riesgo multiorden | 6/6 | 47 | 0 | 47 |
| **Total** | **47/47** | **195** | **5** | **200** |

[Informe original](../../../reports/fede_native_acceptance_8e6b710_2026-12-16.json) · SHA-256 `ac50d6f5332c7ad358ba7da125110601c146d977dbed617aa26123b88d66236b`. Los 200 identificadores son distintos. Hubo cero fallos, errores y omisiones. No se suman los resultados parciales anteriores.

## Cobertura subminuto

En una comprobación separada pasaron [los cinco métodos de cobertura](../../../reports/fede_subminute_tests_8e6b710_2026-12-16.json). Se contrastaron los SHA-256 de ocho entradas con el [informe de referencia](../../../reports/fede_2026_subminute_coverage_2026-12-08.json). La reconstrucción a partir de 519.825 filas de 10 segundos coincidió con las 173.207 barras guardadas, incluidos índice, valores, tipos y momento de disponibilidad. El informe completo se reprodujo sin diferencias. Los datos de 10 segundos comienzan en septiembre. La muestra de ticks del 9 de noviembre tampoco cubre el ejemplo de agosto.

## Estado de las 28 categorías

Se mantienen los estados generales de v235. Hay una categoría verificada por fuente, seis con revisión manual implementada, 17 parciales, tres bloqueadas y una solo documentada. Las filas 10, 23 y 24 siguen abiertas. Para las filas sin evidencia nueva se conservan los criterios anteriores.

| # | Componente | Estado general | Evidencia y alcance | Evidencia pendiente |
|---|---|---|---|---|
| 01 | Horario NY AM y Asia PM | SOURCE_CLOCK_VERIFIED | Sin cambio de regla horaria; corrección de zona horaria POI no certifica calendario de mercado. | Registro independiente con fecha civil NY, sesión, contrato, cobertura y cuenta; conservar DST y límites documentados. |
| 02 | Geometría FVG / IFVG | PARTIAL | Guardas de integridad de prefijo; no adjudicación IFVG nueva. | Caso primario discriminante cierre/mecha, umbral 50%, anticipación y excepciones por versión. No repetir barridos de casos expuestos. |
| 03 | Liquidez externa/interna y sweeps | PARTIAL | Revisiones de geometría y continuidad del prefijo; no selección automática. | Fuente primaria que discrimine liquidez externa/interna, nivel elegido y razón; reproducir selección al corte. |
| 04 | Swings, BOS/MSS/CHoCH | PARTIAL | Auditoría causal de swings; rechazo de solapamientos y conservación de geometría. | Fuente que identifique swing/ancla, cierre o mecha, etiqueta e invalidación; prueba de paridad causal. |
| 05 | HTF y Daily Bias | PARTIAL | Guardas de contexto y ventanas faltantes; no fórmula nueva. | Definición primaria de Daily Bias y prioridad temporal en conflicto, separada de PDCC histórico. |
| 06 | SMT NQ/ES | PARTIAL | Controles de finitud de SMT y prefijos; sin regla direccional nueva. | Par de mercados, swing, TF y caducidad adjudicados; datos NQ/ES sincronizados y no expuestos. |
| 07 | CISD | PARTIAL | Sin avance de fuente discriminante. | Referencia CISD y relación temporal con disparador en Oct28; adjudicación visual, sin universalizar. |
| 08 | POI FVG, ciclo de vida y reacción | PARTIAL | Integridad de pertenencia FVG de TP y evidencia nativa; geometría no equivale a reacción. | Ejemplos primarios con selección/reacción/mitigación y casos descartados; paridad visual. |
| 09 | OB, Breaker, Reject Block | PARTIAL | Bloques M1. Se verificaron la selección al corte, la cronología de revisiones y el almacenamiento en SQLite. | Adjudicar el selector decisional o extremo, el refinamiento y las etiquetas OB, Breaker y Reject. |
| 10 | VPR/BPR | BLOCKED_SOURCE | Sin audio/gráfico original discriminante adicional; comparador sigue opcional. | Recuperar fuente 8S2r0eqPt4g 10:26–11:45 con audio y gráfico; definir pareja FVG, ciclo y aplicabilidad. |
| 11 | Recorrido y FVG único | PARTIAL | Se probaron los recorridos de TP de M1, M2 y M3 y las referencias a los bordes de cada tramo. | Confirmar con fuente primaria el tramo, el criterio de FVG único, los obstáculos y las excepciones. |
| 12 | Objetivo final/intermedio | PARTIAL | Se verificó la comparación de objetivos declarados con la referencia y con los bordes cercano y lejano. | Confirmar el desplazamiento del objetivo, la selección del nivel intermedio y el tratamiento de obstáculos. |
| 13 | M1 manipulación | PARTIAL | Pasaron las pruebas de vínculos entre bloques, TP, SL y expediente M1, incluidas las de restauración. | Adjudicar el primer disparador del 17 de agosto y las anclas del ejemplo de manipulación con evidencia al corte. |
| 14 | M2 continuación | PARTIAL | Pasaron las pruebas de persistencia de M2 y de vinculación de objetivos y stops. | Identificar el ancla de expansión y retroceso y el estado de M1 antes del ejemplo del 19 de agosto. |
| 15 | M3 retroceso | PARTIAL | La ruta de 30 segundos se probó con la muestra MNQ del 9 de noviembre. El ejemplo original usa otra fecha y otro contrato. | Verificar la cinta NQU26 del 20 de agosto, reconciliar los minutos y adjudicar la secuencia. |
| 16 | Precedencia y abstención | MANUAL_REVIEW_IMPLEMENTED | Riesgo multiorden no libera slot ni deduce simultaneidad; sin regla nueva de precedencia. | Fuente sobre oportunidades perdidas, no-entry y simultaneidad; probar conflicto M1→M2→M3 con evidencias causales. |
| 17 | SL y TP | MANUAL_REVIEW_IMPLEMENTED | Se comprobaron las referencias de SL y TP de los tres modelos y su persistencia. | Confirmar referencias, margen en ticks y criterios de selección según el contexto. |
| 18 | Sizing y costes MNQ | MANUAL_REVIEW_IMPLEMENTED | Pasaron los cálculos de equilibrio residual y global y de riesgo bruto con costes declarados. | Verificar costes, margen y base de cuenta con evidencia independiente. |
| 19 | Market/limit y parciales | MANUAL_REVIEW_IMPLEMENTED | Se probaron FIFO, las ejecuciones parciales y el tratamiento de operaciones independientes. | Confirmar las órdenes a mercado y limitadas, las adiciones y los parciales por versión. |
| 20 | BE y modificación de stop | MANUAL_REVIEW_IMPLEMENTED | Se comprobaron el cálculo de break-even FIFO, las revisiones guardadas, la exportación y el panel Tk. | Confirmar destino, frecuencia y contexto de modificación del stop y acreditar el stop vigente. |
| 21 | Datos subminuto | PARTIAL | Se reconstruyeron las 173.207 barras locales de 30 segundos y se reprodujo íntegramente el informe de cobertura. | Obtener la ventana original de agosto con proveedor, contrato, cobertura y volumen acreditados. |
| 22 | Riesgo de sesión y guardrails | MANUAL_REVIEW_IMPLEMENTED | Se probaron el riesgo bruto de varias órdenes, los límites en eventos simultáneos y el consumo del cupo de sesión. | Acreditar la cobertura de la cuenta, las órdenes pendientes y la captura independiente. |
| 23 | Motor B-2026 | BLOCKED_INTEGRATION | Los cinco grupos de la prueba técnica v3 pasaron en Windows. Siguen abiertas las reglas y los datos del caso original. | Resolver M1 del 17 de agosto, M2 del 19 y M3 del 20, incluida la precedencia y el criterio IFVG. |
| 24 | Validación de rendimiento | BLOCKED_INTEGRATION | Se evaluó el software sin medir rendimiento ni incorporar fechas de evaluación. | Congelar reglas, costes, código y protocolo antes de admitir una muestra independiente. |
| 25 | Variantes históricas 2024/2025 | PARTIAL | Sin nueva equivalencia histórica certificada. | Corroborar excepciones y equivalencias en cada versión; mantener 2024/25 separado de 2026. |
| 26 | Equilibrium, quarter theory, Midnight Open | PARTIAL | Sin nueva regla de confluencia. | Fuente/visual de rango, fase, ancla, presets y proveedor; no convertir Q2/00:00 en filtro obligatorio. |
| 27 | Noticias, disciplina, journal y plan | PARTIAL | Diarios parciales con informes exclusivos y controles de revisión; sin criterio nuevo de noticias o rutina. | Fuente primaria de RRR, reloj, rutina, excepciones y trigger; probar workflow completo sin inferir veto fijo. |
| 28 | Software histórico y copia de cuentas | DOCUMENTED_ONLY | Sin contratación ni verificación nueva de uso de software. | Corroborar nombre, configuración, permisos y vigencia de replicador/tracker/bloqueador; no contratar. |
