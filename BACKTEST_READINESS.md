# Backtest readiness — 2026-11-28

Progreso de ingeniería: **6/10 hitos completos a nivel de prototipo (60 % por conteo)**. Este porcentaje no representa rentabilidad, precisión de señales ni probabilidad de éxito.

| Hito | Estado | Evidencia / puerta pendiente |
|---|---|---|
| Ingesta histórica e integridad básica | Completo en muestra | MNQ 10s y ES/NQ/MNQ 1m; auditoría de 132 sesiones con timestamps, OHLCV y tick grid. |
| Prototipo independiente A (Fabio) | Completo, experimental | Migración/rechazo/absorción proxy; solo una sesión NQ con datos de flujo. |
| Prototipo independiente B (Fede) | Completo, experimental | IFVG/invalidation y SMT; cuatro variantes probadas en 132 sesiones, todas deficitarias. Dos interpretaciones SMT candidatas muestran sensibilidad a la dirección; reglas originales sin verificar. |
| Prototipo independiente C (híbrido) | Completo, experimental | Híbrido de perfil + IFVG; solo una sesión NQ conocida. |
| Replay cronológico y costes estimados | Completo en muestra | Replay OHLCV 132 sesiones y replay de ticks de una sesión; falta ejecución quote-aware. |
| Riesgo y estrés virtual | Completo como prototipo | Límites, persistencia y stress de operaciones cerradas; falta stress intradía multisesión con feed real. |
| Cobertura histórica sincronizada | Parcial | 132 sesiones completas ES/NQ/MNQ, 15.840 barras RTH alineadas por símbolo; el proveedor no documenta contratos fechados ni rollover. No hay datos de profundidad/agresor para A. |
| Holdout cronológico intacto | Abierto | Muestra actual no es forward test ni holdout limpio; congelar reglas y conseguir un tramo futuro no usado. |
| Sensibilidad de ejecución basada en cotizaciones | Abierto | OHLCV de 1m; falta BBO/TBBO, latencia, fills y cola. |
| Continuidad de riesgo en múltiples sesiones | Parcial | Persistencia implementada; falta validar huecos, reconexiones, reinicios, sesión y rollover en un feed prospectivo. |

## Evidencia de B — 132 sesiones
1 MNQ, $2/punto, comisión $1,50 round-trip, deslizamiento 0,25 puntos por lado, stop 20 puntos y objetivo 30 puntos. Filtro SMT: lookback 10, ventana de confirmación 5. Reglas congeladas; no se optimizaron.

| Variante | Operaciones | Win rate | PF | Neto simulado |
|---|---:|---:|---:|---:|
| Base B | 1.383 | 38,03 % | 0,833 | -$5.905,50 |
| Base B + SMT original | 349 | 36,96 % | 0,792 | -$1.872,50 |
| Barrido + inversión + retesteo | 518 | 32,82 % | 0,639 | -$5.145,50 |
| Refinada + SMT original | 92 | 31,52 % | 0,603 | -$1.003,50 |

El filtro SMT original reduce frecuencia y pérdida agregada, pero el PF de base baja de 0,833 a 0,792. En el diagnóstico evento por evento, las señales aceptadas tampoco mostraron mejor expectativa que las rechazadas; los intervalos de incertidumbre incluyen cero.

Una convención SMT alternativa extraída de un resumen no oficial (long: ES hace nuevo low/NQ no confirma; short: NQ hace nuevo high/ES no confirma) mejora la selectividad en la variante refinada, pero no en B base. No se considera regla de Fede hasta verificarla en material primario. Ver `RESEARCH_SMT_DIRECTION_CANDIDATE_2026-11-28.md`.

## Fuentes y reglas de Fede
El canal oficial identifica IFVG como el descubrimiento central, pero las reglas completas de DOL, CISD, sesgo superior y gestión no se han extraído de los videos originales. Hay resúmenes de terceros en Scribd/Studocu con detalles operativos, pero su autenticidad no está confirmada. No tratarlos como reglas oficiales. Ver `FEDE_RULES_SOURCE_AUDIT_2026-11-28.md`.

## Datos y limitaciones
- MultiAlphas sample 1m: ES 181.433 filas; NQ 181.439; MNQ 181.440. 132 sesiones completas (2026-05-26 a 2026-11-25), 120 barras RTH por sesión y timestamps alineados.
- Cero duplicados, celdas nulas, OHLCV inválidas o precios fuera de tick.
- La página pública declara UTC/bar-start y especificaciones de contrato, pero no identifica los contratos fechados ni documenta el método de rollover/ajuste.
- OHLCV no proporciona lado agresor, BBO ni profundidad; no valida absorción pasiva.
- Las operaciones simuladas se infieren de barras de 1 minuto; stop-first si stop y objetivo aparecen en la misma barra.
- El tramo septiembre-noviembre se había examinado antes con un proxy MNQ sin SMT; no llamarlo holdout independiente. El tramo mayo-agosto tampoco es forward testing.

## Siguiente trabajo
1. Obtener/revisar material primario del Bootcamp de Fede para verificar DOL, SMT, IFVG, CISD, sesgo HTF, horarios y gestión. No comprar cursos ni servicios.
2. Contrastar la dirección y temporalidad del SMT con las lecciones originales antes de modificar el modelo.
3. Resolver rollover/procedencia y buscar datos de flujo autorizados para Fabio.
4. Congelar una especificación fiel y obtener un tramo cronológico futuro no usado; luego iniciar paper trading prospectivo solo con fuente autorizada.

## Estado operativo
- Pruebas técnicas anteriores: 73/73.
- Auditoría de datos: 12 pruebas; diagnóstico marginal SMT: 6; interpretación alternativa: 4. Total esperado: 95.
- Sin feed en vivo, sin broker, sin órdenes y sin dinero real.
- No contratar datos ni servicios sin autorización expresa.
