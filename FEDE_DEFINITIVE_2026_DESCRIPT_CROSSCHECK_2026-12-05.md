# Fede — cotejo de transcripción de la estrategia definitiva 2026

Fecha: 2026-12-05  
Tarea activa: F01 — Daily Bias / contexto direccional  
Estado: fuente cotejada; reglas operativas extraídas; Daily Bias independiente no definido

## 1. Fuentes y alcance

- Audio original: `reports/_source_video_temp/definitive_2026_strategy.f140.m4a`.
- Video original: `reports/_source_video_temp/definitive_2026_strategy.f137.mp4`.
- Transcripción automática adicional de Descript: `FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md`.
- Subtítulos automáticos de YouTube: `reports/_source_caption_temp/IzV6U0RjU7k.es.vtt`.
- Proyecto Descript: https://web.descript.com/7ed08016-2e15-4725-b320-2f77bd61776f/a06d3.
- Duración del audio: 1,345.94 s (22:25.94).
- Exportación Descript: 28,983 caracteres; Markdown con marcas de tiempo por párrafo.
- Subtítulos YouTube: 5,768 líneas; 1,426 bloques de subtítulos no vacíos.

La transcripción Descript es un segundo proceso automático aplicado al mismo audio; no es una verificación humana ni una segunda fuente metodológica. Se cotejaron pasajes por tiempo con los subtítulos automáticos de YouTube. El video sigue siendo necesario para adjudicar geometría, niveles, anclas y ejemplos de gráfico.

## 2. Errores y discrepancias de reconocimiento detectados

| Tiempo | Descript | Subtítulos YouTube | Tratamiento |
|---|---|---|---|
| 10:02 | IFBG | IFVG | Usar IFVG como término de trabajo; conservar la variante ASR como error de reconocimiento |
| 14:32 | “fair value up” | “fair value gap” | Normalizar el concepto como FVG; no copiar literalmente “up” |
| 14:48–15:00 | “fair value up” | “fair value gap” / IFVG | La explicación corresponde a FVG que es invalidado; el audio/visual decide el detalle exacto |
| 20:05 | 0.5 a 0.7 por ciento | 0.5–0.7 % | Coincidencia semántica; regla de riesgo 2026 |
| 19:45-19:49 | 1:1.3 caption | 4K 1m position box, numeric labels not legible | Keep separate from 15:31: the 15:31 4K short tool shows 2.55 and closed P&L -37 while its audio says 1:1; do not attribute those values to the 19:45 chart |

El texto automático de Descript confunde repetidamente “IFVG” con “IFBG” y “FVG” con “fair value up”. No se debe alimentar el parser de metodología con el término ASR sin normalización y cotejo.

## 3. Reglas 2026 respaldadas directamente por el video

### 3.1 Horarios y preparación

- Dos ventanas alternativas, ambas expresadas en hora de Nueva York:
  - Asia: 08:00–09:30.
  - New York AM: 09:30–11:00.
- Preparar el análisis 15 minutos antes de la ventana elegida.
- Al terminar la ventana, cerrar los gráficos.
- El video presenta ambas ventanas como alternativas válidas. No impone operar ambas.

### 3.2 Contexto top-down

- El análisis comienza en temporalidades grandes y desciende a las pequeñas.
- Para una ejecución en 1m, el orador pide comprender la tendencia de 1H, 4H y 15m y poder sumarse a ella.
- Los modelos 1 y 2 idealmente operan a favor de esa tendencia.
- Esta fuente no define una fórmula autónoma de Daily Bias, no especifica cálculo PDH/PDL/PDCC y no convierte esos niveles en filtro obligatorio 2026.
- Mantener separado el gate direccional manual 1H/4H/15m de cualquier cálculo de Daily Bias heredado del Bootcamp 2025.

### 3.3 Secuencia de modelos

La estrategia presenta tres variables secuenciales, no tres estrategias independientes que puedan activarse simultáneamente:

1. **M1 — Opening Manipulation:** en la apertura se espera una manipulación/toma de liquidez, reacción en un punto de interés (FVG/POI), IFVG como referencia de entrada y un objetivo claro.
2. **M2 — Expansion / Continuation:** si M1 no da una entrada válida, la apertura puede expandir; se espera un retroceso a un punto de interés y una continuación con IFVG.
3. **M3 — Retracement:** si la expansión no entrega una entrada de continuación válida, se espera un retroceso a un área de interés y se evalúa la oportunidad con toma de liquidez e IFVG.

El propio orador resume la precedencia: si no se da la variable 1, se considera la 2; si no se da la 2, se considera la 3. Si el día tiene malas condiciones generales, no opera. No se debe avanzar a un modelo posterior antes de evaluar el anterior.

### 3.4 Componentes de la entrada

- **Toma de liquidez:** el ejemplo describe una falla de desplazamiento por debajo de un mínimo: el precio alcanza el mínimo, pero no cierra por debajo. El swing exacto y el criterio universal de cierre requieren adjudicación visual; no automatizar solo por mecha.
- **FVG:** vacío entre la primera y tercera vela, donde las mechas no se cruzan.
- **IFVG:** un FVG que el mercado invalida en vez de respetar; se utiliza como referencia de entrada. La fuente 2026 no fija en este pasaje un algoritmo completo de cierre corporal, así que no importar automáticamente el criterio más estricto de una lección histórica sin reconciliarlo.
- **POI y objetivo:** el precio debe reaccionar en un área de interés. El objetivo del ejemplo de retroceso son FVG/POI que el mercado todavía no alcanzó.
- En el ejemplo M2, el POI se describe en un marco superior y el IFVG de entrada en 1m; no exigir que el POI y el trigger tengan la misma temporalidad.

### 3.5 Dirección y M3

- M1 y M2 idealmente van a favor de la tendencia.
- La adjudicaci?n 4K de 15:31 muestra una posici?n corta en 1m (stop por encima, objetivo por debajo), no un largo. El orador describe el contexto global como m?s bajista, compatible con una venta tras el retroceso.
- La lectura 4K no confirma un ejemplo contradirreccional: la posici?n visible es corta en un contexto global m?s bajista. No se infiere permiso contratrend.
- M3 permanece manual-review-only hasta completar adjudicación visual de eventos.
- Correcci?n 4K: el frame 15:31 es 1m y muestra stop 37.00 por encima, objetivo 94.25 por debajo, R:R visual 2.55 y P&L cerrado -37.00. El audio a 15:28 dice 1:1; conservar la discrepancia y no fijar un R:R universal.

### 3.6 Gestión y límites

- Riesgo indicado: 0.5 %–0.7 % por operación.
- Un TP y salir; un SL y salir.
- Un trade por día en el plan mostrado; si se operan ambas sesiones, un trade por sesión. Conservar esta redacción y no reinterpretarla como permiso para múltiples reentradas.
- Si ya se tomó una variable al inicio, no se busca después otra variable en la misma sesión.
- En el ejemplo M2, el orador dice que suele mover el stop a break-even/zona sin pérdida al alcanzar el primer swing intermedio que no es el objetivo final. Es una práctica frecuente descrita, no un trigger universal completamente definido.
- Stops, objetivos y R:R de los ejemplos gráficos no deben convertirse en valores fijos universales.

## 4. Qué aporta al bloque F01

Esta fuente mejora la definición del contexto direccional actual:

- Evidencia explícita 2026 para mirar 1H, 4H y 15m antes de ejecutar en marcos bajos.
- Evidencia de que M1/M2 buscan alineación con la tendencia superior.
- Evidencia de un ejemplo M3 con posici?n corta en contexto global m?s bajista; no confirma una excepci?n contratrend.
- No aporta una fórmula separada de Daily Bias ni valida PDH/PDL/PDCC como filtro obligatorio de 2026.

**Decisión F01:** mantener el gate manual de alineación 1H/4H/15m; no inventar una fórmula Daily Bias 2026 a partir de esta fuente ni promover reglas PDH/PDL/PDCC del Bootcamp 2025. F01 continúa en progreso.

## 5. Pendientes que siguen abiertos

1. Adjudicar visualmente los seis eventos de F01; F01-06 depende de F02 y permanece en cola.
2. Resolver la definición operacional exacta del swing que se considera barrido y el cierre que invalida/recupera el nivel.
3. Revisar en el video la secuencia exacta de IFVG y si en la versión 2026 exige cierre corporal más allá del gap.
4. Resolver la discrepancia del R:R del ejemplo visual del 19:46.
5. No convertir el break-even descrito como práctica frecuente en regla automática sin trigger confirmado.
6. No marcar Daily Bias 2026 como completo hasta obtener una regla explícita de fuente.

## 6. Estado de implementación

- Este documento y la transcripción son evidencia documental, no señales de trading.
- No se han habilitado órdenes, ejecución en broker ni señales automáticas nuevas.
- No se ha marcado F01 como completo.
- F02–F10 permanecen en cola; Fabio y el híbrido permanecen pausados.


## 7. Actualizaci?n de adjudicaci?n visual 4K (2026-12-05)

La fuente definitiva de 2026 est? disponible en 2160p/4K VP9 de mayor bitrate. La revisi?n primaria usa 27 capturas 3840x2160; el pase 1080p anterior queda como referencia secundaria.

La captura 15:31 (1m, MNQU2026) muestra una posici?n corta: stop por encima, objetivo por debajo, Stop 37.00, Objetivo 94.25, R:R 2.55 y P&L cerrado -37.00. El audio a 15:28 dice 1:1. Se retira la clasificaci?n anterior como largo y se conserva la discrepancia de R:R. Adem?s, 15:01 muestra un gr?fico de 30s fechado 20-ago-2026, mientras 15:31 muestra 1m fechado 19-ago-2026; no deben fusionarse como una sola secuencia continua.

La conclusi?n corregida es que el ejemplo M3 mostrado no prueba una excepci?n contratrend: la posici?n visual es corta y el orador describe un contexto global m?s bajista. M3 sigue siendo un modelo de retroceso con sweep, reacci?n a POI/FVG, IFVG y objetivo no alcanzado; no existe una regla universal de direcci?n ni f?rmula Daily Bias 2026.

La revisi?n secundaria Day47 (2025) aporta un ejemplo hist?rico de Daily Bias/PDCC, FVG bajista de 1H, m?nimos de Asia, CISD/BOS 1m e IFVG 5m. Se mantiene separado de la regla definitiva de 2026.
