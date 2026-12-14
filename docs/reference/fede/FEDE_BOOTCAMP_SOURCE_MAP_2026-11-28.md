# Fede Esses — mapa de fuentes y lecciones prioritarias
Fecha de revisión: 2026-11-28

## Propósito
Crear una lista verificable de fuentes para reconstruir el modelo B. Separar lo que está confirmado por el canal/curso del propio Fede, lo que solo aparece en índices de terceros y lo que son resúmenes no oficiales. No convertir títulos, publicidad o testimonios en reglas de trading.

## 1. Fuentes primarias localizadas

| Material | Evidencia pública | Uso en la investigación |
|---|---|---|
| Canal oficial Fede Esses | https://www.youtube.com/channel/UCHy4HPyx9VoLHNWGlCKj0Xw | Fuente principal de videos, directos, explicaciones y actualizaciones. El canal se presenta como una capacitación gratuita de 50 videos. |
| Playlist oficial Esses Bootcamp | https://www.youtube.com/watch?v=CSPhJll-ovE&list=PL4hId-DTkHg50047_yeFJOvPK1rOCrSoR | Currículo base de 50 lecciones; revisar reglas en los videos, no solo en los títulos. |
| SMT — Día 26 | https://www.youtube.com/watch?v=l568b_-taTY | Video del canal Fede Esses, publicado 2025-03-14; 19:06. Fuente primaria para la definición, temporalidad y papel de SMT. |
| IFVG — Día 28 | https://www.youtube.com/watch?v=NTnjdu_rwWI | Video del canal Fede Esses, publicado 2025-03-16; 15:54. Transcripción de subtítulos obtenida y extracción de reglas con timestamps en `FEDE_IFVG_DAY28_EXTRACTION_2026-11-28.md`. |
| CISD — Día 34 | https://www.youtube.com/watch?v=9p50OI_ZkOQ | Video del canal Fede Esses, publicado 2025-03-22; 20:08. Fuente primaria para la definición y validación de CISD. |
| Estrategia definitiva 2026 | https://www.youtube.com/watch?v=IzV6U0RjU7k | Video del canal principal, publicado 2026-08-27; 22:26. Prioridad alta para detectar cambios respecto al Bootcamp 2025. |
| Canal de operativa Fede Esses Trades | https://www.youtube.com/@FedeEssesTrades | Canal secundario de videos de operativa; identificar ejemplos ganadores y perdedores. |
| Live Trading perdiendo -$12,109 | https://www.youtube.com/watch?v=isxYJ7e4XLc | Video del canal Fede Esses Trades, publicado 2025-12-12. Caso de estudio de pérdidas y gestión; el importe es parte del título del creador y no una cifra auditada. |
| Mítico Podcast #63 | https://podcasts.apple.com/es/podcast/63-fede-esses-joven-millonario-argentino-revela-su/id1569002289?i=1000792673826 | Entrevista de 1 h 46 min publicada 2026-10-02; útil para contexto de rutina, riesgo y escalado, no sustituye reglas de entrada. |

## 2. Mapa de las 50 lecciones
La página oficial de Bootcamp confirma 50 clases y cinco módulos, pero pide registro para abrirlas. Un índice público de CourseHive —plataforma que declara curar cursos gratuitos de YouTube y no ser una escuela oficial— muestra el título y duración de las 50 lecciones. El índice sirve para localizar videos; no constituye una transcripción.

Lecciones prioritarias para el sistema:

| Día | Lección listada | Qué debe verificarse en el video |
|---:|---|---|
| 6 | Horarios de mercado | Ventanas exactas y cuándo evita operar. |
| 8–9 | Reconocimiento de tendencias / Quiebre de estructuras | Definición de swings, estructura interna/externa y sesgo. |
| 12–13 | Liquidez / Tomas de liquidez | Niveles relevantes, sweep frente a breakout e inducement. |
| 15 | Gestión de riesgo | Riesgo por operación, límites diarios y condiciones de salida. |
| 16–17 | FVG / Stop loss y take profit | Construcción del FVG, invalidación y ubicación de SL/TP. |
| 22 | Daily Bias | Cómo deriva el sesgo y qué temporalidades utiliza. |
| 24 | Noticias | Qué eventos bloquean entradas y cuánto antes/después. |
| 26 | SMT | Relación entre instrumentos, pivotes, timeframe y carácter opcional/obligatorio. |
| 28 | Inverse Fair Value Gap | Definición exacta, cierre que invierte el FVG, vigencia y trigger. |
| 30 | Teoría de los cuartos | Uso real como contexto o filtro; no asumir que siempre es obligatorio. |
| 31–33 | Trading plan / Estructura interna y externa / Journal | Cómo convierte conceptos en reglas repetibles y cómo registra resultados. |
| 34 | CISD | Nivel que se rompe, cierre válido, invalidación y relación con IFVG. |
| 36 | Cómo hacer backtesting | Método de selección de sesiones, registro y evaluación. |
| 37 | Cuándo NO hacer Trading | Filtros de no-operación y excepciones. |
| 38 | Mi estrategia de por vida | Secuencia completa y cambios de criterio frente a lecciones anteriores. |
| 41 | Backtesting de mi estrategia (futuros) | Reglas aplicadas al instrumento que realmente opera y ejemplos históricos. |
| 42 | Ejecución en vivo de trade tomado ganancia | Caso ganador completo: contexto, entrada, SL, TP y gestión. |
| 45 | Ejecución en vivo de trade tomado pérdida + Weekly Recap | Caso perdedor y revisión semanal; fundamental para no estudiar solo ganadores. |
| 47 | Top-down análisis | Orden de temporalidades y cómo pasa de contexto a ejecución. |

## 3. Evidencia secundaria y límites

Se localizaron resúmenes de terceros en Scribd/Studocu sobre liquidez, SMT, IFVG y CISD. Describen una posible secuencia: sesgo 4H/1H → key level y sweep → CISD 5M → pullback → IFVG 1M/3M → SL detrás del sweep/estructura → objetivo en liquidez contraria. Algunos resúmenes mencionan RR mínimo 1:2, evitar lunch y SMT como confluencia opcional.

**No se consideran reglas confirmadas de Fede.** Los documentos aparecen subidos por terceros, no son transcripciones oficiales autenticadas y pueden contener interpretaciones o errores. Se usan únicamente como hipótesis para saber qué buscar en los videos originales.

## 4. Diferencias con el código B actual

El proxy B que ya fue evaluado no reproduce la secuencia completa anterior:
- No implementa sesgo top-down 4H/1H de forma fiel.
- No modela niveles HTF de liquidez, inducement ni sweep con la definición del autor.
- No implementa un CISD 5M verificado.
- No exige pullback y un IFVG 1M/3M específico en la secuencia confirmada.
- Usa stops/objetivos fijos de ingeniería, no el SL detrás del sweep ni el primer objetivo de liquidez opuesta.
- No reproduce las ventanas horarias y filtros de noticias confirmados en el material original.
- SMT se probó con dos definiciones candidatas; todavía no se ha confirmado la definición exacta de la lección oficial.

Por tanto, las pérdidas del proxy B en 132 sesiones no demuestran que la estrategia auténtica de Fede sea perdedora. Demuestran que las aproximaciones codificadas hasta ahora no superan la muestra y que hace falta fidelidad de reglas.

## 5. Plan de extracción y desarrollo
1. Extraer reglas de las lecciones 22, 26, 28, 30, 32 y 34 desde los videos originales; anotar timestamp, ejemplo y regla exacta.
2. Extraer reglas de gestión de 15, 17, 24 y 37; definir filtros de no-trade y riesgo antes de entradas.
3. Revisar 38 y 47 para reconstruir la secuencia final y el top-down completo.
4. Contrastar 41, 42 y 45 con la especificación; documentar tanto ganadores como pérdidas.
5. Crear una matriz de trazabilidad (regla → video/minuto → implementación → prueba unitaria → evidencia histórica).
6. Congelar la especificación fiel y probarla en un tramo cronológico reservado, sin ajustar parámetros sobre el holdout.

## Estado
- Canal, playlist, bootcamp y videos clave localizados.
- Títulos y duraciones de las 50 clases mapeados mediante índice secundario; no se ha obtenido una transcripción íntegra de las lecciones.
- La lección Día 28 ya cuenta con extracción de subtítulos, timestamps y matriz de diferencias frente al código; falta revisar otros videos clave.
- Las reglas mecánicas completas siguen pendientes de extracción primaria.
- No se ha iniciado registro privado, compra, broker ni ejecución real.
