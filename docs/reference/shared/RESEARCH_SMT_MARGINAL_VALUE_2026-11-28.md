# Valor marginal del filtro SMT — 132 sesiones
Fecha: 2026-11-28

## Pregunta
¿Las señales B que el filtro SMT acepta tienen mejores resultados que las señales B que rechaza, evaluadas sobre los mismos candidatos y con la misma ejecución hipotética?

## Método
- Muestra: 132 sesiones sincronizadas ES/NQ/MNQ, 09:30-11:30 ET, 120 barras de 1 minuto por sesión.
- Señales: componente B de `engine.signals` y componente B de `refined`.
- Clasificación idéntica al filtro vigente: la divergencia SMT no nula más reciente entre la barra actual y las cuatro anteriores debe coincidir con la dirección de la señal.
- Ejecución hipotética: entrada en la apertura de la siguiente barra, 1 MNQ, $2/punto, stop 20, objetivo 30, $1,50 de comisión round-trip y 0,25 puntos de deslizamiento por lado. Máximo 15 barras; stop-first si stop y objetivo aparecen en la misma barra.
- Cada señal candidata se simula independientemente, incluso si coincide temporalmente con otra señal. Esto permite comparar señales aceptadas y rechazadas sobre la misma población de candidatos, pero **no es un libro ejecutable** y sus resultados no se suman como P&L de una cuenta.
- Bootstrap de diferencia de expectativa por señal agrupado por sesión: 2.000 remuestreos con semilla fija. Descriptivo; no es pronóstico ni prueba de independencia serial.

## Resultado — B base
| Grupo | Eventos | Win rate | PF | Neto hipotético | Media por evento |
|---|---:|---:|---:|---:|---:|
| SMT aceptadas | 390 | 35,38 % | 0,744 | -$2.629,50 | -$6,74 |
| SMT rechazadas | 1.495 | 38,46 % | 0,842 | -$5.928,00 | -$3,97 |

El filtro clasificó 390 señales como confirmadas, 1.218 sin SMT reciente y 277 con la divergencia más reciente en dirección opuesta; 19 señales del último minuto no tenían una barra siguiente y no eran ejecutables.

Diferencia de expectativa por evento (aceptada menos rechazada), bootstrap por sesión:
- Percentil 5: -$6,952.
- Mediana: -$2,705.
- Percentil 95: +$1,164.
- Fracción de remuestreos con diferencia positiva: 13,4 %.

### Desglose direccional — B base
| Dirección | Grupo | Eventos | Win rate | PF | Media por evento |
|---|---|---:|---:|---:|---:|
| Long | SMT aceptadas | 183 | 38,25 % | 0,852 | -$3,69 |
| Long | SMT rechazadas | 797 | 38,90 % | 0,855 | -$3,59 |
| Short | SMT aceptadas | 207 | 32,85 % | 0,660 | -$9,44 |
| Short | SMT rechazadas | 698 | 37,97 % | 0,826 | -$4,40 |

La diferencia se concentra en los shorts aceptados por el SMT actual. Es una hipótesis para revisar la correspondencia de dirección y contexto, no una razón para invertir señales o desactivar shorts.

## Resultado — B refinada
| Grupo | Eventos | Win rate | PF | Neto hipotético | Media por evento |
|---|---:|---:|---:|---:|---:|
| SMT aceptadas | 94 | 31,91 % | 0,616 | -$987,50 | -$10,51 |
| SMT rechazadas | 504 | 34,52 % | 0,694 | -$4.111,00 | -$8,16 |

### Desglose direccional — B refinada
| Dirección | Grupo | Eventos | Win rate | PF | Media por evento |
|---|---|---:|---:|---:|---:|
| Long | SMT aceptadas | 48 | 27,08 % | 0,523 | -$13,46 |
| Long | SMT rechazadas | 282 | 34,40 % | 0,689 | -$8,30 |
| Short | SMT aceptadas | 46 | 36,96 % | 0,720 | -$7,42 |
| Short | SMT rechazadas | 222 | 34,68 % | 0,700 | -$7,98 |

Diferencia de expectativa por evento (aceptada menos rechazada), bootstrap por sesión:
- Percentil 5: -$10,649.
- Mediana: -$2,472.
- Percentil 95: +$6,067.
- Fracción de remuestreos con diferencia positiva: 30,4 %.

## Interpretación
En ambas variantes, los eventos aceptados por el SMT actual tienen menor expectativa media y menor PF que los rechazados. Sin embargo, los intervalos de bootstrap incluyen cero. La evidencia no demuestra que SMT sea perjudicial de forma estadísticamente concluyente; sí muestra que **no hay evidencia de valor predictivo marginal positivo** para esta definición de SMT y estas señales proxy.

La asimetría direccional es una pista, no una conclusión. En el B base, los shorts aceptados son el grupo más débil; en B refinada el comportamiento cambia. No se deben invertir señales, apagar un lado ni optimizar por mes con esta muestra.

Que la pérdida total del libro filtrado sea menor se explica en parte por la reducción de frecuencia. No debe confundirse con selección de entradas mejores. El diagnóstico independiente permite comparar los mismos candidatos, pero al permitir eventos solapados no representa exposición, margen ni P&L de una cuenta.

## Decisión
- No relajar filtros ni modificar umbrales para conseguir más operaciones.
- No eliminar ni promover SMT basándose en esta única evaluación.
- Mantener congelada la regla y verificar primero que la interpretación de divergencia, dirección y temporalidad coincide con las reglas reales de Fede.
- Consultar `FEDE_RULES_SOURCE_AUDIT_2026-11-28.md`: las fuentes públicas confirman que IFVG es central, pero no exponen todas las reglas mecánicas.
- Siguiente análisis: revisar dirección, pivotes y contexto de SMT a la luz de las reglas originales; luego exigir validación en datos cronológicos nuevos.

## Limitaciones
Los modelos son proxies de ingeniería, no reproducciones verificadas de Fede. OHLCV de un minuto no muestra bid/ask, lado agresor, profundidad ni orden intrabar. La fuente no documenta contratos fechados ni rollover. Las señales pueden solaparse y el bootstrap ignora dependencia entre sesiones. No inferir rentabilidad futura.

Artefactos: `smt_marginal_value.py`, `test_smt_marginal_value.py` y `reports/smt_marginal_value_132.json`.
