# Auditoría de fuentes y reglas de Fede Esses — 2026-11-28

## Propósito
Evitar que los resultados de los proxies actuales se presenten como una evaluación de la estrategia real de Federico Esses. Se revisaron las páginas públicas disponibles sin registrarse, entrar en comunidades privadas ni contratar contenido.

## Evidencia primaria localizada

### 1. Canal oficial de Fede Esses
https://www.youtube.com/@FedeEsses

La descripción del canal afirma que Fede descubrió el modelo IFVG en Navidad de 2023. El canal presenta una capacitación gratuita de 50 videos. El índice público también muestra:
- `My ULTIMATE trading strategy for 2026`, publicado el 27 de agosto de 2026, duración 22:26.
- `La Mejor Estrategia Para Hacer Day Trading En 2024 - ICT x SMC`, publicado el 27 de diciembre de 2023, duración 24:21.
- Playlist `Estrategia IFVG - ICT x SMC`, 27 videos.
- Playlist `Esses Bootcamp`, 50 videos.

Las páginas públicas indexadas consultadas no exponen la transcripción completa ni todas las reglas operativas de esos videos.

### 2. Bootcamp oficial
https://fedeesses.com/bootcamp

La página pública muestra 50 clases en cinco módulos:
1. Arrancar con base — 6 clases.
2. Leer el mercado como Smart Money — 11 clases.
3. Modelos de entrada y gestión de riesgo — 9 clases.
4. Psicotrading — 9 clases.
5. Tu sistema: plan, backtesting y escala — 15 clases.

El sitio indica que para abrir las 50 clases se debe completar un registro y responder nueve preguntas. La vista pública deja visible el primer día y no publica el detalle completo de los módulos. No se realizó el registro ni se enviaron datos personales.

### 3. Página biográfica oficial
https://fedeesses.com/

Fede se identifica como Federico Esses y describe IFVG como el descubrimiento que cambió su operativa. La página no proporciona por sí sola una especificación mecánica completa.

## Evidencia secundaria (no usar como regla confirmada)
https://www.marketframework.com/traders/fede-esses

Este perfil secundario resume conceptos asociados a su enseñanza: estructura, liquidez y barridos, FVG, order blocks, sesgo diario, SMT, IFVG, quarters theory y CISD. Sirve como índice de temas para investigar, pero no sustituye el material primario ni demuestra el orden exacto, los umbrales o las condiciones de entrada/salida de Fede.

## Diferencia entre el modelo real y el código actual
| Concepto | Estado del código | Qué falta para llamarlo regla de Fede |
|---|---|---|
| IFVG | Proxy de FVG de tres velas e invalidación por cierre a través del gap | Confirmar definición exacta del gap, cierre de inversión, mitigación y trigger. |
| Barrido de liquidez | Máximo/mínimo móvil de 10 barras y cierre de vuelta | Confirmar qué liquidez externa/intermedia se marca y cómo se define el sweep. |
| Retesteo | Retesteo simplificado de zona | Confirmar zona, tolerancia, vela de confirmación y ventana temporal. |
| SMT | NQ/ES, lookback 10 barras, confirmación retrospectiva de 5 | Confirmar pivotes, rango de comparación, temporalidad, dirección y función (contexto vs trigger). |
| Sesgo superior / DOL | No implementado en el proxy B actual | Extraer cómo define el draw on liquidity y el sesgo diario/semanal. |
| CISD | No implementado en el proxy B actual | Extraer vela de referencia, cierre de confirmación y retesteo. |
| Quarters theory / horarios | No implementados | Confirmar si son obligatorios y qué ventanas utiliza. |
| Gestión y no-trade | Stop/objetivo fijos de ingeniería | Extraer stop real, parciales, break-even, trailing, límites y cuándo decide no operar. |

## Conclusión técnica
Los resultados negativos de las 132 sesiones evalúan cuatro aproximaciones simplificadas, no la estrategia completa de Fede. El proxy B omite partes de contexto superior y gestión que aparecen como temas en las fuentes públicas. Por ello, no se puede concluir que Fede sea no rentable a partir de estos backtests.

El diagnóstico marginal también encontró que la SMT implementada no mejora la expectativa de los candidatos proxy; antes de modificarla hay que verificar la dirección, pivotes y papel que desempeña en el modelo original.

## Siguiente trabajo, sin cambiar reglas
1. Conseguir transcripciones o material de las lecciones públicas de Fede y extraer una matriz de reglas con fuente, minuto, temporalidad y nivel de certeza.
2. Separar hechos confirmados, inferencias y vacíos; no completar huecos con convenciones ICT genéricas.
3. Definir un modelo candidato fiel por separado y conservar el proxy actual como baseline histórico.
4. Probar la especificación solo después de congelarla y reservar fechas cronológicas no utilizadas.

Restricciones mantenidas: no registrarse al Bootcamp en nombre del usuario, no comprar mentoría, datos ni servicios, no conectar broker y no operar dinero real.
