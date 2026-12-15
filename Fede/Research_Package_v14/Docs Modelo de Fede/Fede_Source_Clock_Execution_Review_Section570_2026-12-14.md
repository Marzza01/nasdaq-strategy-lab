# Section 570 — compatibilidad del horario fuente con especificaciones económicas
Fecha: 2026-12-14. Alcance: Fede, exclusivamente revisión local y replay de control.

## Inconsistencia corregida
El reloj fuente confirmado de Asia PM (20:00–21:30 NY) y NY AM (09:30–11:00 NY) ya existía en `fede_2026_source_schedule.py` y el replay de brackets tenía política explícita de investigación. El validador económico antiguo solo admitía la etiqueta histórica Asia AM y NY AM; además comparaba fechas del offset suministrado en vez de fecha civil NY. El nuevo modo opt-in `validate_execution_row(row, clock_policy="source_2026_research")` comparte el reloj confirmado, exige identidad explícita de fecha civil NY, ventana y disponibilidad IFVG, no admite `trading_date` heredado ni convierte etiquetas antiguas. La preparación y el extremo final exclusivo no son entrada. El break-even declarado se revisa dentro de la misma ventana y después de entrada.

Este modo es revisión numérica, no autorización. Con la constante real de IFVG aún sin resolver devuelve bloqueo. Solo en controles sintéticos que sustituyen temporalmente esa constante se obtiene `source_clock_numeric_review_only`, distinto del estado admitido por el runner antiguo. `validate_rows` y el runner por defecto rechazan registros con `ny_civil_date`. No se añade modo de ejecución al runner antiguo. La comparación de fecha de las filas legacy se normaliza a NY en el validador y replay; no se cambian sus etiquetas, tablas o resultados anteriores. Se conserva el bloqueo de Asia AM y se aclara su mensaje. No se adjudica fecha comercial CME por equivalencia con fecha civil.

## Aceptación
Código exacto comprobado: 2f9c7a87023af11158eb364defdf6bab75efffc2. Checkout temporal Windows, ejecución focalizada:
```
python -m unittest test_fede_source_clock_execution_review.SourceClockExecutionTests test_fede_b2026_execution_spec test_fede_b2026_scenario_replay -v
```
39/39, 0 fallos/errores/omisiones, 0.197s de pruebas, exit 0. Siete métodos nuevos y 32 existentes. Los controles de sizing y replay que usan patch IFVG son sintéticos, no evidencia de confirmación de fuente. Prueba real sin patch conserva el bloqueo. Se verificaron invierno/verano NY con fecha UTC distinta, límites, identidad/ disponibilidad, BE, segregación de filas y representación del mismo instante en otro offset en el replay legacy. No se ejecutó la regresión completa del repositorio ni se reabrieron datos reales.

## Efecto sobre bloqueos
Elimina una incompatibilidad interna de revisión horaria. No cierra la categoría B-2026: quedan adjudicación IFVG, otras reglas y precedencia, presupuesto e identidad completa, datos nativos M3, acceso autorizado y validación. La adaptación de una fila no reemplaza el contrato de evidencia causal moderno. Sin cambio en las constantes de confirmación, código de fuente, archivos históricos ni permisos. No nuevo check general por esta corrección; 25 checks técnicos previamente cerrados, tres bloqueos formales abiertos. Main/project-main y Fabio/Hybrid fuera de alcance.
