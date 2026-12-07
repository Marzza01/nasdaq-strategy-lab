# Fede — checkpoint de continuidad
**Fecha:** 6 de diciembre de 2026

## Prioridad activa
Continuar exclusivamente con Fede. No avanzar Fabio ni modelo mixto hasta completar las herramientas y metodologías de Fede. Mantener separadas las fuentes históricas de 2025 y la estrategia definitiva 2026.

## Avances nuevos de esta sesión
- Se revisó el catálogo secundario del Bootcamp: 50 lecciones y 19.5 horas.
- Se confirmaron los IDs de miniatura de Day 15 (`pYtvoK5y_Uk`), Day 17 (`nDY8aNVU0mA`) y Day 19 (`-FO1uJdtWPU`), junto con títulos y duraciones. Las páginas no entregan sus transcripciones: el campo “Full Transcript” solo contiene texto promocional.
- Se confirmó que el Drive de Descript disponible contiene tres audios: estrategia definitiva 2026, Day 22 y Day 37. Day 15/17/19 no están en ese Drive.
- Reexportación directa de las tres transcripciones: estrategia 2026 y Day 22 salen en español; Day 37 sale en inglés con errores ASR/idioma. Day 37 queda `ASR_REVIEW_REQUIRED`; no usar su texto como literal ni automatizar términos dudosos.
- Se confirmó el video oficial de Day 37 en YouTube: `nc1xNRpbQqk`, Fede Esses, publicado el 25-mar-2025. La página confirma identidad, pero no expone subtítulos en la lectura disponible.
- Se intentó recuperación no destructiva con Agent Underlord. No pudo escuchar el audio ni generar una transcripción española; no creó una composición nueva ni alteró la composición original. `get_project` confirmó que la lista de archivos/composiciones sigue igual.
- La documentación oficial de Descript confirma el flujo: menú del archivo → Re-transcribe → elegir Spanish en vez de Auto. Para preservar la transcripción actual, debe hacerse sobre una copia del archivo/proyecto.
- Se buscaron Day 38, 41, 42, 44, 45 y 47 en Descript; no aparecieron medios/proyectos coincidentes.
- Regresión local del comparador: **14/14 pruebas aprobadas** con `-W error`; `py_compile` también aprobado. No se encontraron los Parquet/CSV reales en el contenedor, así que no hubo reconciliación real.
- Nueva búsqueda conectada de GitHub: solo aparece `entukio/Nasdaq_trading_strategy_lab` como resultado homónimo, sin permiso de escritura; la lista de repositorios propios sigue sin proyecto Fede/Nasdaq.
- Se volvió a cotejar el tramo de riesgo 2026: 0.5%–0.7% por trade, una operación por día o una por sesión si opera ambas, TP o SL y fin de sesión, y BE al primer swing intermedio que no sea objetivo; la posición exacta del nuevo SL sigue sin cuantificar.
- Se creó una matriz maestra que separa fuente, precisión de regla e implementación para los componentes 2026, Day 22/37 históricos, fuentes de riesgo pendientes y bloqueos técnicos.
- Se preparó un mapa de las 50 lecciones con estado de recuperación y prioridades.
- Revisión estática del comparador HFD 10s vs MultiAlphas 1m: se corrigió la ruta de salida de `reports`, los límites inclusivos de las ventanas de foco y el rechazo explícito de timestamps nulos.
- Pruebas sintéticas del comparador: **14/14 aprobadas**, con warnings tratados como errores. Compilación sintáctica de ambos archivos Python aprobada.

## Estado de evidencia B-2026
- 11/11 variantes reconciliadas.
- 6/6 contextos HTF reconstruidos.
- 48/48 controles de revisión visual anteriores aprobados.
- 0/6 eventos adjudicados.
- 0/35 campos manuales adjudicados para el evento 25-sep.
- 0 señales y 0 operaciones de backtest.
- Ningún P&L validado; trading real deshabilitado.

## Bloqueos verificados
- Los Parquet/CSV originales no están en la Library consultada.
- `DESKTOP-VA9BGV3` (host conocido del repositorio) está offline.
- `DESKTOP-NE02F0F` está online, pero no se ha asumido que contenga el proyecto ni se ha usado como sustituto.
- La cuenta GitHub conectada no muestra un repositorio `nasdaq-strategy-lab`. Se encontró `entukio/Nasdaq_trading_strategy_lab`, que pertenece a otro propietario y solo ofrece permiso de lectura; no usarlo como repositorio del usuario.
- Las transcripciones primarias de Day 15, Day 17 y Day 19 siguen pendientes.
- Los diez fallos conocidos de la suite completa del repositorio siguen pendientes de diagnóstico cuando se recupere el entorno original.

## Próximos pasos
1. Re-transcribir Day 37 en una copia del medio/proyecto, seleccionando Spanish y añadiendo el glosario técnico; luego cotejar el resultado contra el audio.
2. Recuperar audios/transcripciones primarias de Day 15, Day 17 y Day 19.
3. Cuando el host original vuelva a estar disponible, ejecutar el comparador corregido contra ambos Parquet reales y guardar hashes, cobertura, diferencias y ventanas.
4. Resolver el evento 25-sep sin completar campos por inferencia: POI HTF, secuencia de apertura, modelo M1/M2/M3, IFVG y elegibilidad temporal del sweep.
5. Continuar con los otros cinco eventos y sus 35 campos por evento.
6. Diagnosticar los diez fallos de la suite completa.
7. Revisar las lecciones restantes del catálogo, empezando por Day 38, Day 41/42/44/45 y Day 47, sin inferir reglas desde los títulos.

## Guardrails
- No mezclar Day 22/37 de 2025 con la estrategia definitiva 2026.
- No promover material de CourseHive/Scribd a fuente primaria.
- No inferir reglas de títulos, ejemplos o datos de mercado.
- No crear señales, backtests ni ejecución real antes de la adjudicación documentada.
- No modificar repositorios, crear commits, publicar o desplegar sin acceso correcto y autorización.
