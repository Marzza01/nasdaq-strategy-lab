# Fede — addendum de continuidad 04
**Corte:** 6 de diciembre de 2026  
**Alcance:** exclusivamente Fede. Fabio y el modelo mixto continúan pausados.

## 1. Nuevo bloque: contrato técnico de riesgo 2026

Se convirtió la auditoría documental de gestión de riesgo 2026 en un contrato técnico de guardrails. La especificación mantiene la separación entre reglas expresas, decisiones que requieren confirmación y propuestas de ingeniería.

### Reglas 2026 que ya se pueden proteger en código
- Riesgo configurado dentro del rango fuente de 0.5%–0.7% por trade; el código no elige automáticamente el valor dentro del rango.
- Un presupuesto por combinación de fecha y sesión.
- Como máximo una operación/variable por sesión.
- Asia y NY AM se mantienen como sesiones independientes si se operan ambas.
- Tras registrar TP o SL, la sesión queda cerrada y no se permite otra variable.
- Se requiere objetivo claro y una confirmación manual de que las condiciones generales del día son buenas.
- El primer swing intermedio que no sea el objetivo final genera una revisión manual de BE; no se mueve automáticamente el stop.

### Límites respetados
No se calcula tamaño de posición, no se escoge el porcentaje del rango, no se genera SL/TP, no se fija RR, no se decide M1/M2/M3 y no se envían órdenes. La base monetaria, point/tick value, costes, slippage, ubicación universal del SL y destino exacto del BE siguen sin estar definidos por la fuente 2026. Day 15/17/19 siguen pendientes de transcripción primaria.

## 2. Implementación local y pruebas

Archivos creados:
- `Fede_2026_Risk_Execution_Contract_v1.md`
- `fede_2026_risk_guard.py`
- `test_fede_2026_risk_guard.py`

Resultados:
- `python -W error -m unittest -v test_fede_2026_risk_guard.py`: **26/26 aprobadas**.
- `python -W error -m pytest -q -p no:asyncio test_fede_2026_risk_guard.py`: **26/26 aprobadas**.
- `python -W error -m py_compile fede_2026_risk_guard.py test_fede_2026_risk_guard.py`: aprobado.
- La suite se ejecutó también desde una copia temporal limpia del paquete: **26/26 aprobadas**.
- Regresión conjunta del comparador v3 + guardrail de riesgo: **52/52 con unittest**, **52/52 con pytest** y `py_compile` aprobado para los cuatro archivos.

Estas pruebas validan únicamente el guardrail local con entradas sintéticas. No demuestran que el repositorio original esté actualizado ni que la estrategia tenga rendimiento estadístico.

## 3. Actualización del estado general

- Comparador de datos local v3: 26/26 pruebas sintéticas aprobadas; integración y datos reales pendientes.
- Guardrail de riesgo/sesión 2026: 26/26 pruebas locales aprobadas; integración pendiente.
- Day 37: audio original intacto; SRT inglés con errores ASR; copia completa debe crearse desde Descript Home/Drive.
- Day 15/17/19: fuentes primarias de audio/transcripción todavía no recuperadas.
- Reconciliación HFD 10s vs MultiAlphas 1m: bloqueada por ausencia de Parquet originales.
- Cohorte B-2026: 0/6 eventos adjudicados; 0/35 campos manuales del evento 25-sep.
- Señales y trades de backtest: 0; P&L validado: ninguno; trading real deshabilitado.
- Repositorio: el homónimo público localizado pertenece a otro propietario y es de solo lectura; no se creó Issue ni commit en un repositorio ajeno.
- Desktop Commander Remote: no utilizado.

## 4. Próximas acciones
1. Recuperar el repositorio original y comparar el guardrail con los módulos existentes antes de integrar.
2. Recuperar Day 15/17/19 para completar la especificación histórica de riesgo, SL/TP y entradas.
3. Resolver base de riesgo, fórmula de contratos, tick/point value, costes y destino exacto de BE con fuente primaria y configuración del instrumento.
4. Recuperar Parquet originales y ejecutar reconciliación real HFD/MultiAlphas.
5. Recuperar el paquete manual de 35 campos y adjudicar los seis eventos.
6. Diagnosticar los diez fallos conocidos de la suite completa del repositorio cuando el host original esté disponible.

**Guardrail de cierre:** el contrato local se considera `TESTED_LOCALLY`, no `VERIFIED`. No se integra ni se activa para trading real sin revisar el repositorio y cerrar las lagunas de especificación.
