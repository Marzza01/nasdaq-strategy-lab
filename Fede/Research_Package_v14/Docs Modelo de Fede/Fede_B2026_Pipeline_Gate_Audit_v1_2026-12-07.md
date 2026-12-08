# Fede B-2026 — auditoría de gates del pipeline y brechas de integración

**Corte:** 7 de diciembre de 2026
**Estado:** BACKTEST_GATE_BLOCKED; ASIA_WINDOW_UNRESOLVED; IFVG_BODY_VS_WICK_UNRESOLVED.
**Alcance:** pipeline de candidato, adjudicación manual, especificación de ejecución y replay. No es un backtest ni una auditoría completa de rentabilidad.

## 1. Recorrido del pipeline

1. fede_b2026_candidate.py crea candidatos de investigación y revisa evidencia común/modelos M1/M2/M3.
2. fede_b2026_review_validation.py compara la adjudicación humana con el manifiesto inmutable y llama al motor de candidatos para validar una fila marcada adjudicated_valid.
3. fede_b2026_execution_spec.py exige una adjudicación válida, timestamps, trigger, stop, target, BE, riesgo y parámetros de coste; calcula sizing nominal de MNQ.
4. fede_b2026_scenario_replay.py valida la especificación y después usa barras OHLC de 1 minuto para simular escenarios.
5. fede_b2026_bracket_replay.py es un simulador separado de gestión de bracket; no debe utilizarse como detector de candidatos ni como prueba de que una entrada es válida.

El pipeline no envía órdenes ni tiene autorización de trading real. El replay histórico y la gestión de bracket son simulaciones.

## 2. Estado de los registros existentes

| Archivo / colección | Filas | Distribución | Estado |
|---|---:|---|---|
| Candidate review manifest | 264 | 132 Asia 08:00–09:30; 132 NY AM | awaiting_manual_annotation |
| Event review candidates | 41 | 10 Asia; 31 NY AM | awaiting_visual_and_htf_review |
| Execution template | 423 | 167 Asia; 256 NY AM | pending; no ejecución adjudicada |
| Completed manual adjudication | No encontrado | — | No existe archivo de adjudicación completa en el repositorio revisado |

Los manifiestos conservan la ventana Asia como etiqueta de investigación para no destruir cobertura ni metadatos. Eso no la convierte en una sesión 2026 autorizada.

## 3. Dos bloqueos de fuente integrados

### 3.1 Ventana Asia

La fuente definitiva 2026 omite AM/PM para la ventana escrita como 08:00–09:30. El clasificador histórico conserva la etiqueta para investigación, pero ahora:

- evaluate_b2026_candidate() rechaza Asia como asia_window_unresolved.
- validate_execution_row() rechaza las especificaciones Asia antes de que puedan entrar a scenario replay.
- review_validation hereda el bloqueo al validar candidatos finales.
- scenario_replay hereda el bloqueo desde execution_spec.
- Los 167 registros Asia de la plantilla y los 132 registros Asia del manifiesto se conservan como investigación pendiente.

### 3.2 IFVG: cuerpo frente a mecha

El detector raíz declara:
- IFVG_RULE_SOURCE_VERSION = Fede Bootcamp Day 28 / historical 2025.
- IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 = False.
- IFVG_RULE_STATUS_FOR_DEFINITIVE_2026 = unresolved_body_vs_wick.

El pipeline B-2026 usaba antes el campo ifvg_body_close_confirmed como requisito, heredado de Day 28. Se corrigió la procedencia y ahora:
- candidate engine bloquea candidatos NY AM con ifvg_definition_unresolved_for_2026 mientras la constante fuente sea False.
- execution_spec aplica el mismo bloqueo antes de aceptar una especificación para replay.
- review_validation y scenario_replay heredan el bloqueo.
- El campo del esquema ahora se etiqueta explícitamente como variante histórica Day 28; no significa que la fuente 2026 haya elegido cuerpo.

El informe de sensibilidad del 5-dic contiene 11 variantes:
- 4 casos con cruce por mecha y cierre corporal en la misma vela.
- 7 casos donde el cruce por mecha precede al cierre corporal.
- 10 velas de mecha sola antes del cierre corporal.
- Retraso máximo entre mecha y cuerpo: 95 minutos.
- 0 señales y 0 trades de backtest.
Estas observaciones no eligen la regla. El timestamp candidato seleccionado en ese estudio deriva del detector histórico Day 28, no de una regla confirmada 2026.

## 4. Efecto combinado

La puerta de backtest 2026 permanece bloqueada para todos los candidatos hasta resolver la definición IFVG cuerpo/mecha en fuente primaria. Incluso después de resolverla, Asia seguirá bloqueada hasta aclarar AM/PM. NY AM es la única ventana confirmada actualmente.

Los tests que ejercitan la lógica de M1/M2/M3 simulan explícitamente la constante IFVG como confirmada mediante patch de prueba. En ejecución normal la constante sigue False y el gate bloquea. Que los tests de ramas pasen no abre el backtest real.

## 5. Diferencia de unidades de riesgo — integración pendiente

- B-2026 root usa risk_percent = 0.5–0.7 (puntos porcentuales). En size_mnq, 0.5 sobre equity de $10,000 produce presupuesto nominal de $50.
- El risk guard v14 usa risk_fraction = 0.005–0.007 (fracción decimal); su parser documenta que 0.005 significa 0.5%.
- La conversión obligatoria al reconciliar esquemas es fraction = percent / 100. No pasar 0.5 directamente a parse_risk_fraction().
- El root usa float para sizing; v14 usa Decimal. La integración debe convertir y validar en Decimal antes de persistir el presupuesto.
- El root aplica una regla de una operación por fecha/ventana mediante revisión; v14 ofrece un ledger SQLite durable por fecha/sesión. La persistencia todavía no está integrada al pipeline raíz.

## 6. Otras brechas

- El adjudicador manual v14 y el esquema CSV raíz tienen campos y semánticas diferentes; no están unificados.
- El guardrail v14 de riesgo y su ledger SQLite no están conectados directamente al pipeline B-2026.
- Las referencias stop (IFVG creator candle extreme / relevant swing), take-profit y break-even requieren trazabilidad de fuente; no deben asumirse verificadas por aparecer en la plantilla.
- next_bar_open_assumption es una hipótesis de ejecución para investigación, no una regla de entrada confirmada.
- scenario_replay trabaja con OHLC de 1 minuto; no reproduce ticks, DOM, cola, latencia real ni fills de broker.
- bracket_replay simula gestión de bracket y BE, pero no valida el setup ni sustituye el gate de candidato.
- El pipeline no ha ejecutado un backtest válido mientras estos gates sigan bloqueados.

## 7. Cambios y pruebas

Código modificado:
- fede_b2026_candidate.py: importa el estado IFVG 2026 y authorized_strategy_window(); bloquea Asia e IFVG no resuelto.
- fede_b2026_execution_spec.py: vuelve a comprobar ventana e IFVG antes de validar la especificación de replay.
- fede_b2026_review_schema.py: aclara que ifvg_body_close_confirmed registra la variante histórica Day 28.
- fede_2026_rules.py: conserva la clasificación histórica y separa la ventana autorizada NY AM.

Pruebas:
- 195/195 pruebas raíz Fede PASS con -W error.
- 116/116 pruebas v14 PASS.
- py_compile PASS en módulos y tests modificados.
- git diff --check PASS.

Estas pruebas verifican los gates y simuladores cubiertos; no demuestran rentabilidad ni validan la regla IFVG.

## 8. Criterio para reabrir el backtest

1. Cotejar la fuente primaria 2026 y resolver cuerpo vs mecha con timecodes y ejemplos visuales.
2. Versionar la regla confirmada y migrar el esquema de revisión para no presentar Day 28 como definición 2026.
3. Mantener Asia bloqueada hasta evidencia inequívoca de AM o PM.
4. Reconciliar risk_percent y risk_fraction, Decimal, ledger SQLite y adjudicación manual.
5. Revalidar todas las filas manuales y volver a correr las pruebas completas.
6. Solo entonces habilitar un replay de investigación; el replay no equivale a trading real.


## 9. Corrección de procedencia en artefactos generados — 7-dic-2026

Se encontraron cuatro CSV generados que aún describían Day 28 como detalle IFVG de la especificación 2026. Se corrigió únicamente la columna source_specification en 387 filas, sin alterar timestamps, event_id, precios, medidas ni estados:
- candidate_review_manifest: 264 filas.
- event_review_candidates: 41 filas.
- post_event_path_diagnostics: 41 filas.
- visual_review/event_temporal_audit: 41 filas.

La nueva etiqueta declara que cuerpo/mecha sigue sin resolver y que el detector Day 28 es un proxy histórico 2025. La corrección es de procedencia, no una recalculación de eventos ni de resultados.


## 10. Adjudicación de fuente primaria IFVG 2026 — 7-dic-2026

Se revisó la composición Descript `definitive_2026_strategy.f140.m4a` (22:25.94). El proyecto contiene audio, no video ni gráficos. Los pasajes 14:50–15:00 definen IFVG como un FVG invalidado; 19:40–19:50 menciona una entrada al cierre de una vela, pero no establece cuerpo frente a mecha como regla universal. No hay evidencia visual disponible.

La comparación con Day 28/2025 confirma que los captions históricos sí mencionan cierre del cuerpo en 02:44.640–02:49.229 y 12:03.639–12:10.230. El segmento 13:19.839–13:24.360 contiene una frase ASR ambigua. La revisión humana/audio-video de Day28 sigue pendiente.

Estado: HISTORICAL_BODY_CLOSE_ASR_SUPPORTED; HUMAN_VERIFICATION_PENDING; DEFINITIVE_2026_BODY_VS_WICK_UNRESOLVED. No promover Day28 al contrato 2026. Ver Fede_IFVG_2026_Primary_Source_Adjudication_v1_2026-12-07.md.
