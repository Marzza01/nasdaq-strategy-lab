# Protocolo de ejecución secuencial y recuperación — Fede

Fecha: 2026-12-04

## Decisión operativa

Se trabaja un solo trader a la vez. La prioridad exclusiva es completar Fede (F01–F10), incluidas metodología, herramientas, indicadores, configuración, reglas de entrada/salida, gestión, riesgo, documentación e integración. Fabio queda en cola: sus archivos, investigación, pruebas y evidencia se conservan intactos, pero no se abren nuevas líneas de desarrollo hasta cerrar y validar Fede. El modelo mixto queda después de completar y congelar ambos traders.

## Concurrencia

- Máximo de tareas metodológicas activas: **1**.
- Tarea activa al adoptar este protocolo: **F01 — Completar Daily Bias**.
- F02 vuelve a estado `pending` (en cola); no se elimina ni modifica su evidencia.
- Siguiente tarea Fede: solo se activa cuando la actual se cierra o queda bloqueada con el motivo y el siguiente paso registrados.
- No se ejecutan tareas de Fabio ni del híbrido en paralelo con Fede.

## Cómo evitar que una cancelación pierda trabajo

La interfaz remota solo espera de forma síncrona hasta 3 segundos por llamada. Si un comando tarda más, puede continuar en segundo plano y devolver un PID; eso no debe confundirse con una cancelación. El procedimiento será:

1. Dividir cada objetivo en un entregable pequeño y verificable.
2. No lanzar suites completas ni análisis monolíticos si se pueden separar.
3. Si un proceso debe seguir en segundo plano, guardar su salida en un archivo y conservar el PID; consultar el estado antes de volver a lanzarlo.
4. Guardar los resultados parciales en archivos del repositorio, no solo en la salida de terminal o en el contexto del chat.
5. Después de cada entregable: ejecutar pruebas enfocadas, comprobar `git diff --check`, actualizar el checkpoint y crear un commit.
6. No iniciar el siguiente entregable hasta verificar que el anterior quedó guardado.
7. Si se interrumpe una sesión: revisar procesos activos, `git status`, último commit y checkpoint. Reanudar desde la última etapa incompleta; no repetir una operación que todavía esté ejecutándose.

## Checkpoint durable

- Estado legible: `reports/fede_serial_execution_checkpoint_2026-12-04.json`.
- Utilidad de escritura atómica: `methodology_checkpoint.py`.
- Consultar: `python methodology_checkpoint.py show`.
- Guardar un hito: `python methodology_checkpoint.py save --task F01 --stage "nombre_etapa" --status in_progress --note "resultado y siguiente paso" --artifact "ruta/al/artefacto" --commit "hash"`.
- La utilidad escribe primero un temporal y reemplaza el JSON de forma atómica; conserva un historial de hasta 200 hitos.

## Límites y honestidad operativa

Este protocolo reduce el impacto de interrupciones, pero no puede impedir que la plataforma, el equipo o la conexión cancelen una ejecución ni garantiza trabajo autónomo continuo cuando no hay una sesión activa. No se afirmará que una tarea sigue corriendo sin comprobar su PID/estado. No se declarará completa una metodología por tener código o pruebas técnicas: requiere evidencia original, reglas adjudicadas, integración y validación correspondiente.

## Punto de reanudación

- Trader: Fede.
- Tarea activa: F01 — Daily Bias.
- Último respaldo verificado antes de este protocolo: commit `062b42f`.
- Próximo trabajo: continuar F01 desde los artefactos existentes; resolver la fórmula Daily Bias de la versión definitiva 2026 sin importar reglas históricas 2024/2025 por inferencia. Mantener separados Daily Bias y el gate de alineación HTF 1H/4H/15m.

