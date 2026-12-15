# Fede — anexo geométrico de recorrido al expediente M1 (Section 563)

Fecha: 2026-12-14. Alcance local; comparador de ingeniería, no regla de fuente ni autorización operativa.

## Necesidad y diseño

El módulo existente de objetivos M1 liga una declaración de nivel final, objetivo intermedio y TP ajustado a una escalera causal y al plan de riesgo. El nuevo módulo `fede_m1_objective_path_attachment.py` reutiliza esa declaración y los comparadores de recorrido de Section 562 sin cambiar el contrato de M1, sus resultados históricos, la base de datos SQLite o el journal.

| Recorrido | Ancla | Destino |
|---|---|---|
| close_to_reference | Último cierre observado al corte | Nivel final declarado |
| entry_to_reference | Referencia de entrada del plan | Nivel final declarado |
| entry_to_declared_tp | Referencia de entrada del plan | TP exacto, incluido offset direccional |
| entry_to_intermediate | Referencia de entrada del plan | Nivel intermedio si existe; null si no existe |

Se reconstruye exactamente el prefijo de minutos a partir de los registros de 30s ya ligados por el observador, a su corte nominal. Los relojes, hashes de observador, declaración, plan y prefijo se conservan. Una declaración HTF no implica que el inventario FVG incorpore historia HTF externa. Las cinco cadencias 1/2/3/5/15m usan el mismo prefijo; menos de tres barras completas se representa como cobertura insuficiente. Se distingue solapamiento de intervalo, contacto de rango y umbral lejano; no se confirma negociación al tick exacto, claridad de la zona, obstáculo ni FVG único obligatorio. Los recorridos no se confunden con precios de fill o resultado futuro.

## Uso y persistencia

`review(objective_binding_sha256=..., output=..., prefix_rows=..., record_id=..., context_packet=..., plan=..., selection=..., htf_history=...)` reproduce primero la declaración de riesgo/objetivo mediante la función original. Rechaza identidad o prefijo distinto y devuelve un anexo independiente con SHA-256.

`from_store(store=..., row_hash=...)` acepta únicamente un registro persistido de tipo objective_risk. Bajo la transacción existente verifica el historial y recupera el evento padre exacto, usando solo el prefijo hasta su secuencia. No crea una nueva clase de evidencia ni muta el historial. `export(store=..., row_hash=..., destination=...)` escribe un nuevo JSON canónico y rechaza sobrescribir un archivo existente.

La revisión de un registro requiere un ObserverStore y M1EvidenceStore previamente abiertos y verificados. No se amplía el contrato de las posiciones ni se migra el esquema. La copia de seguridad existente reproduce los datos originales; el anexo se vuelve a derivar con el mismo hash.

## Aceptación focalizada

Código probado: 17c94cd17202de01ff066a7295e6b7b134092007. Cinco pruebas sintéticas nuevas, 5/5, 16.981s, exit 0 en Windows: declaración y resultado previo invariantes; anclas de cierre/entrada y TP offset diferenciados; referencia invariante al modificar offset; rechazo de hash, selección y prefijo alterados; guardado SQLite real, export exclusivo y reproducción idéntica tras backup/restore. El anexo no se inserta en la DB.

Se conserva categoría 11/12/13 PARTIAL: no se verifica selector de objetivos u obstáculos, trigger, equivalencia de variantes históricas con 2026, autorización de entrada ni fuente de datos externa. No es integración automática en M2/M3, GUI ni backtest.
