# Modelo C — diseño de integración A/B sin sobre-filtrar

Fecha: 2026-11-28

## Estado actual
El modelo C no debe considerarse una tercera estrategia independiente: combina el modelo A (Fabio) y el modelo B (Fede). Las variantes históricas disponibles son proxies experimentales sobre las mismas 132 sesiones y no deben interpretarse como validación fuera de muestra.

- `C_migration_context`: 61 operaciones, PF 0,704, -$485,50.
- `C_rejection_context`: 21 operaciones, PF 1,036, +$18,00; el resultado se vuelve negativo al añadir $1 de coste adicional por operación.

El C histórico exige coincidencia entre reglas/proxies de A y B en la misma dirección. La reducción a 21 operaciones muestra el riesgo de usar acuerdo estricto como filtro universal. No demuestra que el híbrido deba abandonarse.

## Arquitecturas candidatas

### C1. Consenso
Solo operar cuando A y B producen una señal válida en la misma dirección y dentro de una ventana compatible.
- Ventaja: reduce desacuerdos entre modelos.
- Riesgo: baja frecuencia, entradas tardías y dependencia de que ambos modelos tengan edge en el mismo régimen.
- Estado: baseline histórico congelado; no seguir añadiendo filtros a esta variante.

### C2. Router por régimen (candidata preferida para investigar)
Primero clasificar el régimen con información disponible en ese momento; después habilitar el modelo adecuado. Ejemplo conceptual: Fabio puede aportar lectura de balance/imbalance y presión de order flow; Fede aporta setups de sweep/IFVG en sus ventanas y con objetivo de liquidez. No se fija aún qué régimen asigna a qué modelo: esa matriz depende de validar A-2026 y B-2026 por separado.
- Ventaja: no exige que ambos modelos coincidan y permite que cada uno opere donde tenga edge.
- Riesgo: si el clasificador de régimen es ambiguo o usa información futura, puede empeorar el sistema.

### C3. Portafolio paralelo con presupuesto de riesgo
Mantener A y B independientes y combinar sus resultados bajo un límite de riesgo total; registrar solapamientos, señales opuestas y exposición simultánea.
- Ventaja: mide diversificación real sin forzar coincidencia de señales.
- Riesgo: las estrategias pueden estar correlacionadas y sufrir drawdown al mismo tiempo.

## Recomendación de ingeniería

1. Congelar C1 como baseline y no optimizarlo más con la muestra usada.
2. Terminar y validar por separado A-2026 y B-2026; ninguna señal provisional entra al híbrido.
3. Medir por separado los regímenes y las métricas de cada modelo antes de crear reglas de enrutamiento.
4. Pre-registrar una sola matriz de régimen y una sola regla de conflicto antes del siguiente backtest.
5. Comparar C2 contra C3 y contra el baseline C1 en el mismo histórico, con idénticos costes y sin reoptimizar parámetros sobre el holdout.

## Reglas para evitar sobre-filtrado
- No añadir SMT, CISD, delta, VWAP, IFVG, BOS u otra confluencia como requisito universal si la fuente del modelo no lo exige.
- Registrar el funnel de señales por condición: candidatas iniciales, rechazadas por cada gate y entradas finales.
- Si una nueva condición reduce demasiado la frecuencia, debe probarse como variante independiente; nunca incorporarse silenciosamente al modelo principal.
- Separar filtros duros de variables informativas. Las variables informativas pueden ponderar calidad, pero no bloquear automáticamente una operación.
- No optimizar hasta obtener el resultado deseado. Mantener baselines, costes, parámetros y holdout congelados.

## Métricas de comparación
Profit Factor, expectativa neta, número de operaciones, días sin operar, drawdown máximo, pérdidas consecutivas, costes, distribución por régimen, correlación de retornos A/B, solapamientos y drawdown conjunto. El híbrido solo aporta valor si mejora el perfil riesgo/retorno fuera de muestra, no solo si eleva el beneficio dentro de la muestra.

## Fuente de contexto
En la entrevista del 19-08-2026, Fabio explica que no ha encontrado un único modelo que funcione en todos los entornos, que combina modelos para distintos regímenes y que considera la diversificación o una regla para no operar cuando el modelo no responde. Esto es una observación del entrevistado, no una prueba de que una arquitectura concreta de nuestro híbrido vaya a ser rentable.
https://www.youtube.com/watch?v=HUYBdYnXUNc
https://prepublish.ai/youtube-transcript/HUYBdYnXUNc

Sin broker, sin órdenes y sin dinero real.
