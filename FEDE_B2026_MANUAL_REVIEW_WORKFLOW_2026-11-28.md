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
