# Fede — addendum de continuidad 03
**Corte:** 6 de diciembre de 2026
**Alcance:** exclusivamente Fede. Fabio y Mixta continúan pausados.

## 1. Endurecimiento adicional del comparador

Se conservó v2 y se creó una rama local independiente v3, sin modificar el repositorio original ni reemplazar v2. La v3 añade controles de integridad de barras:

- Rechaza relaciones OHLC imposibles: `high < low`, `high < open/close` o `low > open/close`.
- Rechaza volumen negativo en barras de 10 segundos, barras agregadas y fuente 1m.
- Rechaza `trade_count` negativo o fraccionario en la fuente de 10 segundos y en los agregados.
- Comprueba explícitamente que el dataframe agregado de 10s incluya sus columnas requeridas.

### Validación v3

- `python -W error -m unittest -v test_fede_b2026_10s_1m_source_reconciliation_v3.py`: **26/26 aprobadas**.
- `python -W error -m pytest -q -p no:asyncio test_fede_b2026_10s_1m_source_reconciliation_v3.py`: **26/26 aprobadas**.
- `python -W error -m py_compile` para el comparador y las pruebas: aprobado.
- `fede_comparator_hardening_v3.patch` se aplicó a una copia limpia de los archivos base del repositorio y la suite resultante pasó: **26/26**.

La v3 sigue siendo un endurecimiento de integridad del comparador, no una regla de trading ni evidencia de que el código del repositorio real haya sido actualizado.

## 2. Límites de datos

Se volvió a inspeccionar el contenedor de trabajo y no se encontraron los archivos `.parquet`, `.csv`, `.feather` ni `.arrow` necesarios. `pyarrow` tampoco está instalado. La Library consultada no devolvió los datasets originales.

Por tanto, no se ha ejecutado una reconciliación de mercado real, no se han calculado hashes de datasets originales y no se ha adjudicado ningún evento B-2026. Los resultados 26/26 son exclusivamente pruebas sintéticas.

## 3. Day 37 — duplicación segura de Descript

Se volvió a consultar el proyecto original de Descript. La única composición sigue siendo `Day 37 - Original audio` (28:28.1), con `Day 37 original audio.m4a`.

Se pidió a Agent Underlord crear una copia completa del proyecto sin tocar el original. El agente informó que no puede crear un proyecto duplicado desde ese flujo; solo puede duplicar una composición dentro del proyecto existente. Se detuvo sin cambios: `project_changed=false`, `media_seconds_used=0`. El proyecto y la composición originales permanecen intactos.

No se usó la alternativa de duplicar solo la composición porque comparte la biblioteca multimedia del proyecto y no equivale a la copia completa requerida. Para continuar con una re-transcripción española segura, la copia completa debe crearse desde la vista Home/Drive de Descript; luego se podrá trabajar sobre esa copia.

El SRT actual sigue en inglés y con errores ASR. Las anclas temporales identifican pasajes que necesitan cotejo, pero no se certificaron términos dudosos ni se promovieron reglas nuevas.

## 4. Day 15 / 17 / 19

Se volvió a buscar en el Drive conectado de Descript y no aparecieron proyectos, audios ni videos coincidentes. La búsqueda web confirmó metadatos de los videos oficiales, pero no devolvió transcripciones completas verificables. Se mantienen pendientes las fuentes habladas primarias:

- Day 15 — `pYtvoK5y_Uk` — Risk Management.
- Day 17 — `nDY8aNVU0mA` — Where to Place Your Stop Loss and Take Profit.
- Day 19 — `-FO1uJdtWPU` — Calculate Risk and Entry Types.

No se sustituyen por resúmenes de terceros.

## 5. Estado del proyecto sin cambios de adjudicación

- Variantes reconciliadas: 11/11.
- Contextos HTF reconstruidos: 6/6.
- Controles visuales anteriores: 48/48.
- Eventos B-2026 adjudicados: 0/6.
- Campos manuales adjudicados del 25-sep: 0/35.
- Señales y trades de backtest: 0.
- P&L validado: ninguno; trading real deshabilitado.
- Suite completa del repositorio: diez fallos conocidos pendientes de diagnóstico cuando se recupere el entorno original.

## 6. Próximos pasos

1. Recuperar/duplicar el proyecto Day 37 desde Descript Home/Drive y re-transcribir en Spanish sobre la copia.
2. Recuperar las transcripciones oficiales Day 15, 17 y 19.
3. Recuperar los dos Parquet originales y repetir reconciliación real con v3.
4. Recuperar el paquete original de 35 campos y adjudicar manualmente los seis eventos.
5. Recuperar el host/repositorio original para auditar detectores, integrar únicamente tras revisión y diagnosticar los diez fallos conocidos.

**Guardrail:** no marcar `VERIFIED`, no generar trades de backtest y no pasar a Fabio hasta cumplir los criterios de fuente, precisión, implementación y validación.
