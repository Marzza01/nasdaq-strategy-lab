# Fede — Day 7: Qué son las velas — revisión de fundamentos

**Fuente oficial:** Fede Esses, Qué son las Velas
**Video:** https://www.youtube.com/watch?v=nXVvQYnA83U
**ID:** nXVvQYnA83U
**Idioma / captions:** español; subtítulos automáticos oficiales de YouTube
**Índice:** 660 cues; duración 734.399 s (12:14.399)
**Periodo:** Bootcamp histórico 2025
**Estado:** ASR_CONTENT_REVIEWED; VISUAL/AUDIO_REVIEW_PENDING; NO_RULE_THRESHOLD_SPECIFIED

## 1. Anatomía de la vela

En 01:01–01:20 compara un gráfico de líneas con velas japonesas y explica que prefiere estas últimas para leer el movimiento. En 01:20–02:50 describe:
- cuerpo: intervalo entre apertura y cierre;
- mecha superior e inferior: extremos alcanzados por el precio durante la vela;
- vela alcista: abre abajo y cierra arriba del cuerpo;
- vela bajista: abre arriba y cierra abajo del cuerpo.

El contenido es una explicación básica de OHLC. No introduce un indicador de volumen ni una regla de entrada por sí sola.

## 2. Cuerpo frente a mechas

Anclas principales: 03:14–04:01; 04:00–07:22.

- Una vela con mecha relativamente grande frente al cuerpo se interpreta como posible reacción a una zona o indecisión; el ejemplo incluye un movimiento que alcanza un extremo y luego se desplaza en dirección contraria.
- Una vela con cuerpo relativamente grande frente a las mechas se describe como mayor fuerza del movimiento en esa dirección.
- El creador conecta ejemplos de mechas repetidas con posteriores movimientos del precio, pero los ejemplos dependen de la zona/contexto y no establecen una regla universal.
- La expresión ASR que relaciona un cuerpo amplio con “volumen” no equivale a una medición de volumen negociado. El tamaño del cuerpo OHLC por sí solo no mide el volumen real.

No se especifica una razón cuerpo/mecha, longitud mínima en ticks, número de velas, tolerancia, contexto obligatorio ni umbral para clasificar una vela. Por ello no se implementa un detector de rechazo ni una señal basada únicamente en mechas.

## 3. Patrones y contexto

Fede orienta la tarea a observar cuerpos, mechas y cambios de comportamiento en distintas zonas, y no ofrece en esta clase un catálogo operativo de patrones clásicos ni reglas exactas de entrada/salida. Los ejemplos de barridos y reacciones son introducciones a temas posteriores del Bootcamp, no una especificación autónoma de liquidez o sweep.

## 4. Temporalidades

Anclas: 07:25–08:45 y ejemplos posteriores hasta el cierre.

- Cada vela representa el periodo seleccionado: semanal, diario, 4H, 1H, 15m y también segundos.
- Fede dice que en su análisis usa aproximadamente cinco, seis o siete temporalidades; no establece una lista obligatoria en esta lección.
- El objetivo declarado es observar cómo cambia la lectura de cuerpos/mechas al pasar de una temporalidad a otra.

Esto es una preferencia histórica de análisis 2025. La jerarquía temporal de la estrategia definitiva 2026 se rige por su propia fuente (1H, 4H y 15m como contexto antes de 1m), no por el rango amplio de temporalidades citado aquí.

## 5. Qué no queda especificado

- No hay umbrales numéricos para cuerpo, mecha o rango.
- No se define un patrón de vela suficiente para entrar, salir o invertir una posición.
- No se define cómo seleccionar un swing, POI o nivel de liquidez a partir de una vela.
- No se cuantifica el desplazamiento ni se establece una fórmula de volumen.
- No se determina una secuencia fija de temporalidades.

## 6. Clasificación

- Fuente: captions automáticos oficiales de YouTube, 660 cues; ASR no corregido manualmente.
- Contenido: anatomía OHLC y lectura cualitativa de cuerpos/mechas revisadas desde el texto.
- Regla operacional: PARTIAL; faltan gráficos cotejados y umbrales.
- Implementación: no se crea ni modifica código.
- Versión metodológica: HISTORICAL_2025_ONLY; no importar como regla de la estrategia definitiva 2026.

**Siguiente:** cruzar Day 7 con Day 8 (tendencias) y Day 9 (quiebre de estructura) para separar lectura descriptiva de velas, estructura y confirmación de swing; cotejar visualmente ejemplos antes de formalizar cualquier umbral.