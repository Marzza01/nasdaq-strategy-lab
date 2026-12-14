# Fede M1 — expediente de adjudicación de fuente (section 309)

## Alcance y punto de partida

Estrategia definitiva 2026, M1 exclusivamente. Revisión de la evidencia existente, no adquisición de otra fuente. Checkpoint de partida 00949c5; matriz v94. No se repite la geometría ni el benchmark. La cola individual de section188 ya existe y conserva sus estados nulos; esta ficha es una guía de revisión de una decisión, no un sustituto de esa cola.

Fuente primaria archivada: https://www.youtube.com/watch?v=IzV6U0RjU7k (publicación 2026-08-27). Transcripción local: FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md. Se releyeron los intervalos indicados abajo. Los dos ejemplos son retrospectivos y proceden del mismo video. No se obtuvo otra grabación ni se confirmó una ejecución real.

## Correspondencia entre evidencia, código y decisión pendiente

| Gate exacto | Evidencia documental y límite | Campos de revisión existentes | Qué debe aportar una nueva fuente |
|---|---|---|---|
| opening_manipulation | 09:32–10:43 apertura y manipulación; 16:21 máximo manipulado; 19:30 dos máximos | expanded_opening_context.opening_liquidity, expanded_opening_trigger_context | Nivel y momento identificados por el autor, criterio de manipulación y ventana aplicable |
| liquidity_selection | 13:53–14:12 ejemplo de falla de desplazamiento bajo un mínimo; no convierte el reclaim en requisito universal de M1 | opening_liquidity.references, period_trigger_context | Referencia elegida frente a alternativas, identificación temporal y motivo |
| poi_reaction | 10:02–10:28 reacción a FVG; 14:12–14:32 explica FVG; 19:11–19:30 POI en ejemplo bajista | opening_poi, opening_sequence, expanded_opening_trigger_context | TF, tripleta y zona exactas, contacto y reacción suficiente antes de decidir |
| ifvg_invalidation | 14:48–15:00 invalidación del FVG del camino; 19:46 entrada ilustrativa tras cierre | ifvg_chronology, expanded_opening_trigger_context.snapshots | Gap exacto, lado, primera mecha/cierre y umbral realmente aceptado; motivo si dos gaps coinciden |
| target_selection | 10:02 objetivo claro; 16:21 objetivo dibujado; 19:11–19:46 objetivo y entrada ilustrativos | objective_ladders, htf_objectives, period_trigger_context | Objetivo local, TP y DOL contextual si existe, distinción de roles y ajuste de precio |
| path_clarity | 19:30 menciona un único FVG invalidado en el camino de su ejemplo | approach_path, expanded_opening_context.approach_path, objective_path | Origen y final del recorrido que revisa, obstáculos concretos y motivo de aceptación o rechazo |
| htf_context_reviewed | 13:28–13:53 análisis 15m/1H/4H de arriba abajo; 19:11 alineación ideal, no regla rígida | htf_context.variants, htf_objectives, period_trigger_context | Contexto que el autor tenía al decidir y qué hace cuando discrepan TF o variantes |

El ejemplo de falla de desplazamiento de 13:53 pertenece a la explicación que conduce al modelo de retroceso; no usarlo por sí solo para imponer una regla definitiva de M1. La gestión de 17:51–18:07 es habitual y no certifica break-even universal. 20:05–20:30 enseña el presupuesto 0.5–0.7% por trade y un trade por día o por sesión si opera ambas; esto no autentica un plan de riesgo ni la cuenta.

## Dos casos de calibración (no nuevos labels)

| Fecha de mercado (NY) | Fuente | Comparador de archivo | Incertidumbre |
|---|---|---|---|
| 17 agosto 2026 | 19:11–19:46, venta que el autor habría tomado | 09:33 NY; dos inversiones bajistas candidatas, velas de formación 09:26 y 09:31. Primeras mechas observadas al cierre 09:31 y 09:33 respectivamente. | Identidad exacta del gap, referencia/POI elegidos y precio de ejecución no certificados. |
| 20 agosto 2026 | 16:02–16:43, M1 ilustrado junto con otra variable | 09:41 NY; una inversión bajista candidata con vela de formación 09:36, mecha y cierre observados 09:41. | Un único comparador no prueba selección del autor; POI y stop exactos no confirmados. |

Referencia de archivo: reports/fede_2026_m1_two_case_sequence_section288_2026-12-10.json y reports/fede_2026_m1_aug20_causal_bracket_section287_2026-12-10.json. La hora de formación de la vela no es la hora de disponibilidad de su FVG. NQ/MNQ son comparadores correlacionados, no decisiones independientes. La cola reports/fede_2026_individual_adjudication_queue_2026-12-10.json mantiene los seis registros de M1 ilustrado; no agregarles etiquetas a partir de esta ficha.

## Ficha vacía para una decisión nueva (copiar una por decisión)

- Fuente original (URL o archivo autorizado; hash local si procede):
- Publicación / fecha de mercado (separadas):
- Intervalo de video revisado; cobertura de preapertura, decisión, gestión y cierre:
- Instrumento y contrato: visible / no visible; evidencia:
- Reloj NY de decisión y precisión de sincronización:
- Tipo de evidencia: contemporánea visible / explicación retrospectiva / regla general explícita / inferencia de archivo / desconocida.
- Decisión de Fede: entrada / rechazo explícito / no entrada con cobertura / desconocida. Nunca deducir rechazo de silencio.
- Identidad de revisión de mercado si existe: record_id, observer_payload_sha256, decision_cut, received_at, input_kind, history_sha256; en su ausencia dejar vacío.
- Para cada gate de la tabla: estado sin resolver / evidencia favorable / evidencia contraria / evidencia insuficiente; intervalo exacto del video, referencia escogida y alternativas descartadas, justificación del autor, hora de disponibilidad verificable y confianza/limitación.
- Stop, TP, gestión y presupuesto: solo declaración visible, no reconstrucción de ejecución.
- Revisor, fecha real de revisión, referencias a evidencia y conflictos con casos anteriores.

## Reglas de transferencia a los contratos existentes

La ficha es documental y no se importa directamente como condición causal. Separar fecha de revisión, hora de publicación y hora de disponibilidad de mercado. Si la disponibilidad al corte no puede establecerse, no crear una condición causal. El contrato fede_2026_bound_context_review.review exige context_sha256, value, available_at, evidence_ref por condición y valida oportunidad, presupuesto y cobertura por separado. Nunca fabricar esos campos ni convertir una explicación retrospectiva en un evento de ledger. Una declaración humana ligada a un contexto no es autenticación independiente. Mantener los siete gates en unresolved en el observador hasta evidencia pertinente y revisión explícita; no promover VERIFIED por completar esta ficha.

## Próxima entrada necesaria

1. Una grabación primaria nueva, accesible y autorizada, preferiblemente de sesión completa post-27 agosto, con decisión visible (incluidos casos de abstención y pérdida cuando se disponga). No seleccionar solo ganadores.
2. Confirmación escrita de permisos de NinjaTrader según FEDE_M1_PROVIDER_ACCEPTANCE_SECTION298.md, antes de instalar/activar prueba de duración limitada. El borrador de contacto ya existe y no se ha enviado. No contratar, usar créditos ni abrir cuenta por iniciativa del agente.

Sin esos insumos se pueden seguir haciendo comprobaciones offline, pero no se resuelve el bloqueo metodológico ni se certifica la conexión demo. Las verificaciones recientes section308 ya cubren el puente local; no repetirlas para simular avance. Cero nuevas reglas, cero órdenes, cero costes. No cambios de código ni pruebas nuevas en esta revisión documental.
