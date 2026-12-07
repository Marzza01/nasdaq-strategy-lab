# Fede B-2026 --- addendum de revisión HTF y reconciliación de gestión

**Fecha:** 5 de diciembre de 2026\
**Evento:** `2026-09-25|ny_am_0930_1100|prev_day_high`\
**Candidato:** IFVG 1m disponible a las 09:31 ET\
**Estado:** `PROVISIONAL` --- evidencia reforzada; adjudicación manual
pendiente

## 1. Alcance y procedencia

Este addendum amplía la revisión del candidato del 25 de septiembre.
Utiliza los OHLC HTF ya consignados en
`Fede_B2026_20260925_1m_0931_candidate_review_2026-12-05.md`. No
sustituye la inspección intrabar del CSV MNQ ni el cotejo con un replay
original de Fede.

El evento sigue siendo una reconstrucción independiente de MNQ, no una
operación original de Fede. No se rellenan los 35 campos manuales ni se
genera una señal o trade de backtest.

## 2. Comprobación del FVG candidato de 4H

**Zona candidata 4H:** 30,870.75--30,997.50\
**Formación registrada:** 23-sep-2026, 14:00 ET\
**Primer contacto registrado:** 25-sep-2026, 02:07 ET\
**Salida direccional local registrada:** 02:08 ET

  -----------------------------------------------------------------------
  Temporalidad / cierre   OHLC relevante          Relación con la zona 4H
  ----------------------- ----------------------- -----------------------
  4H, 06:00 ET            O 30,850.25 · H         El cierre queda dentro
                          30,963.00 · L 30,837.50 de la zona
                          · C 30,916.25           

  1H, 09:00 ET            O 30,960.75 · H         El cierre queda dentro,
                          30,978.50 · L 30,871.00 7.00 puntos sobre el
                          · C 30,877.75           límite inferior

  15m, 09:30 ET           O 30,898.75 · H         Abre dentro y cierra
                          30,900.00 · L 30,819.25 51.25 puntos debajo del
                          · C 30,819.50           límite inferior
  -----------------------------------------------------------------------

### Métricas derivadas de la vela 15m que cierra a las 09:30 ET

-   Cuerpo bajista: **79.25 puntos**.
-   Rango total: **80.75 puntos**.
-   Cuerpo/rango: **98.14%**.
-   Cierre sobre el mínimo: **0.25 puntos**.
-   Cierre por debajo del PDH 30,827.50: **8.00 puntos**.
-   El cierre 30,819.50 queda dentro del FVG 1m 30,809.25--30,820.25, a
    **0.75 puntos** de su límite superior.

## 3. Interpretación provisional

La evidencia OHLC refuerza el FVG 4H como candidato serio de POI para
una posible venta: la vela 15m que termina a las 09:30 abre dentro de la
zona 4H, desarrolla un cuerpo bajista que representa el 98.14% de su
rango y cierra claramente por debajo del límite inferior, inmediatamente
antes del reclaim del PDH y del IFVG 1m disponible a las 09:31.

Sin embargo, hay una precisión importante: la vela 4H que termina a las
06:00 y la vela 1H que termina a las 09:00 todavía cierran dentro de la
zona. Por ello, la salida local de las 02:08 no debe presentarse como un
rechazo sostenido ya demostrado. El desplazamiento bajista más claro que
muestran los OHLC disponibles se completa a las 09:30.

**Clasificación:**
`PROVISIONAL — 4H POI reaction supported by 15m OHLC`.\
No es una validación visual ni una confirmación de que Fede hubiera
seleccionado ese FVG como POI.

## 4. Límites que siguen pendientes

1.  Reconstruir la secuencia minuto a minuto entre el primer contacto
    02:07, la salida local 02:08 y el desplazamiento de 09:15--09:30,
    para detectar posibles reentradas y continuidad.
2.  Resolver con fuente primaria si una penetración del PDH fuera de las
    ventanas operativas puede alimentar una entrada posterior dentro de
    NY AM.
3.  Adjudicar la estructura 1H/4H/15m; no convertir el color de una vela
    ni un OHLC aislado en Daily Bias.
4.  Confirmar si el FVG 4H era visualmente relevante y cómo se relaciona
    con el IFVG 1m, que está 50.50 puntos por debajo del límite inferior
    de la zona 4H.
5.  Revisar el objetivo de liquidez y la trayectoria hasta él; el PDL
    30,370.75 continúa siendo un proxy, no un objetivo adjudicado.
6.  Mantener pendiente la regla definitiva 2026 de invalidación IFVG por
    cuerpo frente a mecha.

## 5. Reconciliación adicional de gestión y ejecución

Se encontró una compilación secundaria en Scribd titulada *Curso Fede
Esses Completo 2*. No es una transcripción oficial identificada por el
proyecto y no se ha demostrado que corresponda a las mismas versiones de
Day 15, Day 17 o Day 19. Por tanto, sus contenidos se conservan como
pistas históricas/secundarias, no como reglas `VERIFIED` de la
estrategia definitiva 2026.

La compilación atribuye a Fede estas pautas:

-   SL debajo del último mínimo o encima del último máximo;
    alternativamente, debajo de la vela que creó el IFVG cuando el RR
    resulta muy malo.
-   El SL debe ubicarse donde invalide el trade y el análisis.
-   TP en áreas de liquidez como EQH/EQL o BSL/SSL, considerando también
    POI/OB/FVG que puedan provocar una reversión.
-   BE después de alcanzar el primer objetivo de beneficio 1:1, si se
    pretende extender la operación.
-   Un ejemplo de entrada escalonada: 0.5% al primer IFVG y otro 0.5%
    tras MSS o retroceso a FVG respetado.

Estos puntos no se incorporan automáticamente. En particular, el BE 1:1
y la entrada escalonada deben contrastarse con la fuente definitiva
2026, cuyo registro actual describe el movimiento del SL al primer swing
intermedio que no es el objetivo final y un riesgo de 0.5%--0.7% por
trade. Las diferencias pueden deberse a versiones o ejemplos distintos;
no se deben reconciliar por suposición.

La sección de tipos de órdenes mercado/límite de la compilación es una
explicación general y no basta para inferir una preferencia operativa
específica de Fede.

## 6. Estado de las fuentes Day 15 / Day 17 / Day 19

-   **Day 17 --- Where to Place Your Stop Loss and Take Profit:** la
    página oficial de YouTube identifica a Fede Esses y la fecha
    5-mar-2025; la transcripción sigue sin recuperarse.
-   **Day 19 --- Calculate Risk and Entry Types:** la página oficial de
    YouTube identifica a Fede Esses y la fecha 7-mar-2025; la
    transcripción sigue sin recuperarse.
-   **Day 15 --- Risk Management:** permanece pendiente de cotejo
    primario. Una nota secundaria encontrada apunta a un ID de YouTube
    distinto del registrado en la auditoría del proyecto; no se fusionan
    como si fueran la misma fuente.

## 7. Estado del proyecto después de este addendum

-   11 variantes / 6 eventos: cobertura reconstruida.
-   48/48 controles de revisión visual anteriores: aprobados.
-   Eventos B-2026 adjudicados: **0/6**.
-   Campos manuales adjudicados: **0**.
-   Señales y operaciones de backtest creadas: **0**.
-   Reglas 2026 nuevas promovidas a `VERIFIED` por este addendum: **0**.
-   Código, detectores y ejecución real modificados: **no**.

## 8. Siguiente paso

Continuar con la evidencia primaria del evento del 25 de septiembre:
secuencia intrabar del CSV MNQ y lectura estructural de 1H/4H/15m.
Después resolver la elegibilidad del sweep fuera de ventana y adjudicar
objetivo/SL/BE/TP únicamente con reglas respaldadas por las fuentes de
Fede.

------------------------------------------------------------------------

### Fuentes consultadas

-   Revisión previa del evento:
    `Fede_B2026_20260925_1m_0931_candidate_review_2026-12-05.md`.
-   Auditoría de fuentes definitivas e históricas:
    `Fede_Risk_Management_2026_Audit.md` (versión 3).
-   Compilación secundaria:
    https://es.scribd.com/document/1055571713/Curso-Fede-Esses-Completo-2-1
-   Day 17 oficial: https://www.youtube.com/watch?v=nDY8aNVU0mA
-   Day 19 oficial: https://www.youtube.com/watch?v=-FO1uJdtWPU
-   Referencia Day 15 registrada en la auditoría:
    https://www.youtube.com/watch?v=pYtvoK5y_Uk


## 9. Actualizaci?n de captions Day15/17/19 ? 7-dic-2026

Las tres fuentes oficiales del Bootcamp 2025 ya tienen captions autom?ticos espa?oles en el corpus 50/50: Day15 960 cues, Day17 1,898 cues y Day19 794 cues. Day17 cuenta con revisi?n ASR preliminar; Day15 y Day19 requieren revisi?n. La ausencia de proyectos en Descript no significa ausencia de captions en YouTube.

La recuperaci?n de captions no cambia las reglas B-2026 ni autoriza trasladar ejemplos hist?ricos a la estrategia definitiva 2026. Ver Fede_Day17_Stop_Loss_Take_Profit_Audit_v1_2026-12-07.md y las matrices v9/v5.
