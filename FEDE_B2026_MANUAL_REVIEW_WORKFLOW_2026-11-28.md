# Fede B-2026 ? adjudicaci?n manual de siete casos prioritarios
Fecha: 2026-11-28

Se gener? `reports/fede_b2026_manual_adjudication_template_7.csv` con los siete SVG prioritarios y 24 campos de adjudicaci?n manual, adem?s de referencias de evidencia y versi?n del rulebook. Los campos de decisi?n se dejan intencionalmente vac?os. No se rellenan autom?ticamente Daily Bias, calidad del d?a, claridad HTF, POI, tipo de oportunidad, validez del IFVG, objetivo, entrada, stop, break-even ni TP.

La plantilla permite revisar cada caso contra la jerarqu?a de fuentes: estrategia definitiva del 27-08-2026 primero; lecciones 2025 como explicaci?n secundaria cuando no contradicen la versi?n 2026. Las transcripciones autom?ticas no son evidencia visual suficiente para fijar etiquetas. Cada etiqueta deber? guardar el timestamp del video/ejemplo y una nota de incertidumbre.

Validaciones: 7 eventos ?nicos, referencias de gr?fico preservadas, 31 columnas y todos los campos manuales en blanco. Tres pruebas verifican IDs duplicados, referencias faltantes y que no se simulen anotaciones.

El CSV es una hoja de trabajo para revisi?n, no una se?al ni un backtest. Los siete gr?ficos siguen pendientes de adjudicaci?n visual.


## Revisi?n visual v2 - escala legible

Se gener? `reports/fede_b2026_chart_review_v2/index.html` con los mismos siete eventos prioritarios y un SVG por caso. La escala del precio se limita a la estructura local, el sweep y la zona FVG; los objetivos lejanos se conservan como anotaciones fuera de escala con distancia al cierre de inversi?n. Las etiquetas de niveles pr?ximos se separan para evitar colisiones. La versi?n v2 mejora la lectura del gr?fico, pero no rellena Daily Bias, POI, claridad visual, objetivo oficial, entrada ni gesti?n. Los siete casos contin?an pendientes de adjudicaci?n humana.

La plantilla manual actualizada con rutas a los SVG v2 se genera como `reports/fede_b2026_manual_adjudication_template_7_v2.csv`; conserva los 24 campos de adjudicacion en blanco y las mismas siete identidades de evento.

## Consola offline y puerta de validacion ? 2026-11-29

Se construyo fede_b2026_review_console.py, que genera reports/fede_b2026_review_console/index.html. La consola muestra los siete SVG v2, agrupa los 24 campos manuales y permite guardar borrador local, importar/exportar JSON y exportar CSV. No incorpora etiquetas automaticas ni cambia el estado de ningun evento.

Uso:
- py -3 fede_b2026_review_console.py
- Abrir reports/fede_b2026_review_console/index.html
- Exportar a reports/fede_b2026_manual_adjudication_completed.csv
- Validar con py -3 fede_b2026_review_validation.py reports/fede_b2026_manual_adjudication_completed.csv

La validacion bloquea IDs faltantes/duplicados, valores categoricos invalidos, referencias de grafico alteradas, adjudicaciones finales sin timestamp de fuente/confianza/notas y setups aceptados sin entrada/stop/TP. Los estados pending, needs_source e inconclusive no pasan. La consola no reemplaza el juicio humano ni valida rentabilidad.


## Revision de schema v3 / consola v2 - 2026-11-29

La plantilla activa es reports/fede_b2026_manual_adjudication_template_7_v3.csv. Mantiene los siete eventos y las referencias SVG v2, agrega el timestamp exacto ifvg_available_at desde el manifiesto de eventos y ampl?a la adjudicacion a 35 campos manuales. La plantilla anterior v2 se conserva sin sobrescribir.

La diferencia principal es que ahora el formulario cubre todas las 17 dimensiones de evidencia que consume B2026Evidence: direccion, contexto comun, IFVG, y secuencia de manipulacion/continuacion/retroceso. El esquema compartido vive en fede_b2026_review_schema.py; los campos siguen vacios y no se autogeneran etiquetas.

El validador comprueba que el timestamp sea timezone-aware y coincida con el manifiesto y la ventana del evento; exige evidencia comun y secuencia completa para un setup valido; ejecuta el motor fail-closed para manipulacion/continuacion; verifica que el riesgo este entre 0,5%-0,7%; y bloquea mas de una oportunidad valida por fecha/ventana. El tercer modelo puede documentarse, pero mantiene backtest_gate=blocked_underdefined_pullback_model hasta que su definicion quede confirmada en la fuente primaria.

Abrir con ABRIR_REVISION_FEDE_B2026.cmd; exportar el CSV completado y validar con VALIDAR_REVISION_FEDE_B2026.cmd. Las 35 etiquetas de los siete casos permanecen pendientes de revision humana. Ningun resultado de esta mejora se interpreta como senal o rentabilidad.


## Consola v3: contexto top-down causal - 2026-11-29

La consola offline integra ahora el grafico top-down exacto de cada uno de los siete casos, con paneles semanal, diario, 4H, 1H y 15m. Tambien presenta un resumen de OHLC del dia/semana previos y de la ultima vela completa de 4H/1H/15m.

El constructor exige que el snapshot coincida exactamente con el timestamp de disponibilidad del IFVG y comprueba que el cierre de cada vela HTF sea <= al timestamp del evento. En los siete casos, los contextos de dia/semana anteriores estan completos y se verificaron 63 cierres HTF (21 por temporalidad) sin datos futuros. Si falta el grafico o el contexto, la generacion falla.

La direccion OHLC se muestra solo como descripcion; no se convierte en Daily Bias. El conteo de coincidencias IFVG entre temporalidades solo explica la prioridad de revision, no es una regla de Fede. Las velas posteriores del panel de ejecucion son retrospectivas y no deben usarse como evidencia preentrada. Los 35 campos siguen en blanco y requieren adjudicacion humana.


## Puerta de backtest: cero candidatos válidos (2026-12-01)

Se endureció `fede_b2026_review_validation.py`: una revisión puede estar completa y concluir correctamente que todos los eventos son `adjudicated_invalid`, pero eso ya no abre la puerta de backtest. En ese escenario el resultado conserva `status=complete` y expone `backtest_gate=blocked_no_valid_candidates`. La puerta solo puede pasar si existe al menos un candidato adjudicado válido; los modelos pullback siguen bloqueados por definición insuficiente.

Prueba de regresión: dos adjudicaciones finales no-trade completas producen cero candidatos válidos y mantienen bloqueado el backtest. Pruebas del validador: 19/19 aprobadas. Esta comprobación no añade etiquetas a los casos reales ni implica rentabilidad.


## Comprobaci?n adicional de cobertura semanal (2026-12-03)

Antes de registrar Daily Bias, consultar reports/fede_b2026_htf_context_coverage_2026-12-03.csv. Para 2026-06-03 solo existe una semana previa completa de cuatro sesiones: no adjudicar secuencia de swings semanales a partir de una vela. Mantener esa dimensi?n como no disponible/pendiente y solicitar historia continua anterior al 26-05-2026 si es necesaria. El archivo aislado del 06-10 de abril no se mezcla con la muestra continua. Los otros cinco eventos muestran seis semanas previas, pero esto no produce Daily Bias autom?tico ni establece un m?nimo de barras; la lectura estructural sigue siendo manual.
