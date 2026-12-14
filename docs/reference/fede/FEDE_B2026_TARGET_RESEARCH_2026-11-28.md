# Fede B-2026 — investigación de objetivos de liquidez
Fecha: 2026-11-28

## Estado

Se añadió un módulo de investigación de objetivos candidatos y un paquete de siete gráficos prioritarios. **Esto no es un backtest, no identifica entradas válidas de Fede y no mide rentabilidad.** Solo evalúa si niveles geométricos candidatos fueron alcanzados después de un evento estructural sweep/IFVG, dentro de la ventana de estrategia.

Archivos:
- `fede_b2026_alternative_targets.py`: crea candidatos de liquidez con pivotes confirmados, grupos de pivotes iguales y extremos de apertura 5m/15m.
- `fede_b2026_target_sensitivity.py`: compara sensibilidad a definiciones de pivote.
- `fede_b2026_chart_review.py`: genera siete gráficos SVG con el proxy 2x2 y el micro-proxy 1x1.
- `test_fede_b2026_alternative_targets.py`: controles de causalidad, timestamps y estado de revisión.
- `reports/fede_b2026_alternative_liquidity_targets_132.csv`: resultados del proxy 2x2.
- `reports/fede_b2026_alternative_liquidity_targets_1x1_132.csv`: resultados del proxy micro 1x1.
- `reports/fede_b2026_target_sensitivity_132.csv` y JSON: sensibilidad.
- `reports/fede_b2026_priority_chart_index.csv` y `reports/fede_b2026_chart_review/`: índice y siete gráficos.

## Método de investigación

- Se usan únicamente barras MNQ de 1 minuto disponibles dentro de las ventanas Asia 08:00-09:30 ET y NY AM 09:30-11:00 ET.
- Un pivote 2x2 necesita dos barras cerradas a la izquierda y dos a la derecha para confirmarse. El pivote solo puede utilizarse si esa confirmación ya existía antes del cierre de disponibilidad del IFVG.
- El proxy 1x1 usa una barra cerrada a cada lado; es un micro-pivote más sensible al ruido.
- Los grupos de pivotes iguales usan tolerancia exploratoria de 0,50 puntos MNQ.
- También se evalúan extremos de apertura 5m/15m si ya están completos y no han sido cruzados antes del evento.
- El nivel candidato debe quedar por delante del precio en la dirección del IFVG. El toque se mide desde la disponibilidad del IFVG hasta el final de la ventana correspondiente.
- PDH/PDL/PWH/PWL se excluyeron deliberadamente de estos candidatos: el dataset MNQ 1m utilizado no contiene toda la sesión Globex anterior a las ventanas, por lo que no se puede demostrar que esos niveles no hayan sido barridos durante la noche.
- El proxy 2x2 es la configuración base de investigación. El 1x1 se mantiene como prueba de sensibilidad, no como regla adoptada.

Estos pivotes y extremos son heurísticas de investigación. No se afirma que Fede los defina así ni que sean sus objetivos oficiales.

## Resultados observados

| Configuración | Eventos elegibles | Toques dentro de ventana | Fracción de toques (no win rate) | Distancia mediana |
|---|---:|---:|---:|---:|
| Pivote 2x2 | 30/41 | 8/30 | 26,7 % | 75,50 puntos |
| Micro-pivote 1x1 | 34/41 | 18/34 | 52,9 % | 35,125 puntos |

Horizonte del micro-pivote 1x1:
- 9 objetivos tocados dentro de 5 minutos.
- 11 dentro de 10 minutos.
- 11 dentro de 15 minutos.
- 14 dentro de 30 minutos.
- 18 antes del final de la ventana.

Horizonte del pivote 2x2:
- 2 objetivos tocados dentro de 5 minutos.
- 3 dentro de 10 minutos.
- 3 dentro de 15 minutos.
- 5 dentro de 30 minutos.
- 8 antes del final de la ventana.

## Sensibilidad temporal

El cambio de 2x2 a 1x1 modifica mucho el resultado. Con 1x1, la fracción de toques fue 54,5 % en el tramo anterior al 2026-09-01 (12/22) y 50,0 % en el tramo posterior (6/12). Con 2x2 fue 22,2 % (4/18) y 33,3 % (4/12), respectivamente.

El tramo posterior es solo una partición cronológica de esta misma muestra exploratoria; **no es un holdout independiente**. Los eventos se seleccionaron mediante la auditoría sweep/IFVG y pueden solaparse o describir el mismo movimiento. No se debe elegir 1x1 por su mayor número de toques: la sensibilidad demuestra que la definición del objetivo aún no es estable.

## Limitaciones importantes

1. Un toque de objetivo no es una operación ganadora. No hay entrada ejecutable, stop, R múltiple, fills, spread, comisiones, slippage ni selección final de modelo.
2. El precio posterior solo se sigue hasta el final de la ventana de estrategia; no se ha validado cuánto tardaría en llegar después de las 11:00 ET ni si el trade debería seguir abierto.
3. No hay etiquetas manuales confirmadas de Daily Bias, calidad del día, POI, reacción en POI, claridad visual de FVG o clasificación manipulación/continuación/retroceso.
4. El dataset de ventana no contiene toda la sesión MNQ 1m de Globex. Se comprobó que el NQ 1m común no es sustituto exacto del MNQ 1m: en 23.760 barras emparejadas la diferencia absoluta mediana fue 0,25 puntos, pero hubo diferencias máximas de 60,5 puntos en high; por tanto no se mezclan para simular ejecuciones MNQ.
5. Los eventos de 1m/5m/15m no son observaciones independientes; algunos corresponden a la misma fecha y al mismo movimiento.

## Decisión técnica

- No promover 1x1 ni 2x2 a regla de Fede.
- Mantener ambos como líneas de referencia en los siete gráficos para revisión visual.
- Obtener barras MNQ de 1 minuto de sesión completa o una fuente tick/quote verificable antes de ampliar el horizonte de gestión.
- Revisar manualmente sweep, POI, IFVG, estructura, target real y claridad de FVG contra las fuentes de Fede.
- Resolver la definición completa de la tercera variable 2026.
- Solo después etiquetar eventos, reconstruir trades, aplicar gestión de riesgo/costes y ejecutar un backtest cronológico con holdout intacto.

Sin broker, sin órdenes y sin dinero real.


## Precisi?n de latencia de toque - 2026-11-28

Los resultados siguen midiendo toques geom?tricos. El primer toque ahora incluye el inicio y fin de la vela MNQ 1m que lo contiene y un intervalo de latencia `[lower, upper)` de un minuto. Un l?mite inferior de 0 indica toque dentro de la primera vela posterior a la disponibilidad del IFVG, no un tiempo intrabar exacto. No cambia el conteo de 8/30 ni lo convierte en P&L.