# [FEDE] Auditoria maestra del modelo y sus herramientas

Borrador local para seguimiento. Base verificada: `9da7676` (2026-12-05). Solo Fede; Fabio y el modelo mixto quedan fuera. Este indice no reemplaza el registro en `reports/methodology_task_tracker_2026-12-03.json`: solo F01 sigue activo. No contabilizar candidatos, reconstrucciones ni pruebas de software como operaciones originales.

Estados por elemento: VERIFIED requiere fuente, implementacion y prueba de lo que se afirma; DOCUMENTED identifica evidencia sin demostrar implementacion completa; PENDING requiere contraste; MISSING requiere constatar una ausencia necesaria. Para herramientas, separar el uso historico por Fede, las recomendaciones y las alternativas. No trasladar reglas de 2025 a 2026 sin evidencia.

| Frente | Base verificable | Pendiente antes del cierre |
| --- | --- | --- |
| Metodologias y variantes | DOCUMENTED: M1/M2/M3 pueden coexistir, sin autorizar operaciones acumuladas. Ver `FEDE_F01_07_SCENARIO_PRECEDENCE_REFINEMENT_2026-12-05.md`. | Resolver elegibilidad de M3, prioridad de POI y excepciones sin generalizar ejemplos. |
| Indicadores, herramientas y componentes | DOCUMENTED: inventario historico con 50 lecciones indexadas en `FEDE_TOOL_SOURCE_INVENTORY_2026-12-03.md`. | Separar los ajustes y herramientas personales de 2026 de los de 2025 y distinguir componentes propietarios de sus sustitutos locales. |
| Estructura y liquidez | PENDING: evidencia de swings protegidos y candidatos en `FEDE_PROTECTED_SWING_SOURCE_PROTOCOL_2026-12-04.md` y `FEDE_B2026_STRUCTURE_SEMANTIC_REVIEW_2026-12-03.md`. | Definir criterios de swing interno/externo y distincion BOS/MSS sin inventar umbrales. |
| Temporalidades y relaciones | DOCUMENTED: contexto 1H/4H/15m antes de ejecutar en 1m; el ejemplo M3 de 30s impide tratar 1m como requisito universal. Ver `FEDE_DEFINITIVE_2026_DAILY_BIAS_COVERAGE_AUDIT_2026-12-05.md` y refinamiento F01-07. | No hay formula universal de Daily Bias ni desempate general entre temporalidades. |
| Entradas, salidas, invalidacion y abstencion | DOCUMENTED: controles de frecuencia y abstencion en F01-07. | Validar secuencia, seleccion de POI, invalidacion por cuerpo/mecha y salidas contra fuente original. |
| Gestion de riesgo | DOCUMENTED (parcial): la diapositiva de 20:31 del material 2026 registra 0.5%-0.7% por operacion, parar despues de TP/SL, una por dia o una por sesion si se operan ambas. Ver FEDE_DEFINITIVE_2026_MODEL3_PRIMARY_VISUAL_REVIEW_2026-12-05.md y cotejo ASR en FEDE_DEFINITIVE_2026_DESCRIPT_CROSSCHECK_2026-12-05.md. | No es una recomendacion ni una validacion del software. Verificar tamanos, stop, objetivos, break-even y diferencias por escenario. |
| Herramientas locales de reproduccion | DOCUMENTED: cronologia reconstruida en `FEDE_B2026_TEN_SECOND_PROVENANCE_RECONCILIATION_2026-12-05.md` y controles asociados. | El 14 de octubre queda irresoluto dentro de una vela de 10s. El importador concilia la muestra del 9 de noviembre; la prueba test_hfd_fede_chronology_handoff.py preserva el orden de filas empatadas. Faltan ticks fechados o replay original. |
| Auditoria de implementacion | PENDING: hay inventario, registro y pruebas focalizadas; seis casos sin replay original cotejado. | Vincular cada elemento a fuente, ruta, prueba y criterio; marcar MISSING solo tras comprobarlo. No empezar backtesting antes de validar. |

Siguiente bloque: continuar F01; consolidar sus preguntas abiertas con evidencia ya disponible. El Issue remoto no se ha publicado.
