# Fede — Continuity Addendum 10

**Corte:** 6 de diciembre de 2026 (UTC)  
**Alcance:** exclusivamente Fede. Fabio y el modelo híbrido siguen pausados.

## 1. Ampliación confirmada del corpus oficial

La metadata pública del canal oficial `@FedeEsses` muestra aproximadamente 1.6K videos y dos playlists de formación/metodología que deben mantenerse separadas:

- `Esses Bootcamp | Curso De Trading Desde Cero`: 50 videos.
- `Estrategia IFVG - ICT x SMC`: 27 videos.

La playlist IFVG de 27 videos constituye un corpus adicional; no está cubierta por completo por el inventario de 50 lecciones del Bootcamp. No se ha recuperado el ID público de la playlist ni la lista completa de sus 27 elementos desde las rutas de búsqueda utilizadas. No inventar un enlace de playlist ni afirmar que se revisaron los 27 videos.

## 2. Fuentes oficiales IFVG adicionales identificadas

| Fuente oficial | Fecha metadata | ID | Estado |
|---|---:|---|---|
| La Mejor Estrategia Para Hacer Day Trading En 2024 - ICT x SMC | 27-dic-2023 | `rg6Pk9doyAU` | `PRIMARY_PUBLIC_METADATA; CONTENT_REVIEW_PENDING` |
| Secrets of My IFVG Strategy | 26-feb-2024 | `h5I5_FT42H8` | `PRIMARY_PUBLIC_METADATA; CONTENT_REVIEW_PENDING` |
| Inverse Fair Value Gap - Leaked Class #2 | 03-abr-2024 | `cMCl9lxQeEs` | `PRIMARY_PUBLIC_METADATA; CONTENT_REVIEW_PENDING` |
| Inverse Fair Value Gap — Esses Bootcamp Day 28 | 16-mar-2025 | `NTnjdu_rwWI` | `PRIMARY_PUBLIC_METADATA; CONTENT_REVIEW_PENDING` |

Estos videos deben revisarse en orden cronológico para reconstruir la evolución del IFVG sin mezclar reglas de 2023/2024 con las actualizaciones 2025 ni con la estrategia definitiva 2026.

## 3. Pista editorial sobre variantes IFVG — no es fuente primaria

El perfil editorial de MarketFramework (que declara no estar avalado por Fede) sostiene que Fede enseñó tres tipos de entrada IFVG en 2024 y que en 2025 volvió a explicar el tema concentrándose en dos que consideraba más eficaces. También menciona un explicador de 2025 titulado `¿Qué es un iFVG y cómo usarlo para mejorar tus entradas?`, con más de 63K vistas.

Estado: `EDITORIAL_LEAD; PRIMARY_VIDEO_ID_UNRESOLVED`. La búsqueda no permitió identificar con certeza el ID del explicador 2025. No inventarlo ni inferir cuáles son las tres variantes o las dos preferidas. La tarea es localizar las fuentes oficiales y comparar las variantes con Day 28 y la estrategia 2026.

## 4. Fuentes primarias de Asia — metadata revalidada

- `The Best Trading Strategy for the Asian Session`, 28-may-2026, `6gD2P6kXFsQ`.
- `Trading the Asian Session in Pursuit of the TP Live - Live Session 6`, 26-may-2026, `oDHku7ivJWM`.

Ambas son fuentes oficiales prioritarias para resolver el horario Asia. Sus páginas públicas confirman título, canal y fecha, pero no el horario exacto de la operación ni el contenido hablado. La transcripción primaria 2026 sigue diciendo 08:00–09:30 ET sin AM/PM. `20:00–21:30 ET` sigue siendo plausible, no confirmado. El guardrail permanece fail-closed para Asia.

Una compilación secundaria de Scribd/Studocu contiene horarios nocturnos genéricos para la sesión asiática (incluye 20:00–00:00 en una explicación de Forex). No identifica de forma fiable que ese sea el horario de ejecución de Fede en el modelo 2026; no resuelve la ambigüedad ni habilita el guardrail.

## 5. Ruta de transcripción explorada

Se identificó TranscriptYT como una ruta pública de transcripción de videos YouTube: declara extracción gratuita de unos pocos videos al día sin registro y ofrece transcripciones con timestamps; su transcripción por IA para videos sin captions tiene condiciones/planes distintos. La documentación API requiere clave para uso programático.

No se enviaron datos, no se creó cuenta, no se consumieron créditos ni se recuperó todavía una transcripción con esa herramienta. La vista web disponible permite leer documentación, pero no ejecutar el formulario interactivo de envío desde esta sesión. Por tanto, esto es `RECOVERY_PATH_IDENTIFIED`, no `TRANSCRIPT_RECOVERED`.

Descript continúa sin mostrar los videos Day 15/17/19, Day 28, ni los videos de Asia en el Drive conectado. La importación directa de URL YouTube a Descript ya había fallado porque no es un archivo multimedia directo. No repetir importaciones idénticas ni crear proyectos duplicados.

## 6. Decisiones de auditoría

- No se modifica el código del Strategy Guard ni los módulos M1/M2/M3.
- No se eleva ninguna variante IFVG histórica a `VERIFIED`.
- No se modifica la interpretación horaria Asia; continúa `AM_PM_UNRESOLVED` y bloqueada localmente.
- No se ejecutaron pruebas nuevas porque no hubo cambios de código. El último resultado reproducible del paquete v12 sigue siendo 151/151 unittest, 151/151 pytest (`-W error -p no:asyncio`) y `py_compile` aprobado.
- No se usó Desktop Commander Remote, no hubo commits ni publicación de la Issue.

## 7. Próxima secuencia

1. Recuperar captions/transcripción primaria de Day 15, Day 17 y Day 19; revisar primero si hay captions disponibles antes de pagar o importar audio.
2. Recuperar las transcripciones de `The Best Trading Strategy for the Asian Session` y `Live Session 6`; confirmar horario Asia con imagen de gráfico o declaración verbal inequívoca.
3. Revisar Day 28, `Secrets of My IFVG Strategy`, `Leaked Class #2` y el video de estrategia 2024 en orden cronológico.
4. Recuperar la lista completa de la playlist IFVG de 27 videos y mapear cada elemento a variante, ejemplo, backtest o actualización.
5. Identificar el ID del explicador IFVG 2025 mencionado por el perfil editorial.
6. Mantener Day 15/17/19, riesgo escalonado 0.5% + 0.5%, y riesgo primario 0.5%–0.7% como un conflicto no resuelto hasta revisar fuentes originales.

**Estado:** `RESEARCH_CONTINUES; IFVG_CORPUS_EXPANDED; PRIMARY_TRANSCRIPTS_STILL_PENDING; ASIA_FAIL_CLOSED`.
