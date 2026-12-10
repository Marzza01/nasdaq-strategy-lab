# NASDAQ Strategy Lab — checkpoint de continuidad Fede
Fecha: 2026-12-07 (El Salvador)
## Mandato del usuario
- Terminar Fede Esses al 100% (fuentes, metodologías, variantes, indicadores, herramientas, reglas, implementación y validación) antes de Fabio o el modelo híbrido.
- No sacrificar calidad por velocidad. No repetir búsquedas ni acumular versiones sin evidencia nueva.
- No hay repositorio GitHub para este proyecto. La carpeta oficial es D:\Copia de seguridad HP diciembre 2026\Copia de seguridad HP diciembre 2026\Proyectos_AI\nasdaq-strategy-lab.
- Usar Desktop Commander solo cuando sea necesario para acceder, guardar o probar archivos locales; minimizar consumo. No afirmar que se guardó en D: si no se verificó. Bloom Universal es independiente.
- No gastar en transcripciones sin autorización. No generar señales ni ejecutar trading real. Mantener separados Bootcamp 2025 y estrategia definitiva 2026. No inventar umbrales.
## Evidencia disponible en D:
- Fede/Bootcamp_50_Lessons/BOOTCAMP_50_LECCIONES_TRANSCRIPCIONES_2026-12-07.zip: biblioteca 50/50 pistas automáticas YouTube español, 65,814 segmentos, 50 VTT originales + 50 TXT con timestamps. Integridad y conteos verificados; human_verified=false. No confundir cobertura de pistas con corrección manual o cobertura metodológica.
- Fede/Bootcamp_50_Lessons/00_INDEX/INDICE_50_LECCIONES.csv, MANIFEST_SHA256.csv, VERIFICACION_INTEGRIDAD.json, TRANSCRIPTION_STATUS_2026-12-07.md.
- Fede/Research_Package_v14/Fede_2026_Integrated_Updated_2026-12-06_v14.zip: 59 archivos, ZIP original preservado. SHA-256 dd2ab8da45e592e8213c7e9de7c6b513f1093d31a711a86b8a72ccfe8f06b9d7. Carpeta Docs Modelo de Fede en Descargas contiene 43 archivos; paquete añade 16. La extracción de trabajo en Fede/Research_Package_v14/Docs Modelo de Fede/ incluye MASTER_AUDIT.md, PROGRESS.md, matriz v8 y cobertura v4 con addenda del 7-dic; no sustituir históricos más nuevos sin reconciliación.
- Library tiene checkpoint v48b, auditoría §27.75, progreso bloque 159, matriz v112, cobertura v38, borrador de issue v112, P0 v11. Es una línea documental distinta de v14 local. No implica GitHub ni integración local. Reconciliar ambas líneas de evidencia y mantener una sola matriz de control.
- Regresión del paquete v14: 151/151 unittest, py_compile y JSON aprobados; pytest no reproducido (no instalado). Cuatro módulos nuevos y cuatro suites aislados sin colisiones de nombres. No son una estrategia completa ni pruebas de rentabilidad.
## Estado metodológico
- 2026: M1 manipulación de apertura, M2 continuación tras expansión, M3 retroceso como alternativa cuando las dos anteriores no ofrecen entrada válida. No confundir con variantes IFVG 2024/25. Criterios precisos y dirección de M3 pendientes.
- Riesgo declarado 2026: 0.5–0.7% por operación; una operación por sesión; detenerse después de TP o SL; NY AM 09:30–11:00 ET; preparación 15 minutos antes; abstención en condiciones desfavorables. Sin RR universal confirmado.
- Asia: el audio 2026 menciona 8–9:30 hora NY sin AM/PM inequívoco. Guard v14 bloquea Asia como UNRESOLVED; código raíz fede_2026_rules.py aún clasifica 08:00–09:30 como Asia. No asumir PM. Distinguir ventanas diagnósticas y autorizadas; migrar consumidores y pruebas conjuntamente después de revisar evidencia.
- Day15: captions disponibles; riesgo según mercado, experiencia, capital y grupos; tabla visual y decimales ambiguos pendientes. Day17: SL en invalidación; tres alternativas históricas (swing, vela IFVG, borde FVG), preferencia por vela IFVG en ejemplo; TP en liquidez cercana clara de 15m/1H; buffers y referencias visuales pendientes. Day19: Position Sizer Calculator para MetaTrader, herramienta de posición TradingView, contratos, órdenes market/limit, parciales, break-even al precio de entrada; producto/configuración y ejemplos visuales pendientes.
- Herramientas históricas: TradingView, MetaTrader, Tradovate, Notion, FX Replay, Apex Trade Copier, ICT Killzones + Pivots [TFO]; configuraciones exactas pendientes. TradeSyncer candidato fuerte y TradeZella probable; no afirmar identidad definitiva sin evidencia. Audio de agosto: 40 cuentas fondeadas incluyendo líder, más una personal; 47 cuentas de Mítico #63 requieren reconciliar. Riesgo agregado y multiplicadores pendientes.
- IFVG independiente: 27 videos inventariados; último conteo documental conocido: 3 casi completos, 2 parciales, 5 bloqueados, 17 solo metadata. No equivale a 27 auditados. Fuentes 2024/25, clase de tres tipos y estrategia Asia 2026 pendientes. Clase 1-jun ID no resuelto; Masterclass seis pasos, HU TALKS, Mítico #41/#63 pendientes según último registro. Existe vigilancia diaria de Podscan #63.
## Nuevo avance de este turno: Day13 (2025), ID 66XrQphkgbE, 1,338 segmentos
Lectura de captions con reducción de solapamiento para revisión; VTT y TXT originales intactos. No es verificación audiovisual.
- 00:31–01:38: toma de liquidez requerida para su operativa histórica; mecha atraviesa un máximo/mínimo sin cierre más allá, a diferencia de ruptura estructural. Umbral de igualdad/penetración mínima no especificado.
- 02:50–03:53: dirección opuesta de liquidez condicionada por tendencia; busca impulso a favor de tendencia, no retroceso; menciona extremos del día previo y Daily Bias. No es garantía de resultado.
- 05:00–07:26: ejemplos de trendline liquidity, estructura fractal, ruptura por cierre frente a sweep por mecha, y liquidez interna entre swing estructurales. 10s/1m/4H mencionados como ejemplos de escalas; no imponer una temporalidad única.
- 08:06–09:55: escalado a temporalidades bajas para confirmación; ejemplo de stop sobre máximo y objetivo de liquidez contraria. 10:28–12:47: evita asumir reversión solo por sweep contra la tendencia; espera alineación estructural.
- 13:25–14:37: entrada por ruptura mostrada como ejemplo pedagógico, no su modelo personal; combina sweep HTF/LTF con otros conceptos.
- 14:37–16:35: secuencia de cierres bajo mínimos y barridos de máximos (o simétrica) como lectura tendencial; HTF prevalece en ejemplo de ruptura LTF engañosa.
- 17:52–21:58: inducement = liquidez generada antes de un nivel relevante o POI; ejemplo oferta no mitigada, sweep y refinamiento a temporalidad inferior; referencias a dos videos sobre su estrategia anterior de oferta/demanda que deben identificarse.
- 21:58–22:33: delimitar zona con cuerpo de vela es preferencia personal, no requisito universal. No promover a VERIFIED.
Clasificación: HISTORICAL_2025_ONLY; CAPTION_TEXT_REVIEWED; VISUAL_AND_TERMINOLOGY_REVIEW_REQUIRED. Pendiente precisar swing relevante, umbral de sweep, temporalidades y condiciones de confirmación con gráficos y Day8/9/11/12/17/28.
## Próximo bloque ordenado
1. Reconciliar documentación local y Library (v48b) sin perder evidencias; corregir estados de captions de todas las 50 clases y construir matriz única con conteos por estado.
2. Auditar contenido del Bootcamp por lección: Day4, 8, 9, 11, 12, 13, 15, 17, 19 y luego el resto, usando biblioteca local antes de buscar fuentes externas. Contrastar audio/gráficos en pasajes críticos; registrar timestamp, versión, regla explícita vs inferencia, condición de invalidación.
3. Auditar 27 IFVG y variantes históricas; identificar videos referidos por Day13. Resolver estrategia Asia, 1-jun, HU TALKS, masterclass, Mítico #41/#63.
4. Cerrar inventario de herramientas y configuraciones, gestión de riesgo/SL/TP/BE/parciales/sizing, reglas de M1/M2/M3 y abstención; distinguir definiciones, preferencias y reglas.
5. Inspeccionar integración local, separar ventana de investigación vs autorizada, validar dependencias y pruebas; proteger resultados históricos. No usar reglas 2025 como universales de 2026.
6. Adjudicar eventos B-2026 (último registro 0/6 y 0/35 campos manuales del 25-sep), verificar disponibilidad de datos originales (no asumir ausentes ni disponibles), reconciliar 10s/1m y validar ejecuciones, costes, holdout y paper trading antes de considerar rentabilidad.
## Criterio de cierre
Cada componente debe tener evidencia primaria suficiente, especificación reproducible, implementación inspeccionada cuando corresponda y pruebas pertinentes. Estados INVENTORIED / PARTIAL / SOURCE_CONFIRMED / IMPLEMENTED / VERIFIED / NOT_APPLICABLE / UNRESOLVED según evidencia. No confundir disponibilidad de fuentes, revisión, código y rendimiento. Los 78% global y 85% metodológico comunicados anteriormente fueron estimaciones subjetivas, no resultados de un denominador auditado; no incrementar por cantidad de documentos. El 100% exacto es solo defendible para la cobertura de las 50 pistas de subtítulos. No prometer completar todo en segundo plano; continuar en bloques verificables en cada sesión.

## Continuación — auditoría cruzada Day8/9/11/12/13 (7-dic-2026)
Fuente: biblioteca local oficial YouTube ASR español; reducción de solapamiento de cues solo para lectura, originales intactos. Day8 y 12 lectura textual amplia; Day9 y 11 lectura focalizada (salida inicial truncada, segunda extracción selectiva). Day13 lectura previa. Sin cotejo audiovisual. Todo HISTORICAL_2025_ONLY.
| ID | Fuente / ancla | Evidencia conceptual | Límite de formalización |
|---|---|---|---|
| H25-TR-01 | Day8 gDNUxyVEpdY 02:15–04:37; 06:01–08:32 | HH/HL alcista, LL/LH bajista; cierre adverso del swing protegido, no simple penetración por mecha, es señal de cambio | selección causal de swing y desplazamiento sin umbral |
| H25-TR-02 | Day8 09:48–14:26 | prioriza HTF (4H sobre 1H/15m; 1H sobre 15m; 15m sobre 1m); evita operar rango sin dirección clara; rango LTF puede coexistir con tendencia HTF; AMD como contexto | no inventar voto fijo de temporalidades ni rango cuantitativo |
| H25-ST-01 | Day9 SuJNZM2pzmI 03:27–04:16; 06:38–07:31 | BOS continuación, MSS cambio de tendencia (también usó CHoCH); exige cierre más allá de máximo/mínimo y desplazamiento, no mecha aislada | frase 'cierra por completo' requiere gráfico para distinguir cierre extremo vs cuerpo entero; igualdad y fuerza no especificadas |
| H25-ST-02 | Day9 16:12–18:56; Day8 15:43–17:04 | swing protegido es origen del último extremo que produjo ruptura; pivotes internos no equivalen a MSS externo | excepción histórica: gran desplazamiento previo y ruptura interna pueden permitir retroceso contextual de menor confianza; no convertir en entrada universal ni equiparar a M3 2026 |
| H25-SD-01 | Day11 jqUdIsZNBJY 07:27–09:33; 16:12–17:15 | zona de demanda/oferta en origen de impulso; última vela o conjunto de velas opuestas antes de quiebre; evita reutilizar zona mitigada como preferencia; puede cambiar TF para aclararla | no definir mitigación por primer toque o porcentaje fijo; límites cuerpo/mecha y número de velas pendientes |
| H25-OF-01 | Day11 10:35–13:06; 15:38 | Order Flow propio explicado por gráfico y cambio de respeto de POIs tras cambio estructural; busca reacción y alineación temporal, no programa externo de órdenes | no prueba que jamás utilice order flow externo en otras épocas; separar de delta/footprint |
| H25-LQ-01 | Day12 XBi6gnThEB0 03:16–07:56; 11:10–14:18 | niveles de interés: EQH/EQL, swings, ambos extremos de rango, trendline liquidity; objetivos y SL contextualizados por liquidez; liquidez contraria generada ayuda a escenario | tolerancia EQH/EQL, pendiente/numero de puntos, relevancia y jerarquía no definidos; no inferir órdenes reales por OHLC |
| H25-LQ-02 | Day13 01:04–03:53; 06:41–09:55; 10:28–12:47 | sweep por mecha sin cierre más allá; alineación tendencial y confirmación LTF; un sweep aislado no autoriza reversión | tolerancia, secuencia de confirmaciones exacta y swing protegido pendientes |
| H25-IND-01 | Day13 17:52–22:33; Day11 24:00 | inducement: liquidez generada antes de POI/swing relevante; reacción oferta/demanda y refinamiento LTF; cuerpo como preferencia personal | no asumir requisito universal ni trasladar a 2026 |
No validar las explicaciones causales sobre bancos/instituciones como hechos observados: son el marco narrativo del autor, no evidencia de identidad de órdenes. Ninguna regla se promueve a VERIFIED ni se modifica código. Próximo foco: completar revisión textual Day9/11 donde truncada, cotejo gráfico de los nueve conceptos, Day4 herramientas y Day7 velas; conectar con Day17 y Day28. El denominador global sigue sin cerrar.


## Actualización de repositorio y sincronización GitHub — 7 de diciembre de 2026

**Migración inicial completada y verificada.** Se creó el repositorio privado `Marzza01/nasdaq-strategy-lab` y se importó la historia local saneada a la rama predeterminada `project-main`.

- URL: https://github.com/Marzza01/nasdaq-strategy-lab
- Visibilidad: PRIVATE.
- Rama activa local: `project-main`, con upstream `origin/project-main`.
- Rama activa sincronizada: project-main con origin/project-main; consultar git log -1 para el commit vigente.
- El árbol remoto contiene el código, las pruebas y 1,003 informes rastreados, más el paquete documental v14, el checkpoint y el índice/hash de las 50 lecciones.
- La extracción v14 aporta 59 archivos de documentación, código y pruebas; se preservaron sus versiones históricas/addenda.
- Se incluyó `Fede/Bootcamp_50_Lessons/_tools/build_bootcamp_library.py` para reproducir la biblioteca local cuando se disponga del ZIP fuente.
- Issue #1 de Fede recibió un comentario de migración y alcance.

**Protección de fuentes y datos:**
- El ZIP final del Bootcamp y el ZIP original v14 est?n versionados en GitHub. Las carpetas extra?das VTT/TXT, los ZIP originales de captions de 50/32/10/5 videos, el ZIP de 27 captions IFVG, los datasets Parquet y los 118 bundles permanecen en D:. Los manifiestos y hashes relevantes est?n versionados.
- El ZIP de 27 VTT que estaba en el historial local se eliminó de la historia publicada. Se restauró su copia binaria local desde la rama de archivo y se verificó SHA-256 `17c3536ec42a367903a866a8a9b545a87b0b48823d4583b725bc6d537ecbc9ac`.
- Los datasets Parquet y demás datos de mercado (88 archivos locales en `data/`) permanecen locales; el JSON de metadata de la estrategia definitiva 2026 es el único archivo de esa ruta que se versiona.
- Los 118 Git bundles de respaldo permanecen fuera del repositorio.
- Meme Radar AI, inventario de Windows y otros proyectos de `Proyectos_AI` no se copiaron.
- La carpeta de Descargas no se modific?. Los 43 documentos de Docs Modelo de Fede y los dos MASTER_AUDIT/PROGRESS sueltos se conservaron como snapshot hist?rico ZIP en GitHub; el paquete v14 extra?do sigue siendo la versi?n can?nica activa.
- GitHub Actions sigue desactivado; no hay Git LFS ni servicios contratados. Gasto adicional: $0.

**Ramas locales:**
- `project-main`: rama activa y sincronizada con GitHub.
- `local-archive-master`: conserva el historial anterior sin sanear, incluido el ZIP de captions. Es exclusivamente local y **nunca debe publicarse ni empujarse**.

La carpeta oficial de trabajo sigue siendo `D:\Copia de seguridad HP diciembre 2026\Copia de seguridad HP diciembre 2026\Proyectos_AI\nasdaq-strategy-lab`. El repositorio original no se sustituyó por otra carpeta; se conectó a la rama saneada. El árbol de trabajo debe quedar limpio salvo archivos locales ignorados.

**Acceso del conector GitHub:** la instalación de la aplicación ChatGPT aún no incluye este repositorio entre los repos seleccionados. La sincronización por GitHub CLI ya funciona; para usar el conector GitHub directamente, el usuario debe añadir `nasdaq-strategy-lab` en https://github.com/settings/installations/177407248.


## Auditor?a de completitud de archivos y fuentes ? 2026-12-07

Se complet? una segunda comparaci?n de Proyectos_AI, Downloads, fuentes comprimidas y respaldos Git:

- Los 43 documentos de Downloads/Docs Modelo de Fede tienen equivalentes por nombre en el paquete v14 extra?do. Las versiones de Descargas se conservaron en un ZIP hist?rico junto con los dos MASTER_AUDIT.md / PROGRESS.md sueltos; no se sobreescribi? la versi?n can?nica.
- Se version? el ZIP original v14 y el snapshot de Descargas.
- El ZIP final del Bootcamp se versiona en GitHub. Se verificaron 50/50 VTT y 50/50 TXT por SHA-256; los 50 VTT son byte id?nticos a los del ZIP fuente de 50 videos; total 65,814 cues. El ZIP contiene 105 entradas, 3,513,791 bytes y SHA-256 808cfff647c39ede9544d13ee7a849106a4cc274236f272242e8100f6789d1ea.
- Los cuatro archivos ZIP de captions fueron reconciliados por ID y hash. El archivo de 32 VTT contiene 31 lecciones Bootcamp y un video adicional de estrategia definitiva 2026 (IzV6U0RjU7k). Su VTT raw permanece local conforme a la pol?tica de no versionar el texto completo de esa fuente; metadata y hallazgos est?n versionados.
- Se auditaron 118 Git bundles (1.82 GB): todos los commits de sus refs est?n presentes en el historial local. La ?nica ref no presente como commit es un ?rbol base de captura Codex, no un commit nuevo. No se detect? trabajo exclusivo pendiente de importar.
- El backup de datos del 1-dic pas? integridad. Los datasets locales se inventariaron con hashes; no se subieron Parquet ni replay data. data/marketparquet/sample.zip es una adici?n local posterior al backup del 1-dic.
- Solo se incorporaron activos de NASDAQ Strategy Lab/Fede; Meme Radar AI, inventario Windows y otros proyectos se mantuvieron fuera.

Informe principal: docs/REPOSITORY_COMPLETENESS_AUDIT_2026-12-07.md.


## Descargas audit — 2026-12-07 (segunda fase)
- Inspeccionada la carpeta `Downloads/Docs Modelo de Fede`: 43 archivos.
- Se preservaron 42 documentos, módulos Python, pruebas y addenda en `Fede/Research_Package_v14/Downloads_Addenda_2026-12-07/`, sin sobrescribir las versiones del paquete v14. Se generó `SOURCE_MANIFEST.json` con SHA-256 para los 43 elementos.
- El ZIP original v14 quedó local; no se duplicó en GitHub. Los 42 archivos copiados pasaron un escaneo de patrones de credenciales sin hallazgos.
- Pruebas de los dos módulos añadidos ejecutadas con `unittest`: **40 aprobadas, 0 fallidas**. Pytest no está instalado en el entorno; no se instaló nada adicional.
- Se sincronizaron a GitHub los cambios de investigación locales que ya existían: auditoría Day17 SL/TP, contrato de riesgo v1.2, matriz metodológica v9, cobertura v5, MASTER_AUDIT y PROGRESS.
- Commits de esta fase: `87dea9e` (42 documentos + manifest), `e91ea88` (60 líneas de progreso/auditoría) y `4cd8952` (nuevos entregables Day17 y matrices).
- El directorio de Descargas original no se modificó. Los archivos fuente siguen allí como respaldo.
- Próxima auditoría de migración: inspeccionar los 118 Git bundles externos y los ZIP de captions/market data en `Proyectos_AI` para identificar evidencia o commits únicos que no estén en la rama remota. No subir bundles o ZIP sin inspección; no publicar captions, datos de mercado ni material con derechos si no corresponde.


### Cierre de biblioteca Bootcamp 50/50 y auditoría de bundles — 7-dic-2026

- Verificada en disco la biblioteca ZIP: Fede/Bootcamp_50_Lessons/BOOTCAMP_50_LECCIONES_TRANSCRIPCIONES_2026-12-07.zip.
- ZIP: 105 entradas; 50 VTT originales + 50 TXT con timestamps + 5 índices/manifiestos. Integridad ZIP PASS; ningún archivo de transcripción vacío.
- Índice: 50/50 lecciones, 65,814 segmentos con timestamp. Los 50 hashes VTT y 50 hashes TXT coinciden con el índice. El ZIP fuente 50-video tiene SHA-256 2ce712fd7cfa721d8bb26782b0bbe7132b0d8821708ddcde93b46c1423c488cb; el ZIP final tiene SHA-256 808cfff647c39ede9544d13ee7a849106a4cc274236f272242e8100f6789d1ea (3,513,791 bytes). Ambos coinciden con docs/BOOTCAMP_ZIP_ARTIFACT_MANIFEST_2026-12-07.md.
- Naturaleza: subtítulos automáticos de YouTube en español, no transcripción humana corregida. La disponibilidad del corpus queda 50/50; la revisión ASR y adjudicación visual/metodológica siguen siendo trabajo pendiente por lección. El gate de biblioteca ZIP queda satisfecho, no el gate de auditoría metodológica.
- Auditoría de archivos ZIP externos: los cinco ZIP relevantes (captions 32/50, captions del proyecto 5/10 y respaldo de datos 91 miembros) tienen todos sus miembros byte-a-byte presentes en el repositorio; 0 miembros únicos recuperables. El ZIP de 32 contiene 31 IDs del Bootcamp y un video separado de la estrategia 2026; el ZIP 50 es el corpus completo.
- Git bundles: 118/118 válidos; 243 refs; 117 IDs de commit distintos y un objeto tree; todos los objetos referenciados existen localmente, 0 objetos faltantes. No se importó ni fusionó ningún bundle porque los refs no aportan commits faltantes.
- No se ejecutaron backtests, señales ni cambios de código en esta fase. Los documentos locales de Day15/Day19/Day38 y sus actualizaciones de MASTER_AUDIT/PROGRESS se preservan para su consolidación; no promover reglas históricas 2025 al contrato 2026.


## Continuidad — avance posterior a 7307e19 (7-dic-2026)

- Nuevos informes: auditoría selectiva de código, Day 4 (herramientas) y Day 7 (velas).
- Nuevas matrices: Source Coverage v6 y Methodology Status v10.
- Contrato de riesgo v1.2 actualizado: captions Day15/17/19 disponibles; revisión humana sigue pendiente.
- Corrección en fede_2026_rules.py: el intervalo histórico Asia 08:00–09:30 se conserva para análisis, pero evaluate_trade_gate() lo rechaza como asia_window_unresolved. Nueva función authorized_strategy_window() solo admite NY AM 09:30–11:00 ET.
- Pruebas posteriores: 186 root PASS; 116 v14 PASS; compilación y diff check PASS.
- El guardrail v14 no está integrado en el pipeline raíz. No ejecutar backtest ni promover regla IFVG cuerpo/mecha 2025 a 2026.
- Próxima tarea: auditoría de integración del pipeline raíz B-2026 y revisión de Day 8/9.


## Continuidad — bloqueo del pipeline B-2026 por IFVG — 7-dic-2026

- candidate engine y execution_spec ahora bloquean Asia 08:00–09:30 ET como unresolved.
- Ambos gates también bloquean cualquier candidato/replay porque IFVG cuerpo/mecha sigue sin resolver para 2026; el detector Day 28/2025 es solo proxy histórico.
- review_validation y scenario_replay heredan ambos bloqueos. Los manifiestos y plantillas se conservan como investigación pendiente.
- Sensibilidad IFVG: 11 variantes, 7 cruces de mecha anteriores al cuerpo, hasta 95 minutos; 0 señales y 0 trades.
- 264 filas candidate review (132/132) y 423 execution template (167 Asia/256 NY AM), todas pendientes; no se encontró archivo de adjudicación completada.
- Brecha de unidades: root usa 0.5–0.7 porcentaje; v14 usa 0.005–0.007 fracción Decimal. Conversión percent / 100 obligatoria.
- Pruebas finales de este checkpoint: 193 root PASS y 116 v14 PASS; no backtest.
- Siguiente: resolver IFVG desde fuente primaria 2026; mantener Asia bloqueada; después reconciliar ledger SQLite y adjudicación v14.


## Continuidad — procedencia de reportes B-2026
Se corrigió source_specification en 387 filas de cuatro CSV generados; solo metadata, sin alterar datos ni métricas. Los reportes ya no atribuyen el detector Day 28 a la estrategia definitiva 2026.


## Continuidad — adjudicación IFVG de fuente primaria
La fuente definitiva 2026 disponible en Descript es audio-only y no resuelve cuerpo/mecha. Day 28/2025 tiene captions ASR con cuerpo-cierre explícito, pero no revisión humana completa y un pasaje ambiguo. Se mantiene IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; no abrir backtest.


## Continuidad — cierre de revisión IFVG (7-dic-2026)
- Fuente 2026 disponible en Descript: audio-only, no visual; cuerpo/mecha no especificado.
- Day 28/2025: captions ASR con body-close explícito en 02:44.640–02:49.229 y 12:03.639–12:10.230; ambigüedad en 13:19.839–13:24.360; no human-verified.
- Mantener IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False; backtest bloqueado.
- Regresión: 195 root Fede PASS, 116 v14 PASS; compilación y diff check PASS.
- Siguiente: obtener video/gráficos originales o una declaración primaria inequívoca de Fede; continuar Day 8/9 y reconciliación de risk guard.

## Full active regression - section 236

Validated `2ac67f790b6e589fefe15712094ac05285598c28`: 2272 passed (2120 root, 152 active v14), 324 modules, 66/66 batches, zero failures/errors/skips/expected failures/unexpected successes. Existing Windows venv, warnings-as-errors; no independent clean-clone run. Report: `reports/fede_full_regression_section236_2026-12-10.json`. Matrix v73, all methodological statuses unchanged. Earlier failed regression preserved separately. Next priority: source-bounded B-2026 integration and outstanding VPR/BPR/M3 source evidence; independent market validation remains blocked. No live orders, performance certification, purchase or source promotion. Fabio and Hybrid paused.
