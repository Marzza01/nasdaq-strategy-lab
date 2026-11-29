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


## Auditoria de estabilidad C ? 2026-11-29

Se audit? el ledger mensual completo de C1 sobre la muestra congelada de 132 sesiones. `C_rejection_context` obtuvo +$18 en 21 trades (PF 1,036), pero su win rate de 42,86 % apenas supera el 42,00 % de equilibrio, con una racha m?xima de siete p?rdidas y $294 de drawdown por secuencia. El coste adicional de equilibrio es solo $0,857 por trade. Junio (+$174) y agosto (+$190) representan 91,92 % del beneficio bruto de los meses positivos; al excluir junio el neto cae a -$156 y al excluir agosto a -$172.

`C_migration_context` perdi? $485,50 en 61 trades (PF 0,704); su racha m?xima fue de nueve p?rdidas y el total permanece negativo al excluir cualquier mes. La variante de rechazo es una hip?tesis para investigar, no una estrategia rentable confirmada. C1 queda congelado; no ajustar par?metros sobre esta muestra. C2 (router por r?gimen) y C3 (portafolio paralelo) solo se comparar?n despu?s de validar A/B por separado, pre-registrar reglas y obtener un tramo cronol?gico intacto.

Artefactos: `HYBRID_C_STABILITY_AUDIT_2026-11-29.md`, `reports/hybrid_c_stability_audit.json`, `reports/hybrid_c_monthly_stability.csv`, `reports/hybrid_c_monthly_direction.csv`.


### Asimetria direccional observada
En `C_rejection_context`, 16 operaciones short suman +$128 (PF 1,381) y cinco operaciones long suman -$110 (PF 0,345). La muestra es demasiado pequena y procede del mismo periodo exploratorio; no se debe convertir en un filtro short-only ni ajustar el modelo a esta diferencia. Se conserva como hipotesis para una prueba pre-registrada en datos cronologicos no usados.

La prueba conjunta de concentracion confirma que junio (+$116 short) y agosto (+$232 short) son los dos meses short positivos principales; al excluirlos, el resultado short restante es -$220. No se infiere ventaja direccional estable.


## Auditoria separada A/B - 2026-11-29

La auditoria AB_STABILITY_AUDIT_2026-11-29.md confirma que los proxies historicos A_migration_breakout, A_value_rejection y B_refined_baseline son negativos en la muestra de 132 sesiones. A migracion y B pierden en los siete meses; A rechazo solo registra octubre positivo (+USD 50). Las divisiones long/short tambien son negativas. Esto refuerza la decision de no construir C2/C3 sobre senales provisionales ni seleccionar una direccion a partir de esta misma muestra. Las tres variantes siguen congeladas como baselines experimentales, no como reproducciones autenticas de Fabio o Fede.


## Discrepancia del proxy sweep/inversion entre datasets - 2026-11-29

El mismo codigo mnq_multiday.refined, con el mismo simulador y supuestos, arrojo +USD 160.38 en 17 trades sobre cinco sesiones MarketParquet del 6-10 de abril, pero -USD 5,145.50 en 518 trades sobre 132 sesiones MultiAlphas del 26 de mayo al 25 de noviembre. Abril es una muestra anterior, diminuta y de otro archivo continuo; no es un holdout futuro. La discrepancia no autoriza seleccionar abril como resultado ni modificar el modelo. Ver APRIL_B_PROXY_EXTERNAL_AUDIT_2026-11-29.md.


## Atribucion causal de regimenes sobre los ledgers congelados - 2026-11-29

Se construyo un atlas descriptivo de contexto para las 2.126 operaciones de los cinco ledgers A/B/C, manteniendo intacto el archivo fuente (SHA-256 39305de94fd39e5cb3e4fbce8991e8cc1911fef3bb8d51a9f1934fdc3427cc9b). Cada trade se asocia con datos disponibles antes de su timestamp de se?al: direccion/ubicacion del cierre de la sesion previa, rango de ayer comparado solo con las 20 sesiones completadas anteriores a ayer, y direccion OHLC de la ultima vela completa 4H/1H/15m disponible al abrir la ventana.

Controles: 0/2.126 se?ales con contexto futuro; 132 fechas; todos los cinco ledgers reconciliados en cantidad y neto con sus baselines. La direccion de las velas HTF es descriptiva, no Daily Bias, y la ubicacion del cierre/rango previo no se convierte en filtro de Fede ni en clasificador de Fabio.

Hallazgos exploratorios de C_rejection_context (21 trades, +USD 18 total):
- Cierre previo en tercio medio: 4 trades, +USD 132, PF 4,1429; solo 3 ganadores y 1 perdedor.
- Las tres velas HTF 4H/1H/15m con la misma direccion OHLC: 6 trades, +USD 48, PF 1,381.
- Cierre previo en tercio inferior: 7 trades, -USD 94.
- Las observaciones de distintos ejes se solapan; no son muestras independientes. Ninguna se promueve a filtro ni a regla de enrutamiento.

A_migration_breakout tuvo +USD 251 en el subgrupo con cierre previo en tercio superior (321 trades, PF 1,033), pero el modelo completo pierde USD 4.526 y los otros modelos no confirman una ventaja com?n. B_refined_baseline permanece negativo en todas las categorias evaluadas. No hay base para un router C2 entrenado en estas particiones.

Artefactos: hybrid_regime_attribution.py, test_hybrid_regime_attribution.py, HYBRID_REGIME_ATTRIBUTION_2026-11-29.md, reports/hybrid_regime_attribution_132.json y reports/hybrid_regime_attribution_132.csv. Las 12 pruebas especificas incluyen prefijo causal, rechazo de snapshots posteriores al trade, reconciliacion de 2.126 operaciones y comprobacion de 0 fugas temporales.

Conclusi?n: el atlas ayuda a formular hip?tesis para pruebas futuras, pero la muestra de 132 sesiones ya fue usada durante desarrollo y no es holdout. C1 sigue congelado; C2 no se implementa ni se activa hasta validar A/B por separado y pre-registrar reglas sobre datos cronologicos nuevos.
