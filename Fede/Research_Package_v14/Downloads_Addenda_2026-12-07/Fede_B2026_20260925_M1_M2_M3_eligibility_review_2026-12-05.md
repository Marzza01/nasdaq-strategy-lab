# Fede B-2026 --- evaluación de elegibilidad M1/M2/M3 del evento 25-sep-2026

**Fecha de revisión:** 5 de diciembre de 2026\
**Evento:** `2026-09-25|ny_am_0930_1100|prev_day_high`\
**Candidato:** IFVG 1m disponible a las 09:31 ET\
**Estado:** `UNCLASSIFIED — pending causal model review`

## 1. Propósito

Este addendum evalúa si el candidato de las 09:31 ET puede asignarse a
M1, M2 o M3 según la transcripción de la estrategia definitiva 2026 de
Fede.

La clasificación se basa en la secuencia causal descrita por Fede, no
solamente en la hora de entrada. El evento sigue siendo una
reconstrucción independiente de datos MNQ, no una operación original de
Fede. No se adjudican los 35 campos manuales, no se genera una señal y
no se crea una operación de backtest.

## 2. Reglas de modelo extraídas de la fuente 2026

### M1 --- Manipulación en la apertura

-   La apertura de Nueva York se indica a las 09:30 ET.
-   La secuencia descrita es: apertura → manipulación/toma de liquidez →
    reacción a un POI/FVG → IFVG → objetivo claro.
-   Fede dice que este tipo de oportunidad probablemente se presente
    entre 09:30 y 10:00 ET.
-   La ventana de operación NY AM se indica como 09:30--11:00 ET.

**Fuente:** transcripción de la estrategia definitiva 2026, 09:32--10:43
y 13:53--14:48.

### M2 --- Continuación

-   Si la apertura no ofrece una manipulación y entrada directa
    temprana, el mercado puede expandir.
-   Se espera un retroceso hacia un punto de interés y después una
    continuación.
-   Fede ilustra que la manipulación pudo ocurrir cerca de las 08:00 u
    08:15, o que incluso puede no haber manipulación previa.
-   Sitúa el ejemplo típico aproximadamente entre 10:10 y 10:30, aunque
    también menciona que puede extenderse entre 10:00 y 11:00 ET.
-   En el ejemplo muestra un POI de temporalidad superior/5m, un IFVG de
    1m y un único FVG en el camino al objetivo. Ese último detalle es un
    ejemplo concreto y no se convierte aquí en filtro universal.

**Fuente:** transcripción de la estrategia definitiva 2026, 10:43--11:32
y 17:18--17:51.

### M3 --- Retroceso

-   La apertura produce una expansión, pero no ofrece una buena entrada
    de continuación.
-   Se espera un retroceso.
-   La secuencia general sigue requiriendo toma de liquidez, reacción a
    POI/FVG, IFVG y objetivo claro.
-   El ejemplo apunta a POI/FVG que el precio todavía no ha alcanzado.

**Fuente:** transcripción de la estrategia definitiva 2026, 11:51--12:21
y 14:48--15:30.

### Reglas comunes y límites

-   Para ejecutar en 1m, Fede pide comprender la tendencia/contexto de
    1H, 4H y 15m (13:28--13:53).
-   Fede resume las entradas como toma de liquidez, IFVG y objetivo
    claro (10:02--10:30; 12:07--12:21).
-   Si ya se tomó una de las variables, no se sigue buscando otra en esa
    misma sesión; con TP o SL se termina la sesión (18:24--18:57).
-   La fuente no establece una antigüedad máxima universal para un FVG.
-   La fuente no establece expresamente que un sweep anterior a la
    ventana operativa quede automáticamente prohibido como contexto de
    una entrada posterior.

## 3. Cronología del evento

  -------------------------------------------------------------------------
  Hito                                       Hora ET Estado
  --------------------- ---------------------------- ----------------------
  FVG 1m formado                               01:31 Preexistente al sweep
                                                     por aproximadamente un
                                                     minuto

  FVG 1m disponible                            01:32 Zona
                                                     30,809.25--30,820.25

  Primera penetración                          01:32 PDH 30,827.50; fuera
  del PDH                                            de las ventanas
                                                     08:00--09:30 y
                                                     09:30--11:00

  FVG 5m disponible                            01:40 Zona
                                                     30,809.25--30,838.00

  FVG 15m disponible                           02:00 Zona
                                                     30,813.00--30,846.25

  Primer contacto con                          02:07 Zona
  FVG candidato 4H                                   30,870.75--30,997.50

  Salida direccional                           02:08 Observación
  local del candidato                                geométrica; no valida
  4H                                                 por sí sola el POI

  Reclaim del PDH                              09:30 478 minutos después de
                                                     la primera penetración

  IFVG 1m disponible                           09:31 Candidato prioritario
                                                     de entrada
  -------------------------------------------------------------------------

La entrada candidata ocurre un minuto después de la apertura NY AM. El
sweep de PDH asociado ocurre 7 horas y 58 minutos antes de esa apertura
y no dentro de las ventanas operativas publicadas por Fede.

## 4. Matriz de compatibilidad del candidato

  ----------------------------------------------------------------------------
  Modelo            Requisito causal    Evidencia         Evaluación actual
                                        disponible        
  ----------------- ------------------- ----------------- --------------------
  M1                Manipulación/toma   El PDH asociado   `NOT DEMONSTRATED`
                    de liquidez en la   se penetró a las  
                    apertura, reacción  01:32; el IFVG    
                    a POI y posterior   aparece a las     
                    IFVG                09:31. No se ha   
                                        demostrado una    
                                        nueva             
                                        manipulación en   
                                        la apertura       

  M2                Expansión desde la  El candidato de   `NOT DEMONSTRATED`
                    apertura, retroceso 09:31 es muy      
                    a POI y             temprano respecto 
                    continuación con    al ejemplo típico 
                    IFVG                de M2; no se ha   
                                        reconstruido aún  
                                        la secuencia      
                                        completa de       
                                        expansión y       
                                        retroceso desde   
                                        09:30             

  M3                Expansión de        No se ha          `NOT DEMONSTRATED`
                    apertura sin buena  demostrado        
                    entrada de          todavía que       
                    continuación,       hubiera expansión 
                    seguida de          de apertura sin   
                    retroceso y         continuación      
                    oportunidad         adecuada ni que   
                                        el candidato sea  
                                        el retroceso      
                                        posterior         
  ----------------------------------------------------------------------------

**Resultado:** no asignar M1, M2 ni M3 por ahora. La hora de 09:31 por
sí sola no determina el modelo.

## 5. Qué sí puede concluirse

1.  El IFVG 1m de las 09:31 aparece dentro de la ventana NY AM indicada
    por Fede.
2.  El sweep de PDH vinculado al evento ocurrió fuera de las ventanas
    operativas indicadas.
3.  Existe una separación temporal de 478 minutos entre la primera
    penetración y el reclaim.
4.  La fuente 2026 no establece un veto automático para un sweep
    anterior a la sesión ni una edad máxima universal del FVG.
5.  La fuente tampoco respalda aceptar automáticamente una señal solo
    porque el IFVG aparezca durante NY AM.
6.  El FVG 4H de 30,870.75--30,997.50 sigue siendo un candidato de POI
    con evidencia OHLC HTF favorable, pero no está confirmado
    visualmente como POI elegido por Fede.
7.  El evento no puede promoverse a operación válida sin demostrar la
    secuencia completa y su modelo.

## 6. Próximas comprobaciones necesarias

1.  Inspeccionar los datos MNQ minuto a minuto desde antes de 09:30
    hasta 09:31 para identificar si hubo una nueva toma de liquidez en
    la apertura, distinta del PDH penetrado a las 01:32.
2.  Reconstruir el tramo desde la apertura para establecer si hubo
    expansión, retroceso y continuación (M2), o expansión sin
    continuación y posterior retroceso (M3).
3.  Comprobar si el FVG 4H fue realmente respetado como POI durante el
    movimiento de 09:15--09:30 y si la reacción fue causal con el IFVG.
4.  Confirmar el orden exacto de reclaim, IFVG y cierre de vela sin usar
    información futura.
5.  Revisar si ya se había consumido una variable de entrada en esa
    sesión; la fuente dice que, tras TP o SL, no se sigue buscando otra
    variable.
6.  Mantener sin adjudicar objetivo, SL, BE, TP y los restantes campos
    hasta que la secuencia y el modelo estén demostrados.

## 7. Estado de adjudicación

-   Variantes reconciliadas: 11/11.
-   Contextos HTF reconstruidos: 6/6.
-   Controles de revisión visual anteriores: 48/48 aprobados.
-   Eventos B-2026 adjudicados: 0/6.
-   Campos manuales adjudicados para este evento: 0/35.
-   Modelo asignado a este candidato: ninguno.
-   Señales creadas: 0.
-   Operaciones de backtest creadas: 0.
-   Reglas nuevas de la estrategia 2026 promovidas a `VERIFIED`: 0.

**Estado:** `UNCLASSIFIED — pending causal model review`.

## 8. Regla de integridad

No convertir los ejemplos de horario de M1/M2/M3 en límites duros, salvo
que Fede los formule expresamente como tales. Tampoco inventar un máximo
de antigüedad del FVG o una regla de exclusión por sweep fuera de
sesión. La clasificación debe basarse en la secuencia observada y en los
criterios que la fuente realmente establece.
