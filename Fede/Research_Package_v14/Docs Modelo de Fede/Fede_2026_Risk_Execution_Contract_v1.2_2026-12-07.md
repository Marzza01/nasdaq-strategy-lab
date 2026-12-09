# Fede — contrato técnico de gestión de riesgo y sesión (estrategia definitiva 2026)

**Versión:** 1.2
**Corte:** 7 de diciembre de 2026  
**Alcance:** guardrails de sesión y riesgo basados únicamente en la fuente primaria 2026 disponible.  
**Estado:** `SOURCE_RULES_DOCUMENTED; LOCAL_REFERENCE_IMPLEMENTATION_TESTED; ASIA_WINDOW_UNRESOLVED; ROOT_RESEARCH_GATE_FAIL_CLOSED; FULL_PIPELINE_INTEGRATION_PENDING`.

## 1. Fuentes y separación histórica

La fuente de autoridad para este contrato es la transcripción exportada de la estrategia definitiva 2026, audio de aproximadamente 22:25.9. Los pasajes relevantes consignados en la auditoría son:

| Regla | Timestamp de la fuente 2026 | Qué permite especificar |
|---|---:|---|
| Ventanas Asia y NY AM | 07:24–08:36 | NY AM 09:30–11:00 ET. Asia: el audio dice 08:00–09:30 ET, pero omite AM/PM; la hora exacta no queda resuelta. |
| Preparación y cierre de gráficos | 08:19–08:36 | Preparar 15 minutos antes y cerrar gráficos al terminar la ventana |
| Objetivo claro | 10:02–10:30; 15:00–15:30 | Exigir un objetivo identificable; no define distancia universal |
| Abstención por malas condiciones generales | 12:21–12:39 | Si las condiciones generales del día son malas, abstenerse |
| Contexto HTF al ejecutar en 1m | 13:28–13:53 | Comprender 1H, 4H y 15m antes de ejecutar |
| Movimiento de SL / break-even | 17:51–18:24 | Revisar el primer máximo/mínimo intermedio que no sea el objetivo final; destino exacto no cuantificado |
| Fin de sesión tras TP o SL | 18:24–18:40 | Una vez tomada la variable, TP o SL termina la búsqueda de otra variable en esa sesión |
| Riesgo y frecuencia | 20:05–20:30 | 0.5%–0.7% por trade; un trade por día y, si se operan ambas sesiones, uno por sesión |

Day 15, Day 17 y Day 19 del Bootcamp 2025 siguen sin proyectos de audio/transcripción humana en el Drive de Descript, pero tienen captions automáticos oficiales de YouTube en español. Day 17 cuenta con revisión ASR preliminar; Day 15 y Day 19 requieren revisión. No se importan reglas históricas de esas clases ni de la compilación secundaria de Scribd. Day 22 y Day 37 son fuentes históricas 2025 y no se mezclan con este contrato.

## 2. Reglas que sí se pueden convertir en guardrails

### 2.1 Porcentaje de riesgo

- Aceptar únicamente un porcentaje configurado dentro del intervalo **0.5%–0.7%** por operación.
- Conservar el valor elegido en el registro de la operación.
- No seleccionar automáticamente 0.5%, 0.6% o 0.7%; la fuente no explica cómo elegir dentro del rango.
- No calcular todavía contratos/lotes: la fuente 2026 no define la base monetaria, la fórmula, el tick value, el point value, los costes ni el método de redondeo.

### 2.2 Presupuesto por sesión

- La clave de control es la combinación **fecha de trading + sesión**.
- Permitir como máximo una variable/operación por sesión.
- Asia y NY AM son presupuestos independientes si el operador decide operar ambas.
- No introducir un límite agregado diario adicional: la fuente no lo define para el caso de operar ambas sesiones.
- Una vez registrado un trade, bloquear una segunda variable en esa misma sesión.
- Si el resultado registrado es TP o SL, cerrar la sesión y bloquear cualquier otra variable.

### 2.3 Condiciones previas

- Exigir que el operador registre si las condiciones generales del día son buenas. Si son malas, abstenerse.
- Exigir un objetivo claro antes de permitir que el guardrail autorice el paso a la capa de señal.
- Estas dos comprobaciones son puertas manuales. La fuente 2026 no proporciona un filtro cuantitativo completo para decidir automáticamente cuándo el día está en malas condiciones.

### 2.4 Break-even

- Cuando se alcance el primer máximo/mínimo intermedio que no sea el objetivo final, emitir un evento `MANUAL_BE_REVIEW_REQUIRED`.
- No mover automáticamente el SL al precio de entrada ni a otro nivel.
- La fuente describe el criterio que dispara la revisión, pero no cuantifica el precio de destino ni una fórmula universal de buffer.

## 3. Reglas que NO se implementan todavía

| Componente | Motivo | Estado |
|---|---|---|
| Tamaño de posición por contrato | Faltan base de equity/balance, point/tick value, stop distance, comisiones, slippage y regla de redondeo; Day 19: captions disponibles; revisi?n ASR pendiente. | `BLOCKED_PRIMARY_DETAIL` |
| Selección de 0.5% vs 0.7% | La fuente da un rango, no una regla dinámica para elegir dentro de él. | `MANUAL_PARAMETER` |
| Ubicación universal del SL | El ejemplo bajista coloca SL sobre el máximo, pero no es fórmula universal. | `EXAMPLE_ONLY` |
| Destino exacto del BE | No se cuantifica si el nuevo SL va a entry, a una zona, o a otro nivel concreto. | `PARTIAL` |
| Parciales / escalado / adds | No se especifican en la fuente 2026 revisada. | `NOT_SPECIFIED` |
| RR fijo | 1:1 y 1:1.3 son ejemplos, no objetivos universales. | `EXAMPLE_ONLY` |
| Límite agregado diario | No se infiere uno adicional cuando se operan ambas sesiones. | `NOT_SPECIFIED` |
| Filtro automático de “malas condiciones” | La regla general está expresada, pero no se define un algoritmo técnico. | `MANUAL_GATE` |
| Clasificación automática M1/M2/M3 | Las secuencias requieren criterios causales y adjudicación visual aún incompletos. | `BLOCKED_CAUSAL_SPEC` |
| Horario exacto de borde | La fuente da los intervalos, pero no se ha confirmado semántica inclusiva/exclusiva para el instante exacto de 09:30 y cierre. | `BOUNDARY_POLICY_PENDING` |

## 4. Contrato de la implementación local

Se creó `fede_2026_risk_guard.py` con las siguientes responsabilidades limitadas:

1. Validar que el porcentaje configurado sea finito y esté entre 0.005 y 0.007.
2. Identificar el presupuesto por `trading_date + session`.
3. Bloquear una segunda operación en la misma sesión.
4. Bloquear nuevas variables después de registrar TP o SL.
5. Rechazar el paso si el objetivo no está claro o si el operador marca malas condiciones generales.
6. Emitir una señal de revisión manual de break-even solo al alcanzar el primer swing intermedio que no sea el objetivo final.

El módulo **no** calcula tamaño, no elige SL/TP, no decide la calidad de M1/M2/M3, no crea señales y no envía órdenes.

## 5. Pruebas locales

La suite `test_fede_2026_risk_guard.py` cubre:

- límites inferior y superior del rango de riesgo;
- valores fuera de rango, `NaN` e infinito;
- rechazo por falta de objetivo o malas condiciones;
- bloqueo de una segunda operación por sesión;
- cierre y bloqueo tras TP y tras SL;
- independencia entre Asia y NY AM y entre fechas distintas;
- protección ante ID de operación incorrecto y resultados no soportados;
- activación de revisión manual de BE sin mover el stop.

Estas pruebas verifican el comportamiento del guardrail local, no el repositorio original ni el rendimiento de la estrategia.

## 6. Condiciones para integrar en NASDAQ Strategy Lab

1. Recuperar el repositorio original y confirmar rama/HEAD/árbol de trabajo.
2. Inspeccionar el módulo actual de riesgo y las interfaces de sesión antes de integrar.
3. Revisar las captions Day 15/17/19 y cotejar audio/video; Day17 ya tiene auditor?a ASR preliminar. Mantener sus reglas en HISTORICAL_2025_ONLY.
4. Confirmar la semántica de límites horarios y la zona horaria `America/New_York`, incluido DST.
5. Obtener una especificación aprobada de tamaño de posición y base de riesgo antes de calcular contratos.
6. Integrar en una rama separada, ejecutar suite focalizada y completa y revisar regresiones.
7. No marcar `VERIFIED` hasta que fuente, regla, implementación y pruebas reales coincidan.

## 7. Criterio de aceptación

El guardrail puede considerarse **localmente probado** cuando sus pruebas pasan. No puede considerarse integrado, `VERIFIED` ni listo para trading real hasta superar las condiciones de la sección 6. Trading real permanece deshabilitado.


## 8. Actualizaci?n de estado ? 7 de diciembre de 2026

- Repositorio privado Marzza01/nasdaq-strategy-lab creado y sincronizado en project-main. El acceso al c?digo ya no est? bloqueado; la auditor?a de integraci?n real sigue pendiente.
- Corpus Bootcamp: 50/50 captions autom?ticos oficiales disponibles y hashes verificados.
- Day17: revisi?n ASR preliminar disponible; cotejo audiovisual pendiente.
- Day15 y Day19: captions disponibles; revisi?n de cifras, point/tick value, contratos, lotaje y herramientas pendiente.
- No se modific? ninguna regla del contrato 2026 por la recuperaci?n de fuentes hist?ricas 2025.
- No se modific? c?digo ni se ejecutaron backtests o se?ales. El estado de implementaci?n permanece pendiente de inspecci?n y pruebas en el repositorio.


## 9. Reconciliación de código y estado de integración — 7-dic-2026

La auditoría selectiva del repositorio encontró que el clasificador histórico strategy_window() etiqueta 08:00–09:30 ET como Asia para investigación/replay. Esa etiqueta no resuelve AM/PM y no debe autorizar una operación. El gate raíz evaluate_trade_gate() se actualizó para separar clasificación y autorización: authorized_strategy_window() solo admite NY AM 09:30–11:00 ET y el intervalo Asia devuelve asia_window_unresolved. La clasificación histórica se conserva sin cambios para los replays.

El paquete v14 mantiene guardrails de riesgo y estrategia que exigen adjudicación manual y bloquean Asia. Son módulos de referencia local; no se encontraron integrados directamente al pipeline raíz B-2026. La unificación de esquemas y la integración de extremo a extremo siguen pendientes.

Regresión local posterior al cambio: 195/195 pruebas raíz focalizadas y 116/116 pruebas v14 aprobadas; py_compile y git diff --check aprobados. Estos resultados no equivalen a backtest, rentabilidad ni validación de ejecución real.

La regla de IFVG por cierre corporal continúa siendo una referencia histórica Day 28/2025. La estrategia definitiva 2026 no tiene resuelta la distinción cuerpo/mecha; no usarla como regla 2026 hasta adjudicar fuente primaria.


## 10. Gate del pipeline B-2026 — IFVG y sesión

La auditoría de integración encontró que el pipeline raíz B-2026 heredaba la etiqueta Asia y usaba el detector corporal de Day 28/2025 como definición IFVG. Ambos supuestos son insuficientes para autorizar el backtest definitivo 2026.

Se corrigieron fede_b2026_candidate.py y fede_b2026_execution_spec.py para:
- bloquear Asia 08:00–09:30 ET mientras AM/PM no esté confirmado;
- bloquear cualquier candidato/replay mientras IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 sea False;
- conservar los manifiestos y sus filas como investigación, sin reescribir históricos.

La sensibilidad IFVG de 11 variantes muestra 7 cruces por mecha anteriores al cierre corporal y un retraso máximo de 95 minutos. No resuelve la fuente. El gate de backtest permanece cerrado para todos los candidatos hasta adjudicar cuerpo/mecha en la fuente primaria 2026.

Brecha de unidades de riesgo: el pipeline root expresa 0.5–0.7 como porcentaje; el risk guard v14 espera 0.005–0.007 como fracción Decimal. La integración debe convertir percent / 100 y preservar Decimal. El ledger SQLite y el adjudicador v14 aún no están conectados al pipeline raíz.

Pruebas: 195/195 root Fede PASS y 116/116 v14 PASS; compilación y diff check PASS. No se ejecutó backtest ni se generaron señales.


## 11. Adjudicación primaria IFVG y requisito de evidencia

La composición disponible de la fuente definitiva 2026 es audio-only. Describe la invalidación del FVG, pero no especifica cuerpo/mecha; la frase de entrar al cierre de una vela es contextual y no constituye un umbral universal. No hay gráficos disponibles para adjudicación visual.

Day 28/2025 contiene captions ASR con menciones explícitas al cierre corporal (02:44.640–02:49.229 y 12:03.639–12:10.230), pero la revisión humana sigue pendiente y un pasaje posterior es ambiguo. El detector corporal es histórico, no una regla 2026 confirmada. Mantener `IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 = False`.

## 2026-12-08 source clock correction

Source visual correction: existing 07:47 and 08:30 primary frames directly inspected; 08:30 explicitly shows 20:00-21:30 ASIA and 09:30-11:00 NY AM in New York time. AM/PM source ambiguity RESOLVED. Legacy 08:00-09:30 morning labels not source Asia; 167/423 execution rows, 1/7 priority variants, 132/264 context rows affected (overlapping tables). Added source-scoped schedule, preparation and DST tests, hash-verified impact report. Legacy gate unchanged and evening pipeline/data/trading-date migration pending; no relabeling, signal or replay. Historical Daily Bias not promoted. See Fede_2026_Asia_PM_Visual_Resolution_v1_2026-12-08.md. 77 focused tests passed.
