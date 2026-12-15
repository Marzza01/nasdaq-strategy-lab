# Section 573 — revisión conjunta de recorridos de objetivos
Fecha: 2026-12-14. Alcance diagnóstico local; no se cambia el contrato de sesión original.

El módulo fede_august_session_objective_paths.py deriva los anexos M1/M2/M3 desde las revisiones exactas seleccionadas por la solicitud de sesión. Para M1 usa exclusivamente la declaración económica integrada en el expediente seleccionado, junto con su ancla y prefijo de observador, no una fila de riesgo parecida. M2/M3 usan la solicitud económica exacta de su expediente. Las filas se reproducen bajo las transacciones existentes; se comparan corte, revisión padre, digest de anexo, identidad y guardas de no ejecución. Se repite la revisión de sesión al terminar para detectar cambios de selección. Las transacciones independientes no constituyen snapshot atómico entre bases.

Ausencia de expediente y ausencia de declaración de objetivo se muestran por separado; no implican ausencia de oportunidad. Se conservan bloqueos de cada caso, presupuesto y conflictos de mercado de la sesión. Los conteos no se consideran comparables automáticamente entre modelos, dadas sus diferencias de inventario y cadencia (M3 conserva 30s cuando existe). No se certifica selección, calidad, elegibilidad ni rendimiento.

El panel nativo añade Recorridos FVG y Exportar recorridos. La exportación exige diagnóstico previo y reproducción exacta de solicitud, sesión y resultado; cambios invalidan la revisión. El archivo no puede sobrescribirse. Revalidar limpia el diagnóstico. No cambia el formato del resumen ni el export anterior; tampoco esquema SQLite, reglas fuente, ni datos de usuario.

Candidato funcional y prueba gráfica: 12c4dbc3e3990920943e6ff6dbbead6f2278efcc. La aceptación debe comprobarse antes de promover la rama de integración. Los tres bloqueos formales conservan su estado; no implica acceso a datos originales ni validación económica.
