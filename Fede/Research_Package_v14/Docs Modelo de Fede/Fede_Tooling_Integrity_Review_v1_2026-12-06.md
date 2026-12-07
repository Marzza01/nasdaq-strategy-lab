# Fede — revisión de integridad de herramientas locales v1
**Corte:** 6 de diciembre de 2026 (UTC)  

> **Nota de vigencia:** este archivo conserva el checkpoint histórico de 85/85 pruebas focalizadas. No es el conteo vigente del paquete consolidado. La regresión actual v8 es 151/151 (Risk Guard 35, Strategy Guard 29, adjudicación M1/M2/M3 52 y comparador HFD/MultiAlphas 35); consultar `MASTER_AUDIT.md` y `PROGRESS.md`.
**Alcance:** comparador HFD/MultiAlphas, guardrail de riesgo y validador manual M1/M2/M3. No equivale a auditoría del repositorio original.

## 1. Resultado de regresión

| Suite | Pruebas | Estado |
|---|---:|---|
| Comparador HFD 10s / MultiAlphas 1m v3 | 26 | PASS |
| Guardrail de riesgo v1 endurecido | 29 | PASS |
| Validador manual M1/M2/M3 v1 endurecido | 30 | PASS |
| **Total** | **85** | **PASS** |

Ejecuciones repetidas:
- `python -W error -m unittest ...`: 85/85.
- `python -m pytest -W error -p no:asyncio ...`: 85/85.
- `python -m py_compile ...`: aprobado.

## 2. Endurecimiento del validador de adjudicación
Se encontraron dos huecos de integridad en la validación de evidencia confirmada: se aceptaba cualquier texto no vacío como timestamp del gráfico, y no se comprobaba que el timecode final de la fuente primaria fuese posterior o igual al inicial.

Cambios locales:
1. Exigir timestamp de evidencia de gráfico ISO-8601 con zona horaria explícita.
2. Rechazar timecodes primarios cuyo `end` preceda a `start`.
3. Añadir pruebas negativas para timestamp inválido, timestamp sin zona horaria y rango de timecodes invertido.

El validador sigue verificando completitud documental; no clasifica velas ni eventos.

## 3. Endurecimiento del guardrail de riesgo
Cambios locales:
1. Rechazar `datetime` como `trading_date` para evitar claves con hora donde se espera una fecha de trading.
2. Validar el tipo de `SessionKey` y que `trade_id` no esté vacío antes de registrar un resultado.
3. Añadir pruebas para estos casos.

El guardrail sigue sin calcular contratos, elegir SL/TP, decidir M1/M2/M3 ni enviar órdenes.

## 4. Límites de validación
- Las pruebas usan fixtures sintéticos.
- No se ejecutaron contra los Parquet reales HFD/MultiAlphas.
- No se ejecutaron dentro del repositorio NASDAQ Strategy Lab original.
- No se diagnosticaron los diez fallos conocidos de la suite completa del repositorio.
- No se creó commit ni se modificó un repositorio remoto.

**Estado:** `LOCAL_TESTED_ONLY`; no promover a `VERIFIED` para producción.
