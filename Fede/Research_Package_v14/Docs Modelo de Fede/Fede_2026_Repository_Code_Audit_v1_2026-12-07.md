# Fede — auditoría selectiva del código de estrategia 2026

**Corte:** 7 de diciembre de 2026
**Alcance:** módulos centrales de reglas, IFVG, selección M1/M2/M3 y guardrails. No es todavía una auditoría exhaustiva de todos los módulos B-2026 ni de todos los scripts del repositorio.
**Estado:** PARTIAL_CODE_AUDIT; no declarar la estrategia completa ni lista para trading.

## 1. Ventanas: separación de investigación y autorización

Se inspeccionaron fede_2026_rules.py y sus consumidores directos. La clasificación histórica strategy_window() se usa en módulos de candidatos, replay y sensibilidad; varios análisis dependen de conservar la etiqueta histórica 08:00–09:30 ET como ventana candidata de investigación.

Problema encontrado: evaluate_trade_gate() heredaba esa clasificación y podía aceptar la ventana etiquetada como asia, aunque la fuente definitiva 2026 omite AM/PM. La interpretación 08:00 AM no está autorizada.

Corrección aplicada:
- strategy_window() conserva su comportamiento de clasificación histórica y ahora documenta que no autoriza operaciones.
- Se añadió authorized_strategy_window(), que solo devuelve NY AM (09:30–11:00 ET), confirmada por la fuente.
- evaluate_trade_gate() rechaza el intervalo candidato Asia con asia_window_unresolved; el resto de ventanas no autorizadas también falla cerrado.
- No se modificó WINDOWS ni el resultado de la clasificación usado por los replays y análisis históricos.
- La búsqueda de referencias confirmó que evaluate_trade_gate() solo se invoca desde su propio módulo de pruebas; strategy_window() sí tiene consumidores de investigación. La separación evita alterar esos consumidores.

## 2. Detector FVG/IFVG

fede_2026_ifvg.py implementa geometría FVG de tres velas, inversión por cierre estricto del cuerpo más allá del borde opuesto, un evento por FVG y validación opcional de continuidad temporal. La continuidad se compara en UTC para no fallar en los cambios DST. El conteo de FVG sobre el camino excluye zonas futuras por índice.

Límite de procedencia: el cierre corporal está versionado a Bootcamp Day 28 / histórico 2025. La fuente definitiva 2026 no resuelve cuerpo frente a mecha. El propio módulo declara IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 = False y unresolved_body_vs_wick. No se promueve esta implementación a regla 2026 verificada.

El detector no decide si el POI es visualmente claro, relevante, activo, no mitigado ni si el target elegido es correcto. No produce una entrada por sí mismo.

## 3. Contexto HTF y prioridad de escenarios

- fede_2026_htf_alignment.py acepta etiquetas manuales revisadas para 1H, 4H y 15m. M1/M2 solo muestran consenso direccional cuando las tres etiquetas coinciden. No calcula tendencia, swings ni Daily Bias desde OHLC. M3 permanece manual por falta de una regla general de dirección.
- fede_2026_scenario_precedence.py implementa prioridad M1 → M2 → M3 con entradas booleanas o desconocidas. Un M1/M2 no resuelto bloquea la selección posterior. El resultado es una ruta de revisión manual, nunca una señal ni una autorización.
- fede_2026_model_adjudication.py valida registros manuales contra la fuente primaria canónica, timecodes dentro de 22:25.94, timestamps con zona horaria, evidencia de gráfico, revisión HTF, secuencia liquidez → POI → IFVG → entrada y requisitos específicos de cada modelo. No clasifica gráficos ni detecta eventos.

## 4. Guardrails de riesgo y sesión del paquete v14

- fede_2026_risk_guard.py usa Decimal para aceptar únicamente 0.005–0.007 (0.5%–0.7%), registra un presupuesto por fecha/sesión y puede persistirlo en SQLite con clave única. Los tests cubren reinicio, dos instancias y solicitudes concurrentes; TP/SL cierran la sesión y el break-even solo emite revisión manual.
- fede_2026_strategy_guard.py autoriza únicamente NY AM 09:30–11:00 ET, bloquea Asia como ASIA_WINDOW_UNRESOLVED, exige adjudicación manual 2026, coincidencia de sesión/instrumento/timestamp, objetivo claro y condiciones diarias favorables.
- Estos módulos son una implementación de referencia del paquete documental v14. No se encontró integración directa de ellos en el pipeline raíz de candidatos/replay. No se deben describir como guardrails integrados de producción.

## 5. Brechas de integración detectadas

1. Hay dos capas de validación: los módulos raíz B-2026 y los guardrails/adjudicador del paquete v14. Sus esquemas no están unificados.
2. El motor raíz de candidatos usa sus propias anotaciones y gates; el validador v14 es un contrato manual separado. Antes de integrar hay que mapear campos, semántica, timestamps, estados y procedencia sin perder evidencia.
3. El detector IFVG corporal sigue siendo un proxy histórico en B-2026, no una regla 2026 resuelta.
4. La autorización de Asia permanece bloqueada; las etiquetas históricas 08:00–09:30 se conservan solo para investigación/replay.
5. No se inspeccionaron todavía todos los módulos de gestión de órdenes, costes, replicación, datos y reportes ni toda la suite del repositorio.

## 6. Pruebas ejecutadas

| Grupo | Resultado | Alcance |
|---|---:|---|
| Suite raíz Fede focalizada | 195/195 PASS | 12 módulos, incluye reglas, IFVG, HTF, precedencia, candidato, ejecución, replay, bracket, sensibilidad, validación y SMT |
| Guardrails/adjudicación v14 | 116/116 PASS | risk guard, strategy guard y model adjudication |
| py_compile | PASS | fede_2026_rules.py y test_fede_2026_rules.py |
| git diff --check | PASS | cambios de código |

Las 195 pruebas se ejecutaron con -W error. Las 116 pruebas v14 se repitieron después del cambio y también pasaron. Son pruebas de software, no validación estadística ni evidencia de rentabilidad.

## 7. Estado y siguiente trabajo

- Comportamiento del gate de ventanas: probado localmente; solo NY AM queda autorizado en esta capa.
- Clasificación histórica y replay: preservados; no recalculados ni reetiquetados.
- IFVG cuerpo/mecha 2026: UNRESOLVED.
- HTF, precedencia y adjudicación: herramientas manuales; no detectores automáticos.
- Integración completa: PENDING.
- Backtest, P&L, paper trading prospectivo y trading real: no ejecutados ni autorizados por esta auditoría.

Próximo paso: auditar el pipeline raíz B-2026 de extremo a extremo y reconciliarlo con el esquema de adjudicación v14 antes de integrar guardrails. Mantener la fuente histórica 2025 separada de la estrategia definitiva 2026.

## 8. Seguimiento del pipeline B-2026: gates Asia e IFVG — 7-dic-2026

La inspección end-to-end confirmó que candidate → review_validation → execution_spec → scenario_replay usaba sus propios gates. Se integró en los dos puntos de paso críticos:

- fede_b2026_candidate.py ahora consulta authorized_strategy_window() y bloquea Asia; también consulta IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 y bloquea NY AM mientras la definición cuerpo/mecha siga sin resolver.
- fede_b2026_execution_spec.py vuelve a comprobar ambos gates antes de permitir una especificación para replay.
- review_validation hereda el bloqueo del motor de candidatos; scenario_replay hereda el bloqueo de execution_spec.
- Los manifiestos conservan las etiquetas Asia para investigación; no se alteran timestamps, filas ni datos históricos.

La sensibilidad IFVG tiene 11 variantes: 7 con cruce de mecha anterior al cierre corporal, 4 en la misma vela, 10 velas de mecha sola y hasta 95 minutos de demora. No hay señales ni trades en ese informe. La definición 2026 sigue unresolved_body_vs_wick; el detector Day 28/2025 queda como proxy histórico, no regla 2026.

Se encontraron 264 filas en candidate review (132 Asia, 132 NY AM) y 423 en execution template (167 Asia, 256 NY AM), todas pendientes. No se encontró un archivo de adjudicación manual completada.

Brecha de integración adicional: el root usa risk_percent 0.5–0.7 (porcentaje) mientras v14 usa risk_fraction 0.005–0.007 (fracción Decimal). La conversión es percent / 100. No pasar 0.5 directamente al parser v14. El ledger SQLite y el esquema de adjudicación v14 aún no están integrados al pipeline raíz.

Pruebas tras estos gates: 195/195 pruebas raíz Fede y 116/116 v14 PASS; py_compile y git diff --check PASS. El gate de backtest queda bloqueado para todos los candidatos hasta resolver IFVG; Asia además requiere aclarar AM/PM. No se ejecutó backtest.


## 9. Adjudicación primaria IFVG: origen y límite del detector

La fuente definitiva 2026 revisada es una composición de audio de 22:25.94, sin pista de video ni gráficos. El audio describe IFVG como FVG invalidado, pero no define body-close frente a wick-only. La frase de entrada al cierre (19:40–19:50) no fija un umbral universal.

Day 28/2025 tiene captions automáticos que describen cierre del cuerpo en 02:44.640–02:49.229 y 12:03.639–12:10.230; 13:19.839–13:24.360 contiene ambigüedad ASR. El detector histórico queda documentado como proxy; su revisión humana sigue pendiente. La regla 2026 permanece unresolved y el gate bloquea candidato/replay.
