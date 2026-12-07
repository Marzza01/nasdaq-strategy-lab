# Fede — Continuity Addendum 11

**Corte:** 6 de diciembre de 2026 (UTC)  
**Alcance:** exclusivamente Fede. Fabio y el modelo híbrido siguen pausados.

## 1. Revalidación oficial de Day 15/17/19

| Lección | Título oficial | Fecha | ID | Estado |
|---|---|---:|---|---|
| Day 15 | Risk Management | 03-mar-2025 | `pYtvoK5y_Uk` | `OFFICIAL_METADATA_CONFIRMED; TRANSCRIPT_NOT_RECOVERED` |
| Day 17 | Where to Place Your Stop Loss and Take Profit | 05-mar-2025 | `nDY8aNVU0mA` | `OFFICIAL_METADATA_CONFIRMED; TRANSCRIPT_NOT_RECOVERED` |
| Day 19 | Calculate Risk and Entry Types | 07-mar-2025 | `-FO1uJdtWPU` | `OFFICIAL_METADATA_CONFIRMED; TRANSCRIPT_NOT_RECOVERED` |

Las páginas oficiales confirman título, autor/canal, fecha y descripción, pero no proporcionan el contenido hablado en el resultado público. La búsqueda de transcripciones por título/ID no recuperó una fuente primaria utilizable. La búsqueda del Drive de Descript devolvió cero resultados para estas tres lecciones.

**Control contra contaminación:** apareció una coincidencia `Boot Camp Day 15: Identifying problems`, pero es de otro creador/canal; queda excluida y no debe confundirse con `Risk Management | Esses Bootcamp Day 15`.

No se importan reglas de cálculo de contratos, base de equity, tipo de orden, SL/TP, buffers o riesgo escalonado desde material secundario.

## 2. Nueva fuente oficial IFVG: tres tipos de entrada

Se identificó el video oficial `The 3 Types of IFVG Entries Strategy`, publicado el 10-abr-2024: https://www.youtube.com/watch?v=g_2-xiQZVOs. Estado `OFFICIAL_VIDEO_METADATA_CONFIRMED; CONTENT_REVIEW_PENDING`. La página confirma la clase y su tema, no los nombres ni la lógica de las variantes.

El perfil editorial MarketFramework afirma que Fede enseñó tres tipos de entrada en 2024 y posteriormente volvió a explicar dos como las más eficaces en 2025. Como no es una fuente avalada por Fede, esa afirmación queda `EDITORIAL_LEAD`; no identifica las variantes ni las confirma. El ID del explicador oficial 2025 citado permanece sin resolver.

## 3. Reconciliación del corpus IFVG

El canal oficial muestra una playlist `Estrategia IFVG - ICT x SMC` de 27 videos, separada del Bootcamp de 50 lecciones. Su ID público y el listado de los 27 videos no se recuperaron. La nueva clase del 10-abr-2024 se añade a la cola de revisión cronológica, sin declarar revisada la playlist.

## 4. Corrección de consistencia: horario Asia

Se encontró y corrigió una contradicción en la tabla inicial de `MASTER_AUDIT.md`, que presentaba Asia 08:00–09:30 ET como una ventana validada. La transcripción 2026 omite AM/PM; `20:00–21:30 ET` es plausible, pero no está confirmada.

Se sincronizaron `MASTER_AUDIT.md`, `Fede_Risk_Management_2026_Audit.md`, `Fede_B2026_20260925_1m_0931_candidate_review_2026-12-05.md`, `Fede_Day22_Historical_Methodology_Inventory_2026-12-06.md` y `Fede_Methodology_Source_Reconciliation_2026-12-05.md`. La lógica de código ya estaba correcta: Asia permanece `UNRESOLVED` y devuelve `ASIA_WINDOW_UNRESOLVED`; no se modificó el código.

## 5. Regresión local reproducida

Desde la extracción limpia del paquete v13:

- `python -W error -m unittest discover -v`: **151/151**.
- `python -W error -m pytest -q -p no:asyncio`: **151/151**.
- `python -W error -m py_compile` para los cuatro módulos y sus suites: aprobado.
- La suite específica de Strategy Guard: **29/29** en unittest y pytest, incluidos los bloqueos de Asia tanto a las 08:00 como a las 20:00 ET.

Son pruebas sintéticas locales. No representan integración en el repositorio original ni validación de mercado.

## 6. Estado y límites

- Day 15/17/19: metadata oficial revalidada; transcripciones primarias pendientes.
- IFVG 3 Types (10-abr-2024): fuente oficial identificada; contenido pendiente.
- Playlist IFVG: 27 videos; ID/listado completo pendiente.
- Asia: `AM_PM_UNRESOLVED`; guardrail fail-closed.
- B-2026: 0/6 eventos adjudicados; 0/35 campos manuales del 25-sep.
- Parquet originales: no recuperados; reconciliación real no ejecutada.
- Repositorio original: inaccesible; ninguna integración o publicación de Issue.
- Trading real: deshabilitado; P&L no validado.
- No se usó Desktop Commander Remote.

## 7. Próximos pasos

1. Recuperar captions/transcripciones primarias de Day 15/17/19 y revisar el idioma/timecodes antes de usar cualquier regla.
2. Transcribir el video oficial de IFVG de tres tipos y mapear cada variante sin mezclarlas con el modelo 2026.
3. Recuperar los dos videos oficiales de sesión Asia y confirmar AM/PM mediante audio o imagen del gráfico.
4. Obtener el listado completo de la playlist IFVG de 27 videos.
5. Continuar con Day 38/41/42/45/47, datos originales y acceso al repositorio correcto.

**Estado:** `RESEARCH_CONTINUES; PRIMARY_TRANSCRIPTS_PENDING; ASIA_FAIL_CLOSED; LOCAL_REGRESSION_151_PASS; NOT_COMPLETE`.
