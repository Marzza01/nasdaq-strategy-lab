# Comparación de interpretación SMT alternativa — 132 sesiones
Fecha: 2026-11-28

## Advertencia de procedencia
Esta es una hipótesis candidata, no una regla oficial confirmada por Fede. Se deriva de un resumen de terceros cargado por un usuario en Scribd (7 vistas, 0 calificaciones, licencia © All Rights Reserved; autor/uploader visible: `franco.iriarte`): https://es.scribd.com/document/1072909286/Setup-a-Fede-Esses . No se atribuye autenticidad a ese documento ni se reemplaza la regla base.

El resumen describe la divergencia de esta manera:
- Long: ES hace un nuevo mínimo y NQ no lo confirma.
- Short: NQ hace un nuevo máximo y ES no lo confirma.
- Temporalidad indicada: 5M o 1M en el punto de barrida.
- SMT se presenta como confluencia opcional, no requisito obligatorio.

La regla SMT original de nuestro proxy comparaba barridos del NQ contra ES en la misma dirección relativa. Para investigar la ambigüedad se codificó la convención del resumen de terceros en un script separado, sin modificar `smt_replay.py` ni las reglas originales.

## Resultados del diagnóstico de eventos
Los candidatos se puntuaron individualmente, con las mismas entradas, stops, objetivos y costes. Eventos solapados pueden aparecer; no es un P&L ejecutable.

### B base
| Grupo | Eventos | Win rate | PF | Media por evento |
|---|---:|---:|---:|---:|
| SMT alternativa aceptada | 318 | 32,39 % | 0,630 | -$10,24 |
| SMT alternativa rechazada | 1.567 | 38,93 % | 0,864 | -$3,38 |

Bootstrap por sesión de la diferencia de expectativa (aceptadas menos rechazadas): percentiles 5/50/95 = -$11,261 / -$6,801 / -$2,332; 0,4 % de remuestreos positivos. En B base esta interpretación candidata empeora claramente la selección dentro de este proxy.

### B refinada
| Grupo | Eventos | Win rate | PF | Media por evento |
|---|---:|---:|---:|---:|
| SMT alternativa aceptada | 66 | 40,91 % | 0,838 | -$3,77 |
| SMT alternativa rechazada | 532 | 33,27 % | 0,664 | -$9,12 |

Bootstrap por sesión de la diferencia de expectativa: percentiles 5/50/95 = -$4,448 / +$5,187 / +$15,508; 80,5 % de remuestreos positivos. La señal de mejora aparece solo en la variante refinada y su intervalo todavía incluye cero.

### Libro filtrado, separado de la comparación por eventos
La variante refinada con la convención alternativa produjo 66 eventos aceptados y neto hipotético agregado de -$249; la variante sin SMT produjo 518 operaciones y -$5.145,50 en el replay de cartera. No comparar directamente ambos netos como mejora de calidad: la frecuencia y el solapamiento cambian. Ninguno es rentable.

## Interpretación
La dirección de SMT sí importa: una convención distinta produce diagnósticos diferentes, sobre todo en B refinada. Sin embargo, esta muestra no autoriza a escoger la interpretación que mejor se ve ni a sustituir la regla oficial. Se necesita confirmar la dirección, pivotes y timeframe en material primario de Fede. No ajustar el lookback, ventana o stops en esta misma muestra.

## Estado y siguiente paso
- Baseline SMT original intacto.
- Convención alternativa aislada como candidato experimental.
- 4 pruebas unitarias nuevas pasan.
- Próximo paso: obtener o revisar el contenido primario de las lecciones del Bootcamp sobre dirección diaria (día 22), SMT (día 26), IFVG (día 28), CISD (día 34), no-trade (día 37), estrategia personal (día 38), backtesting (día 41), operaciones (días 42/45) y múltiples temporalidades (día 47). Los índices de lección son pistas del temario, no reglas extraídas.
- No hay feed en vivo, compras de datos, órdenes ni dinero real.

Artefactos: `smt_direction_candidate.py`, `test_smt_direction_candidate.py`, `reports/smt_direction_candidate_132.json`.
