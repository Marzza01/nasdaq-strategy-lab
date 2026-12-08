# Adjudicación de fuente IFVG — Day 28 histórico frente a estrategia definitiva 2026

**Fecha de revisión:** 7 de diciembre de 2026
**Estado:** HISTORICAL_BODY_CLOSE_ASR_SUPPORTED; HUMAN_VERIFICATION_PENDING; DEFINITIVE_2026_BODY_VS_WICK_UNRESOLVED.
**Decisión de seguridad:** mantener cerrado el gate de backtest B-2026.

## 1. Fuente definitiva 2026 revisada

- Source ID interno: `definitive_2026_strategy`.
- Composición Descript: `definitive_2026_strategy.f140.m4a`.
- Duración: 1,345.944671 s (22:25.94).
- Medio disponible en el proyecto: audio; no hay video ni pista de gráficos.
- Proyecto: [Descript — estrategia definitiva 2026](https://web.descript.com/7ed08016-2e15-4725-b320-2f77bd61776f).
- Se exportó la transcripción con timecodes y se revisaron los pasajes relevantes. La transcripción no fue corregida palabra por palabra contra audio.

### Pasajes relevantes

| Timecode | Evidencia | Qué permite afirmar |
|---|---|---|
| 14:32–14:50 | Explica la formación de FVG y la separación de mechas entre velas | Describe la formación del gap; no establece cómo se confirma su posterior inversión |
| 14:50–15:00 | Define IFVG como un FVG que el mercado invalida en lugar de respetarlo y que se utiliza como entrada | Confirma el concepto general de invalidación; no dice cuerpo o mecha |
| 15:30–15:40 | Ejemplo de IFVG | No especifica el umbral de cruce |
| 16:21–16:30 | Ejemplo adicional | No especifica el umbral de cruce |
| 17:35–17:40 | Ejemplo adicional | No especifica el umbral de cruce |
| 19:40–19:50 | En un ejemplo dice que entra cuando cierra esa vela | Es una instrucción contextual del ejemplo; no define que el cuerpo deba cerrar más allá del borde del FVG en todos los casos |

La revisión del proyecto confirma que la composición disponible es audio-only. La búsqueda de un video coincidente dentro del Drive conectado de Descript no devolvió un video. Por tanto, no existe evidencia visual disponible en esta fuente para medir el cruce de cuerpo/mecha sobre el gráfico.

## 2. Fuente histórica Day 28 — Bootcamp 2025

- Lección: Day 28 — Inverse Fair Value Gap.
- Video: [YouTube — Day 28 Inverse Fair Value Gap](https://www.youtube.com/watch?v=NTnjdu_rwWI).
- Captions: YouTube auto-caption en español; revisión humana pendiente.
- Duración indexada: 955.319 s.
- SHA-256 del VTT en biblioteca: `dcd7b22bc148a19c12b4f2c475bf5ec176ead955c846f24c1db8a239c4d0f003`.

### Pasajes del caption histórico

| Timecode | Texto/idea recuperada | Estado |
|---|---|---|
| 02:44.640–02:49.229 | Dice que un cuerpo de vela debe cerrar por encima o por debajo del FVG para invalidarlo | ASR explícito de body-close |
| 12:03.639–12:10.230 | Describe un cuerpo de vela desplazándose por debajo de la zona para invalidarla | ASR de ejemplo coherente con body-close |
| 13:09.720–13:19.829 | Distingue llenar el gap de invalidarlo y menciona que la mecha debe respetar la zona | ASR de interacción mecha/zona |
| 13:19.839–13:24.360 | Añade una frase sobre que no importa si cerró un poco por debajo mientras el FVG fue respetado | Redacción ASR ambigua; requiere audio/video para interpretar el contexto exacto |

La lección histórica sí documenta el cuerpo como criterio en más de un pasaje, pero los captions son automáticos y el segmento 13:19–13:24 introduce una ambigüedad contextual. El estado correcto no es una verificación humana completa: `HISTORICAL_RULE_ASR_SUPPORTED; VISUAL_REVIEW_PENDING`.

## 3. Comparación y decisión

1. Day 28/2025 aporta evidencia de que Fede enseñó una variante de invalidación por cierre corporal.
2. La fuente definitiva 2026 confirma el concepto general de IFVG, pero no especifica cuerpo frente a mecha.
3. El hecho de que en 2026 diga “cuando cierra esa vela” no demuestra por sí solo un umbral corporal universal.
4. La regla de Day 28 no se puede trasladar automáticamente a la estrategia 2026.
5. La sensibilidad de 11 variantes confirma que elegir cuerpo o mecha cambia timestamps de candidato; 7 casos muestran cruce de mecha anterior al cuerpo y la demora máxima observada es 95 minutos. Esto es sensibilidad, no validación de señales.

**Conclusión:** `IFVG_RULE_SOURCE_VERSION = Day 28 / historical 2025`; `IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 = False`; `IFVG_RULE_STATUS_FOR_DEFINITIVE_2026 = unresolved_body_vs_wick`.

No se cambia el detector histórico ni se habilita el backtest. El pipeline B-2026 bloquea candidato y replay hasta obtener una fuente primaria 2026 que resuelva el criterio. Se necesita el video original con gráficos o una declaración primaria inequívoca de Fede. Si no existe esa evidencia, el estado debe permanecer unresolved.

## 4. Trazabilidad en código

Se añadieron metadatos de fuente y timecodes a `fede_2026_ifvg.py`:
- Source ID y archivo de audio definitivo 2026.
- Timecodes revisados de la fuente 2026.
- Declaración explícita de que no hay evidencia visual.
- Timecodes de la regla histórica Day 28 y bandera de que su revisión humana está pendiente.

Se añadieron pruebas para asegurar que el estado 2026 sigue unresolved y que la procedencia histórica no se confunde con la fuente definitiva.


## 5. Reconciliaci?n ampliada con captions oficiales Day 28 ? 7-dic-2026

La revisi?n del corpus 50/50 recuper? los captions autom?ticos oficiales de Day 28 (YouTube ID NTnjdu_rwWI, 906 segmentos, 15:55.319). Esto actualiza la disponibilidad textual hist?rica; no equivale a revisi?n humana del audio ni a adjudicaci?n visual.

### Evidencia hist?rica adicional
- 01:40?02:10: IFVG se presenta como FVG invalidado.
- 02:24?02:49: patr?n de tres velas; se exige que el cuerpo cierre por encima/debajo de la zona para invalidarla.
- 04:10?04:16: menciona toma de liquidez previa como parte del contexto.
- 07:19?07:50 y 09:24?09:37: un ?nico FVG claro en el camino a la liquidez; m?ltiples FVGs pueden hacer que no exista un IFVG v?lido en esa selecci?n.
- 08:15?08:55 y 14:17?14:24: ejemplo de toma de liquidez + entrada directa en IFVG, sin esperar necesariamente BOS y retesteo.
- 12:03?12:13: un cuerpo de vela se desplaza m?s all? del FVG.
- 13:09?13:24: tocar/rellenar no equivale autom?ticamente a invalidar; la mecha puede respetar la zona. La frase sobre un cierre ?un poco por debajo? requiere el gr?fico para entender el l?mite exacto.

### Decisi?n de adjudicaci?n
1. La fuente hist?rica 2025 ahora queda clasificada HISTORICAL_BODY_CLOSE_ASR_SUPPORTED; HUMAN_VERIFICATION_PENDING, no como transcript no recuperado.
2. Los criterios de un ?nico FVG en el camino, sweep previo y entrada directa se registran como reglas de la clase hist?rica, pero no se promueven a 2026.
3. La fuente definitiva 2026 sigue siendo audio-only y solo confirma IFVG como FVG invalidado utilizado para entrada. No especifica cuerpo frente a mecha ni resuelve el umbral universal.
4. El ejemplo de 19:40?19:50 de la fuente 2026 sigue siendo contextual, no una definici?n de cuerpo-close universal.
5. La decisi?n no cambia: IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 = False; IFVG_RULE_STATUS_FOR_DEFINITIVE_2026 = unresolved_body_vs_wick.

B-2026 sigue bloqueado. No cambiar detector, no recalcular variantes y no ejecutar backtest hasta obtener evidencia primaria 2026 inequ?voca (idealmente audio con gr?fico o declaraci?n expl?cita que resuelva body vs wick).

## 6. Source availability correction (2026-12-08)

Visual source availability corrected: Descript remains audio-only, but the original cached 4K video and five reviewed versioned frames match the retained manifest; 32 frame hashes are now checked by the source-version test. See Fede_IFVG_2026_Visual_Evidence_Reconciliation_v1_2026-12-08.md. The 20-Aug 30s frame suggests a discriminating wick-before-body sequence requiring continuous replay. IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; unresolved_body_vs_wick; B-2026 backtest remains blocked.
