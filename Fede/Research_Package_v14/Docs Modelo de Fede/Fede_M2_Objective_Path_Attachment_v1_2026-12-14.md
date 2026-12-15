# Fede — anexo geométrico de recorrido al expediente M2 (Section 565)

Fecha: 2026-12-14. Alcance local; geometría de ingeniería, sin promoción de reglas fuente.

## Necesidad y diseño

El expediente M2 (`fede_m2_dossier417.py`) contiene una secuencia explícita de expansión, retroceso, POI 5m, trigger 1m y objetivos final/intermedio; el módulo económico 418 liga estos objetivos al precio de entrada y al TP con offset direccional. El nuevo módulo `fede_m2_objective_path_attachment.py` reproduce el expediente completo mediante su replay original y reutiliza la geometría de Section 562, sin modificar ninguno de los módulos originales.

El anexo distingue cuatro recorridos: cierre a nivel final, entrada declarada a nivel final, entrada a TP ajustado, entrada a intermedio. Usa el prefijo exacto hasta el corte del expediente, 1/2/3/5/15m y ticks de cuarto de punto. Si el objetivo no está por delante del ancla se devuelve estado explícito sin trayectoria; menos de tres barras completas implica inventario no disponible.

La pertenencia de FVG por formación temporal (después de expansión / después de disponibilidad POI) se conserva en `sequence_formation_comparisons`, separada de las intersecciones espaciales de precio. Los bloqueos manuales, geométricos y económicos originales se preservan, sin eliminarlos por un resultado de conteo. No se infiere que una zona sea obstáculo confirmado, ni que el contacto de rango demuestre una transacción al tick exacto.

## Identidad y almacenamiento

`review(request=..., economic_binding_sha256=..., request_sha256=...)` requiere un expediente M2 con economía declarada y hashes exactos de la solicitud completa y economía. Reproduce la secuencia, POI, trigger, objetivos y plan, verifica prefijo, reloj y vínculo económico. La identidad de mercado y los hashes de revisión de volumen/contrato se conservan si existen; no se autentican proveedor, contrato o recepción. El anexo no amplía el historial externo por implicación.

`from_store(store=..., row_hash=...)` exige M2Store, verifica sus filas mediante el replay original bajo transacción, selecciona la revisión exacta y rechaza registros sin economía. `export(store=..., row_hash=..., destination=...)` produce un JSON canónico independiente y rechaza sobrescritura. No hay migración SQLite, nuevo tipo de registro ni actualización de la decisión original.

## Aceptación focalizada

Candidato exacto 843855815ccc9c7e46a11b3ea12883f32e2664f2. Pruebas Windows en checkout temporal:
- 5 nuevos métodos; 17/17 en ejecución focalizada (1.336s, exit 0), incluyendo 3 pruebas M2 POI y 9 del comparador de recorrido.
- Se comprueba invariancia del resultado previo, separación de offset y anclas, rechazo de hashes/solicitud alterados y ausencia de economía, vinculación opcional de volumen y contrato declarados, rechazo de volumen inválido, exportación exclusiva y reproducción idéntica tras backup/restore.

No se añade regla 2026, selector de recorrido, autenticación ni backtest. Categorías 11/12/14 permanecen PARTIAL. M3 pendiente de su anexo propio, con temporalidad nativa 30s preservada. No hay integración GUI.
