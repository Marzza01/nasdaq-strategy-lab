# Backtest readiness — 2026-11-28

Progreso de ingeniería: **6/10 hitos completos a nivel de prototipo (60 % por conteo)**. Este porcentaje no representa rentabilidad, precisión de señales ni probabilidad de éxito.

## Cobertura exploratoria de los modelos
**3/3 modelos (100 %) ya tienen una primera evaluación sobre la muestra común de 132 sesiones.** Esto solo mide cobertura del primer pase OHLCV; no significa que las reglas auténticas de Fabio/Fede estén reconstruidas ni que las estrategias estén validadas.

| Hito | Estado | Evidencia / puerta pendiente |
|---|---|---|
| Ingesta histórica e integridad básica | Completo en muestra | MNQ 10s y ES/NQ/MNQ 1m; auditoría de 132 sesiones con timestamps, OHLCV y tick grid. |
| Prototipo independiente A (Fabio/AMT) | Completo, experimental | Primera evaluación 132 sesiones con perfil OHLCV aproximado. Migración: 827 trades, PF 0,788, -$4.526. Rechazo: 699 trades, PF 0,834, -$2.929. No contiene delta real, footprint ni profundidad; no es una reproducción de Fabio. |
| Prototipo independiente B (Fede) | Completo, experimental | IFVG/invalidation y SMT; cuatro variantes probadas en 132 sesiones, todas deficitarias. Dos interpretaciones SMT candidatas muestran sensibilidad a la direcci?n. D?a 28 transcrito: el motor pasa 7 pruebas del criterio de cuerpo-cierre; faltan FVG ?nico, sweep/HTF, CISD y estrategia completa. |
| Prototipo independiente C (híbrido) | Completo, experimental | 132 sesiones: migración+B 61 trades, PF 0,704, -$485,50; rechazo+B en misma barra 21 trades, PF 1,036, +$18. Este último resultado es muy pequeño y se vuelve negativo con $1 adicional por trade; no demuestra ventaja. |
| Replay cronológico y costes estimados | Completo en muestra | Replay OHLCV 132 sesiones y replay de ticks de una sesión; falta ejecución quote-aware. |
| Riesgo y estrés virtual | Completo como prototipo | Límites, persistencia y stress de operaciones cerradas; falta stress intradía multisesión con feed real. |
| Cobertura histórica sincronizada | Parcial | 132 sesiones completas ES/NQ/MNQ, 15.840 barras RTH alineadas por símbolo. El proveedor no documenta contratos fechados ni rollover. No hay datos de profundidad/agresor para A. |
| Holdout cronológico intacto | Abierto | Muestra actual es exploratoria y compartida por los modelos; congelar reglas y conseguir un tramo futuro no usado. |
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

## Evidencia de A/C — 132 sesiones OHLCV
La aproximación de perfil asigna todo el volumen de cada vela al precio típico `(H+L+C)/3`, en bins de 2 puntos. No es volumen real por precio ni order flow. Resultados, costes, bootstrap y limitaciones en `RESEARCH_AMT_HYBRID_132_SESSIONS_2026-11-28.md`.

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
2. Conseguir para Fabio trades con lado agresor y, si se investigará absorción pasiva, BBO/profundidad; el OHLCV no es suficiente.
3. Verificar rollover/procedencia de la muestra y mantener un holdout cronológico futuro sin tocar.
4. Congelar especificaciones antes de iniciar paper trading prospectivo solo con fuente autorizada.

## Estado operativo
- Pruebas tecnicas anteriores: 104/104.
- Pruebas nuevas de IFVG Day 28: 7; total esperado: 111.
- Sin feed en vivo, sin broker, sin órdenes y sin dinero real.
- No contratar datos ni servicios sin autorización expresa.
