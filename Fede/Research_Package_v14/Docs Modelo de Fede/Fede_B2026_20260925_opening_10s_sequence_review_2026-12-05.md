# Fede B-2026 --- revisión intrabar de apertura NY y reacción HTF

**Evento:** `2026-09-25|ny_am_0930_1100|prev_day_high`\
**Candidato:** IFVG 1m disponible a las 09:31 ET\
**Fecha de revisión:** 5 de diciembre de 2026\
**Estado:**
`UNCLASSIFIED — M2-shaped sequence is a research hypothesis, not an adjudication`

## 1. Alcance y fuentes

Esta revisión amplía la cronología del candidato del 25-sep usando las
barras MNQ de 10 segundos disponibles localmente. Se concentra en:

-   el primer sweep del PDH y su reclaim final;
-   los contactos con el FVG candidato de 4H;
-   la reacción 09:15--09:30 ET;
-   la apertura NY de 09:30 y el primer retest posterior del FVG 1m.

Archivos locales revisados:

-   `data/mnq/cme.mnq.bars.10s.2026-09.parquet`
-   `data/derived/fede_full_session/MNQ_2026_window_bars.parquet`
-   `reports/fede_b2026_same_sweep_chronology_11_variants_2026-12-05.csv`
-   `reports/fede_b2026_same_sweep_event_time_context_6_unique_2026-12-05.csv`
-   `FEDE_B2026_TEN_SECOND_PROVENANCE_RECONCILIATION_2026-12-05.md`
-   `Fede_B2026_20260925_1m_0931_candidate_review_2026-12-05.md`
-   `Fede_B2026_20260925_HTF_reaction_and_risk_source_reconciliation_2026-12-05.md`

### Procedencia y límites de los datos

El Parquet de septiembre contiene 180,608 barras y su SHA-256 local es:

`9c5ae7ca3b6e0ed636f421a7e1ad01da26db3a1c0b8a916d2615b5758683da67`

El informe de procedencia del proyecto identifica los ficheros de 10
segundos como una serie continua ajustada de Historical Futures Data,
con alta confianza por catálogo, nomenclatura y cobertura. Para el
25-sep, posterior al roll del 15-sep, el ajuste registrado frente al
ancla MNQZ26 es cero.

Límites que se mantienen: - No se cotejó el SHA-256 local contra una
descarga pública byte por byte. - El Parquet de 10 segundos contiene
OHLCV y `trade_count`, no ejecuciones tick-by-tick. - No contiene
metadatos embebidos que autentiquen por sí solos proveedor, contrato o
linaje. - Una barra de 10 segundos no revela el orden exacto de
operaciones dentro de sus diez segundos. - El dato continuo de 10
segundos es evidencia suplementaria de cronología, no sustituto de un
tape por contrato autenticado.

## 2. Sweep del PDH y reclaim final

**PDH:** 30,827.50

La primera barra de 10 segundos que supera el PDH comienza a las
**01:31:00 ET**:

  ----------------------------------------------------------------------------------
  Intervalo ET                 Open         High          Low        Close Lectura
  -------------------- ------------ ------------ ------------ ------------ ---------
  01:30:50--01:31:00      30,819.00    30,821.25    30,817.75    30,820.75 Sigue
                                                                           debajo
                                                                           del PDH

  01:31:00--01:31:10      30,821.25    30,833.25    30,820.25    30,827.25 Penetra
                                                                           el PDH y
                                                                           termina
                                                                           0.25
                                                                           puntos
                                                                           debajo

  01:31:10--01:31:20      30,827.25    30,831.75    30,825.50    30,827.00 Cierra
                                                                           debajo

  01:31:20--01:31:30      30,827.50    30,828.00    30,822.50    30,825.00 Cierra
                                                                           debajo

  01:31:30--01:31:40      30,825.00    30,829.00    30,825.00    30,827.25 Cierra
                                                                           debajo

  01:31:40--01:31:50      30,827.75    30,830.00    30,826.75    30,829.25 Vuelve a
                                                                           cerrar
                                                                           encima
  ----------------------------------------------------------------------------------

La vela completa de 1m que comienza a las 01:31 termina con cierre
**30,828.25**, por encima del PDH. Por tanto, el cierre debajo de las
primeras barras de 10 segundos no fue el reclaim definitivo del ciclo:
el precio volvió a cerrar encima antes de terminar el minuto y
permaneció sobre el nivel durante horas.

También hubo una incursión breve bajo el PDH a las 09:28, pero el precio
volvió a cerrar por encima en barras posteriores. La última vuelta
debajo se observa aquí:

  Intervalo ET                Open        High         Low       Close
  -------------------- ----------- ----------- ----------- -----------
  09:29:30--09:29:40     30,833.25   30,833.75   30,827.50   30,829.75
  09:29:40--09:29:50     30,830.00   30,831.25   30,823.75   30,827.50
  09:29:50--09:30:00     30,826.00   30,827.50   30,819.25   30,819.50

La vela de 1m que empieza a las **09:29 ET** cierra debajo del PDH y
queda disponible a las **09:30 ET**. Esto es consistente con el
timestamp de reclaim del paquete actual.

**Conclusión de cronología:** el reclaim a las 09:30 es la
disponibilidad del cierre de la vela 09:29--09:30; no significa que el
precio haya vuelto debajo del PDH por primera vez exactamente a las
09:30:00.

## 3. Contactos con el FVG candidato de 4H

**Zona 4H:** 30,870.75--30,997.50\
**Formación registrada:** 23-sep-2026, 14:00 ET

La revisión de 10 segundos matiza el resumen anterior de "contacto 02:07
y salida 02:08":

  ------------------------------------------------------------------------------
  Intervalo ET                         High                Close Relación con el
                                                                 límite inferior
                                                                 30,870.75
  -------------------- -------------------- -------------------- ---------------
  02:06:40--02:06:50              30,870.75            30,868.50 Primer toque
                                                                 exacto del
                                                                 límite

  02:07:30--02:07:40              30,872.50            30,872.50 Entra 1.75
                                                                 puntos en la
                                                                 zona

  02:07:40--02:07:50              30,873.75            30,871.00 Permanece
                                                                 dentro

  02:07:50--02:08:00              30,871.75            30,869.25 Cierra debajo
                                                                 del límite

  02:08:00--02:08:10              30,870.25            30,869.50 No vuelve a
                                                                 entrar

  02:09:10--02:09:20              30,873.00            30,872.50 Reingresa en la
                                                                 zona
  ------------------------------------------------------------------------------

No fue un único contacto continuo: hubo un toque exacto, una incursión
corta, una salida y una nueva entrada. La etiqueta anterior de primer
contacto/salida era una simplificación a resolución de minutos.

### Reacción cercana a NY AM

La vela de 15m de 09:00--09:15 abre en 30,877.75, dentro de la zona 4H,
y cierra en 30,899.25, también dentro. Su mínimo 30,858.50 ya penetra
por debajo del límite inferior antes de recuperar al cierre.

La vela siguiente, 09:15--09:30, presenta:

  Métrica                                         Valor
  -------------------------------------- --------------
  Open                                        30,898.75
  High                                        30,900.00
  Low                                         30,819.25
  Close                                       30,819.50
  Cuerpo bajista                           79.25 puntos
  Rango total                              80.75 puntos
  Cuerpo / rango                                 98.14%
  Cierre sobre el mínimo                    0.25 puntos
  Cierre debajo del límite inferior 4H     51.25 puntos

En barras de 10 segundos, el primer cierre debajo del límite inferior de
la zona durante este desplazamiento aparece a las **09:18:30 ET**. La
vela de 15m confirma después el cierre muy por debajo de la zona a las
09:30.

**Lectura provisional:** el FVG 4H tiene evidencia más fuerte de
reacción bajista previa a la apertura que la que ofrecía el resumen
inicial. Sin embargo, la secuencia incluye varias
penetraciones/reentradas y no demuestra por sí sola que Fede hubiera
seleccionado visualmente esa zona como POI operativo.

## 4. Qué hizo el precio en la apertura NY

Entre 09:00 y 09:30 ET, el máximo de la muestra es 30,909.00 y el mínimo
es 30,819.25.

La primera vela de 1m de NY AM, 09:30--09:31, agregada desde las barras
de 10 segundos, es:

         Open        High         Low       Close
  ----------- ----------- ----------- -----------
    30,819.50   30,822.00   30,770.00   30,804.25

Comparaciones: - El máximo 30,822.00 queda 5.50 puntos debajo del PDH
30,827.50: no hay una nueva penetración del PDH en esta primera vela de
apertura. - El mínimo 30,770.00 queda 49.25 puntos debajo del mínimo
preapertura 30,819.25. - El cierre 30,804.25 queda 15.00 puntos debajo
del mínimo preapertura. - La vela termina por debajo del PDH y por
debajo del mínimo preapertura; no recupera ninguno de esos niveles al
cierre.

**Lectura:** la primera vela de NY muestra expansión bajista por debajo
del rango inmediatamente anterior, no una nueva manipulación/reclaim del
PDH.

## 5. Retest del FVG 1m después de la disponibilidad del IFVG

**FVG 1m:** 30,809.25--30,820.25\
**IFVG 1m disponible:** 09:31 ET

La vela 1m de 09:30--09:31 abre dentro de ese FVG, alcanza 30,822.00 y
termina en 30,804.25, debajo de su límite inferior. Es la vela cuya
finalización deja disponible el candidato IFVG a las 09:31.

Las dos primeras barras de 10 segundos posteriores a esa disponibilidad
muestran:

  -----------------------------------------------------------------------------------
  Intervalo ET                 Open         High          Low        Close Relación
                                                                           con FVG 1m
  -------------------- ------------ ------------ ------------ ------------ ----------
  09:31:00--09:31:10      30,805.00    30,817.50    30,803.75    30,816.25 Retest
                                                                           dentro de
                                                                           la zona

  09:31:10--09:31:20      30,816.00    30,817.00    30,794.00    30,797.00 Vuelve a
                                                                           cerrar
                                                                           debajo de
                                                                           la zona
  -----------------------------------------------------------------------------------

La vela completa 1m de 09:31--09:32 cierra en 30,785.00. El precio
vuelve a extenderse hacia abajo durante 09:32, con mínimo 30,767.25.

Esto aporta evidencia de una secuencia posterior a la disponibilidad del
IFVG: retest del FVG 1m en la primera barra 10s y cierre debajo en la
siguiente. No establece un precio de entrada ejecutable ni confirma una
operación.

**Separación geométrica importante:** el límite inferior del candidato
4H (30,870.75) está 50.50 puntos por encima del límite superior del FVG
1m (30,820.25). No son una única zona multi-timeframe. El FVG 4H es
contexto/POI candidato; el FVG 1m es el área del trigger IFVG.

## 6. Reevaluación de M1, M2 y M3

### M1 --- Manipulación en la apertura

-   No se observa una nueva penetración del PDH durante la primera vela
    de NY AM: su high es 30,822.00, debajo de 30,827.50.
-   El PDH ya había quedado recuperado por debajo al cierre de la vela
    09:29--09:30, disponible a las 09:30.
-   Esto no excluye que hubiera otra liquidez local distinta del PDH;
    esa posibilidad no queda resuelta por esta comprobación.

**Estado:** `NOT DEMONSTRATED_BY_PDH_AT_OPEN`.

### M2 --- Continuación

La secuencia tiene una forma compatible con continuación: 1. Reacción
bajista previa desde el candidato 4H. 2. Expansión bajista en la
apertura por debajo del mínimo preapertura. 3. Retest del FVG 1m tras la
disponibilidad del IFVG. 4. Nuevo cierre debajo de la zona y extensión
bajista posterior.

Pero quedan pendientes: - si el FVG 4H fue realmente el POI seleccionado
por Fede; - si la reacción del 4H y el trigger 1m forman la secuencia
causal requerida; - la elegibilidad de un sweep del PDH ocurrido fuera
de las ventanas operativas; - la regla 2026 exacta de invalidación IFVG
por cuerpo frente a mecha; - la discrepancia temporal: el ejemplo de M2
de Fede suele situarse alrededor de 10:10--10:30, aunque también
menciona 10:00--11:00; este candidato aparece a las 09:31. No se
convierte esa descripción típica en un veto horario universal.

**Estado:** `M2_SHAPED_RESEARCH_HYPOTHESIS — NOT_CONFIRMED`.

### M3 --- Retroceso

La secuencia observada presenta un retest seguido de continuación
bajista. No demuestra el supuesto específico de M3: expansión sin una
buena entrada de continuación y posterior retroceso.

**Estado:** `NOT_DEMONSTRATED`.

## 7. Conclusión y adjudicación

La nueva evidencia favorece estudiar M2 antes que M1 o M3, pero no
autoriza a asignar M2 todavía.

-   La apertura no vuelve a barrer el PDH.
-   El precio expande por debajo del mínimo preapertura.
-   Tras la disponibilidad del IFVG 1m, el precio retestea la zona y
    vuelve a cerrar debajo.
-   El candidato 4H muestra interacción repetida y una salida bajista de
    15m muy marcada antes de la apertura.
-   El POI 4H y el FVG 1m del trigger están separados por 50.50 puntos;
    su relación causal requiere revisión visual manual.
-   El sweep original ocurrió fuera de las ventanas, y la fuente 2026 no
    define expresamente si ese sweep puede alimentar esta entrada
    posterior.

**Clasificación final:**
`UNCLASSIFIED — M2-shaped sequence is a research hypothesis, not an adjudication`.

No se rellenan los 35 campos manuales. No se asigna Daily Bias, POI
definitivo, modelo operativo, entry, stop, BE o TP. No se genera señal,
operación de backtest ni orden real.

## 8. Próximo paso

1.  Revisar visualmente el tramo 09:00--09:32 con el FVG 4H y el FVG 1m
    superpuestos, manteniendo sus zonas separadas.
2.  Determinar si el POI 4H fue el punto de interés causal y si el
    retest del FVG 1m corresponde al trigger M2.
3.  Resolver con fuente primaria si un sweep fuera de ventana puede
    alimentar una entrada de NY AM.
4.  Mantener sin adjudicar la operación hasta resolver esos puntos y la
    regla IFVG 2026.

## 9. Estado operativo

El repositorio fue observado al inicio de esta revisión en `master`,
HEAD `527ac65`, con árbol limpio. El entorno remoto reportó 98% de uso
mensual durante esta sesión; para evitar agotar la cuota o interrumpir
el trabajo, esta revisión no ejecutó más llamadas remotas, no modificó
el repositorio y no creó un commit.

Este documento es una revisión de evidencia independiente. Debe
incorporarse al repositorio en la siguiente ventana de acceso remoto
disponible y validarse con la suite focalizada antes de marcar el bloque
como checkpoint del código.
