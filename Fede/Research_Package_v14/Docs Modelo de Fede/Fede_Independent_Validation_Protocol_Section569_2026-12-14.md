# Fede — protocolo de validación independiente, Section 569
Fecha: 2026-12-14. Estado: PROTOCOL_DRAFT_PRE_DATA; no congelación efectiva, holdout admitido ni autorización de backtest. B-2026, exclusivamente Fede.

## Separación obligatoria de objetivos
1. Reproducción de fuente: NQU6 (candidato no autenticado), 20-ago-2026 12:00–15:00 UTC, granularidad nativa o trades/1s observados; reconciliar 30s/1m y zona original. Este caso pertenece a desarrollo aunque se adquiera ahora una fuente distinta.
2. Fidelidad metodológica: decidir selección, disponibilidad temporal y condiciones de abstención con evidencia primaria y adjudicación independiente. No usar el resultado de una operación para seleccionar reglas.
3. Rendimiento: evaluar únicamente una cohorte independiente después de congelar los contratos de reglas y costes. No confundir pruebas de código con validación económica.

## Exclusión por exposición conocida
El informe reports/fede_2026_subminute_coverage_2026-12-08.json tiene 132 research_date distintos entre 2026-05-26 y 2026-11-25; son fechas ya analizadas con geometría de un minuto, aunque no todas disponen de 30s. Los nueve archivos del informe de intake M3 no cubren el ejemplo de agosto; los archivos subminuto de desarrollo llegan hasta 2026-11-27 UTC. El informe coverage Section 212 documenta 86 ventanas completas exactas post-roll (45 Asia PM, 41 NY AM), 0 holdout intocado. También hay otros ejemplos, fechas de fuentes y archivos previos: el inventario citado no es exhaustivo. Excluir todas las fechas expuestas, incluso si se adquiere otro proveedor, contrato relacionado, resolución, archivo o transformación. No certificar diciembre como intocado solo por no estar en estos informes. Las muestras continuas ajustadas no sirven para certificar fills ni identidad del contrato fechado.

## Pre-registro antes de abrir precios de evaluación
| Elemento | Requisito mínimo | Estado inicial |
|---|---|---|
| Fuente/reglas | versión, referencias de cada decisión, excepciones, criterios de abstención, selección IFVG, POI, objetivo, M1/M2/M3, precedencia y gestión | PENDIENTE |
| Código | commit exacto, dependencias y configuración, hash de especificación; sin flags de override que salten gates | PENDIENTE |
| Economía | tick, valor, riesgo, comisión realista por lado, slippage, spread/fills, BE/parciales, política de colisiones e intrabar, saldo inicial, presupuesto diario, márgenes si aplican | PENDIENTE |
| Independencia | registro de exposición completo, custodio o revisión separada, fecha de congelación anterior a acceso a resultados, hashes de archivos y permisos | PENDIENTE |
| Cohorte | periodos consecutivos elegidos sin resultados; preferir prospectivo posterior a congelación; calendario oficial, contrato MNQ fechado por sesión, roll no ajustado, ambos horarios, cantidad objetivo, criterio de parada y exclusiones fijados | PENDIENTE |
| Contexto | warmup suficiente para las reglas ya congeladas (no asumir 120 min bastan para HTF/PDH/PWH), datos de 30s reales para M3 y 1m reconciliado; trazabilidad de cobertura y huecos | PENDIENTE |
| Adjudicación | etiquetar con prefijo y contexto disponibles, sin ver futuro; separar selección de caso, replay y revisión final; registrar desacuerdos y no-resueltos | PENDIENTE |

Ninguna de estas casillas se satisface con una declaración booleana inventada o un hash sin evidencia. La ausencia de fecha en informes no prueba independencia. No se ha seleccionado periodo concreto ni tamaño definitivo. Propuesta de diseño, no regla de Fede: primera cohorte piloto de 60 fechas operativas consecutivas posteriores a congelación, incluyendo fechas sin trade, ambas sesiones cuando calendario lo permita; fijar calendario y criterio de parada antes de abrir resultados, documentar pérdidas de cobertura sin sustituir fechas por conveniencia. No constituye tamaño suficiente garantizado; fijar tamaño final/precisión y método estadístico antes de evaluación confirmatoria.

## Ejecución de evaluación (cuando pasen los requisitos)
- Separar denominadores: sesiones previstas, cubiertas, excluidas por causa técnica, evaluables, abstenciones, casos no resueltos, oportunidades elegibles y operaciones. Una falta de datos no es abstención del modelo.
- Conservar orden cronológico y presupuesto compartido por día. Registrar entradas y salidas con disponibilidad, comisiones, deslizamiento, ambigüedad y cancelaciones. Sin suponer resolución favorable de SL/TP en una misma vela; usar datos observados más finos o reportar indeterminación y límites predefinidos.
- Medir por modelo/sesión y total: frecuencia de abstención, número de operaciones, P&L bruto/neto, R neto sobre riesgo inicial, media/mediana R, tasa de aciertos con denominador, profit factor (indefinido si no hay pérdidas), drawdown temporal y costes. Reportar incertidumbre por bloques de fechas/sesiones, no contar señales correlacionadas como independientes; especificar procedimiento y longitud de bloque antes de ver resultados. No fijar umbrales de éxito retrospectivamente ni tratar resultados de una cohorte corta como prueba de rentabilidad.
- Si cambia cualquier regla, configuración, coste o criterio de exclusión tras mirar resultados, la cohorte pasa a desarrollo; nueva versión y nueva muestra independiente. Publicar también resultados negativos, indefinidos y abstenciones.
- Mantener precios privados fuera de Git; publicar únicamente manifiestos permitidos, hashes y agregados autorizados. Ninguna orden real o simulación broker autorizada por este protocolo.

## Criterio de cierre
El diseño preliminar del protocolo queda documentado. La categoría 24 sigue BLOCKED_INTEGRATION hasta congelación efectiva de todos los elementos, admisión de una cohorte independiente y evaluación reproducible. No se modificaron reglas, módulos de ejecución, datos ni métricas; no se abrió muestra nueva. Categorías 10 y 23 permanecen bloqueadas. No añadir check técnico por documentación. Fuente histórica y adquisición autorizada continúan siendo las dependencias críticas. Fabio/Hybrid pausados.
