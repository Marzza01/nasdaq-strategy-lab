# Day31 Trading Plan — fuente ASR y auditoría histórica local (Section 552)

Fecha 2026-12-14. Alcance HISTORICAL_2025_ONLY. Código ac4af44fbd1dd4d76ba9ff8a92289782e29605c1.
Base: Fede_Day31_Trading_Plan_Source_Review_v1_2026-12-07.md, Fede_Day23_Overconfidence_Source_Review_v1_2026-12-07.md y Day24 v2. Se preservan los snapshots de plan viejo/nuevo, no se mezclan con 2026.

## Fuente

ZIP del Bootcamp archivado y verificado en Section 551. Se reabrieron los siguientes archivos VTT y TXT y se verificaron los SHA-256 contra el índice:

| Día | Video | Segmentos | SHA256 VTT | SHA256 TXT |
|---|---|---:|---|---|
| 31 | 8-gG13AyuSA | 1314 | 0228cbf748902a021f2ebe6177e70b177b84732e43802b05b38020bec39e44c1 | 9882388fbdfc1ab7ac36f168214f943fdad34ea70e799413ecacfdf9e4be7770 |
| 23 | WYHsyIX40XU | 1502 | 2132f54ce2e18dfb6507a735237c43a27937159c005cccadc5756af3bfdd58a3 | 23ea5ea3b0659197a6be3a4850effd8bb0a2cdc77d19a5d58ee36e219ac49e46 |

Enlaces: https://www.youtube.com/watch?v=8-gG13AyuSA y https://www.youtube.com/watch?v=WYHsyIX40XU . Ambos captions automáticos, no revisados contra audio o libreta original. Los hashes de VTT/TXT no constituyen dos fuentes independientes.

## Adjudicación acotada

| Fuente y tramo | Contenido | Límite |
|---|---|---|
| Day31 05:15–06:30 | Preparación, ejemplo premarket en día CPI/PPI, horario AM y excepción lunch. | No duración universal de excepción ni selector objetivo. |
| Day31 09:12–10:59 | Evita entrar antes de noticia roja relevante a la ventana; caso FOMC 14:00 no impide por sí solo operar 09:30–11:00. Rechaza 1.5% diario y retrocesos contra sesgo conocido. | No veto universal todo el día, no calendario ni minutos de buffer confirmados. |
| Day31 11:15–12:32 | Plan vigente narrado: preparación 08:45/09:00–09:30 NY, 09:30–11:00 NY, sin PM, excepción 11–12 si AM acumula y luego distribuye, riesgo 0.5% en cada trade, dos entradas diarias, 1% total, journal diario. SL de swing o excepción de vela creadora. | Base monetaria del porcentaje, inclusión de comisiones, bordes exactos, selector SL/BE y condición de excepción no formalizados. |
| Day31 12:39–13:43 y 13:47–14:25 | A+ como grado ideal, Daily Bias/PDCC, liquidez relevante, POI HTF, continuación, IFVG/CISD/FVG/SMT; no forzar contra tendencia o sin setup. | No fórmula A+, no lógica universal IFVG AND/OR CISD adjudicada. |
| Day23 02:36–03:22 | Consistencia de riesgo personal histórico 0.5%. | No valida rendimiento, probabilidad o tamaño de muestra obligatorio. |
| Day23 21:43–22:25 | Evitar operar sin stop por revancha y registrar emociones. | No clasificador psicológico ni gestión automática. |

La diferencia relevante frente a v1 es explicitar que una noticia roja posterior al AM no es necesariamente veto de la ventana AM. La relevancia se declara manualmente; no se deduce del nombre del evento. No se certifica la excepción premarket ni se traslada a agosto 2026.

## Implementación

fede_day31_plan_review.py utiliza JournalStore y verified_payload, no crea trades ni muta SQLite. Examina las últimas revisiones disponibles de una fecha civil NY, rechaza revisión posterior al corte y no reconstruye un snapshot anterior. Para comparar porcentajes exige base monetaria positiva declarada, reloj anterior a las entradas, referencia y ámbito de cuenta explícito; no autentica ese ámbito ni vincula automáticamente el journal a una cuenta. Usa aritmética exacta: 0.5%, máximo diario 1% y dos entradas suministradas. Una salida no borra una entrada. Se distingue porcentaje por debajo/igual/por encima de 0.5%. El límite de riesgo compara riesgo **planificado suministrado** (no pérdida neta, no drawdown ni margen).

La cobertura de entradas es una declaración explícita del mismo ámbito conocida al corte; cobertura anterior o ausente no autoriza concluir que el límite se cumplió. No se convierte ausencia de registro en no-trade. Contexto por trade requiere evidencia previa o simultánea a la entrada; las noticias requieren reloj de conocimiento no posterior al contexto, alcance explícito, publicación y recepción si disponibles. Distingue AM, premarket, lunch y fuera de horario con intervalos de ingeniería; no fija apertura premarket ni reloj de exchange. Excepciones se muestran como declaradas y no certificadas. Sesgo y confluencias son manuales; ausencia explícita de ambos IFVG/CISD es señal de revisión histórica, presencia de uno no prueba disparador. No asigna grado A+ ni señales ni órdenes.

Uso local: `python fede_day31_plan_review.py journal.sqlite3 request.json --output review.json`. No sobrescribe exportación. Solicitud explícita: day, as_of, risk_base {usd, known_at, evidence_ref, account_scope}, coverage {all_entries_reported, known_at, evidence_ref, account_scope}, contexts (por trade_id, opcional por entrada). Los fixtures sintéticos están en test_fede_day31_plan_review.py. No se consulta un calendario actual ni se modifica el presupuesto 2026.

## Validación

Ocho pruebas nuevas: integridad fuente, riesgo/frecuencia exactos, tercera entrada y suma entre sesiones, desconocidos, relevancia de noticia posterior, excepciones, relojes/alcance y no mutación. 21/21 pruebas focalizadas (8 nuevas, 8 Day24 y 5 errores recurrentes del journal). Se verificó el código candidato exacto en Windows. La regresión acumulada se registra en Issue #1. No se inspeccionó libreta o audio original; no hay cuenta autenticada, precio actual, rendimiento ni permiso de ejecución. No se recalcula porcentaje subjetivo de progreso.
