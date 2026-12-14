# Control de selectividad y ausencia de operaciones
2026-11-28 — Criterio de investigación para A (Fabio), B (Fede) y C (híbrido).

Problema planteado por el usuario: evitar un sistema que permanece activo durante varios días sin operar por acumulación de filtros, sin saber si es falta de oportunidades, exceso de restricciones o un fallo técnico.

- Medir por sesión los datos recibidos, minutos elegibles, oportunidades brutas, candidatos tras cada filtro, descartes por motivo, señales finales y operaciones simuladas. Separar ausencia de señales, bloqueo de riesgo, sesión cerrada y fallo o atraso de datos.
- Comparar cada filtro con su variante sin filtro sobre las mismas sesiones, con reglas congeladas y costes equivalentes. Registrar también señales descartadas y su resultado hipotético, separado del libro virtual; no usar información futura en decisiones. Medir frecuencia, expectativa neta, drawdown y duración de posiciones.
- No asumir que todos los filtros deben coincidir. Evaluar si cada condición aporta valor marginal y si hay redundancia. Mantener integridad de datos y límites de riesgo como condiciones obligatorias; no relajarlos para aumentar frecuencia.
- Durante forward testing, mantener un registro de actividad aun cuando no existan operaciones. Como umbral diagnóstico provisional, revisar tras dos sesiones elegibles consecutivas sin señales si el feed está sano; no forzar entradas ni modificar el modelo automáticamente. Revisar la frecuencia frente a su distribución histórica una vez exista una muestra suficiente.
- Evidencia inicial: el híbrido estricto y el filtro de cinco minutos de Fede eliminaron todas las entradas en las pruebas referidas; el Fede base con SMT pasó de 44 a 7 operaciones en cinco sesiones MNQ con beneficio similar, pero muestra insuficiente. No concluir frecuencia óptima de estos resultados.
- Aplicar a los tres modelos independientemente, con dinero virtual, sin obligación de operar a diario. Registrar propuestas de ajuste como experimentos separados, no como cambios de la estrategia vigente. Esta política no implementa funcionalidades ni demuestra funcionamiento en tiempo real.
