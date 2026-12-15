# Fede — adjudicación de alcance IFVG, retesteo y precedencia (Section 624)

Fecha 2026-12-15. Base ecf34cec5f32d2a95430cecf27cdc5c96395a2a8. Evidencia de versiones separadas, sin cambio de regla ni ejecución.

## Evidencia por versión

| Contexto | Ancla | Observación | Límite |
|---|---|---|---|
| Marzo 2026 | [OwxnOGm6ZDE](https://www.youtube.com/watch?v=OwxnOGm6ZDE), 14:33–15:43, [Section623](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7749744324) | ASR describe falta de retroceso en operativa anterior, posibilidad de entrada IFVG y retesteo, ajuste de stop, variantes apertura/continuación/retroceso. | No adjudica si la posición inicial permanece abierta, identidad de oportunidad, máximo de adiciones, presupuesto, ni cronología exacta. |
| Agosto definitivo | IzV6U0RjU7k, transcripción archivada 11:51–13:28, 18:24–18:40, 20:05–20:30 | Fallback M1/M2/M3 según disponibilidad; oportunidad perdida no equivale a trade ejecutado. Una vez tomada una variante no buscar otra; un trade diario o uno por sesión si ambas. | No convierte missed en no_entry ni resuelve desempate/eligibilidad M3 después de missed. |
| Agosto definitivo | misma transcripción 14:48–15:28 | Ejemplo M3: posible adición de un contrato, stop más ajustado; objetivo en POI no alcanzado. | Ejemplo no equivale a regla universal de scale-in, tampoco demuestra que la adición sea un retest. |
| Agosto definitivo | 17:35–18:07; 19:30–19:46 | M2 con FVG único y IFVG 1m; gestión habitual por referencia intermedia; ejemplo M1 entra después de cierre de vela que invalida FVG. | Cierre en ese caso, sin definición universal de umbral cuerpo/mecha; stop exacto no adjudicado. |
| Octubre | [Section411](https://github.com/Marzza01/nasdaq-strategy-lab/commit/a3902be), 271–325s, 998–1150s | Confirmación adicional, nuevos contratos, stop protegido, no BE automático durante promedio. | Perfil octubre aislado; no transferir selector, presupuesto o restricciones a agosto. |

Fuente agosto reabierta por commit: FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md, blob 9d3556dde502d9cb3b207e7f4ec5afca4e184d75, líneas 95–158. Marzo: referencia a ASR Section623, no nueva escucha humana; octubre: commit fuente y código reabiertos. No nueva autenticación de audio/fills.

## Distinción necesaria para evitar doble conteo

| Caso | Decisión de auditoría |
|---|---|
| IFVG inicial tomado, posición aún abierta, retest posterior | Posible gestión/adición de misma posición si evidencia lo declara; no disparar nueva variante por defecto. Elegibilidad de adición agosto sin especificación completa. |
| IFVG inicial no ejecutado, retest posterior | Oportunidad no ejecutada; adjudicar si mismo setup todavía válido o nueva oportunidad; no equiparar automáticamente a M2/M3. |
| IFVG inicial cerrado por SL/TP, retest posterior en misma sesión | En perfil agosto, presupuesto de trade ya consumido; no tratar como nueva oportunidad ejecutable. Marzo/octubre no autorizan excepción en agosto. |
| Estado de fills, cierre o retest desconocido | Revisión manual; no inferir posición abierta/cerrada ni promover entrada. |

Estas son delimitaciones de auditoría, no reglas nuevas de selección atribuidas a Fede. Ningún retest se clasifica automáticamente como adición sin identidad de posición y evidencia causal.

## Cobertura existente y hueco real

- fede_2026_scenario_precedence.py (blob 0aa66a18bc094d9d68a369730ca06811e0ff8f12): gate de orden manual; distingue no_entry/missed/available/unresolved, trade tomado consume presupuesto; no genera señales.
- fede_2026_position_management_review.py (blob 3be867056671ec5cb5035503b9b09da1fad5b220): contabilidad declarada de una entrada completa, salidas parciales y stop opcional; no valida múltiples entradas. No presentar cobertura de adiciones agosto como implementada por este módulo.
- fede_october_management411.py (blob c61fa5bf3d97c5a4773c0a18a54609172fe79e6d): varias entradas declaradas con confirmaciones conocidas, FIFO, exposición conservadora, rechazo reentrada tras flat; una adición por confirmación y tighten-only son límites de ingeniería de octubre. No usar para certificar agosto.

Conclusión: no contradicción demostrada entre posibilidad de añadir contratos y una sola oportunidad por sesión; no equivalencia demostrada entre retest de marzo y adición M3 de agosto. Pregunta discriminante: ¿en agosto se permite la segunda entrada por retest si la inicial sigue abierta? ¿Si se perdió la inicial? ¿Qué confirmación, caducidad y presupuesto comparte? Pedir ejemplo original con ambos fills, stop, identidad de posición y hora, no cifras aisladas. No duplicar módulo octubre ni habilitar adiciones automáticamente.

## Gates

B-2026: se reduce ambigüedad conceptual de oportunidad vs gestión, pero reglas exactas IFVG, precedencia y cinta original M3 pendientes. VPR/BPR: sin evidencia nueva. Rendimiento: cero holdout certificado, no evaluar antes de congelar reglas. 27 checks, tres bloqueos abiertos; estimaciones 80/70/25 sin cambio. Sin código ni nuevas pruebas de software, compras, Desktop Commander, Descript o ejecución. Fabio/Hybrid pausados.
