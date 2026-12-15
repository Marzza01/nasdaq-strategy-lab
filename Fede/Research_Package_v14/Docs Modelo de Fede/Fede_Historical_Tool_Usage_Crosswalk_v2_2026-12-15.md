# Fede — contraste de software y metodología, v2 (Section 619)

Fecha: 2026-12-15. Base: [crosswalk v1](Fede_Historical_Tool_Usage_Crosswalk_v1_2026-12-14.md), blob 88d98e5a0b06f28cbd1ca428b352c16c2e520adf, y [matriz v233](Fede_Methodology_Status_Matrix_v233_2026-12-14.md). Complemento: no sustituye las 14 entradas históricas ni sus clasificaciones. Contemporáneo significa declarado en entrevista publicada el 2-oct-2026, no configuración vigente a diciembre.

## Procedencia

Mítico #63, [episodio](https://www.youtube.com/watch?v=W_x4Zg1RBVM), [enclosure documentado](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7744693338), audio local 105:57.01, 101713292 bytes, SHA256 a914697229ae3072b7804cc415d93270292a81fcdda1379a82e791b846e502dd. 14 segmentos ASR contiguos: whisper.cpp base multilingüe, español, seis hilos, sin glosario. [Consolidación Section618](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7749216260). Cobertura de audio completa; sin validación humana auditiva ni audiovisual. Repeticiones e introducción no son fuentes independientes. No autenticar cuentas, fills, beneficios, nombres fonéticos ni cifras ambiguas.

## Cruce de herramientas

| Elemento | Ancla absoluta | Evidencia candidata | Límite |
|---|---|---|---|
| TradingView | 10:13–10:34; 1:14:15–1:14:24 | DECLARED_USE_ASR_CANDIDATE | Móvil y conexión declarados, identidad fonética pendiente. |
| Conexión broker | 10:20–10:27 | DECLARED_FUNCTION_ASR_CANDIDATE | No atribuir Tradovate, NinjaTrader ni Rithmic. |
| Replicador existente | 10:26–10:34; 11:49–12:11; 43:58–44:44 | DECLARED_USE_ASR_CANDIDATE | Líder/46 seguidoras declaradas, preferencia 1x candidata; no igualdad de fills. |
| TradeSyncer | 43:58–44:44 | NAME_ASR_CANDIDATE | Nombre fonético, no confundir con Apex Copier histórico ni replicador anunciado. |
| Tracker | 11:49–12:11; 42:08–42:26 | DECLARED_FUNCTION_ASR_CANDIDATE / ANNOUNCED_SOURCE_CANDIDATE | Separar aplicación utilizada de software propio anunciado; marca y formato sin verificar. |
| Replicador propio | 42:08–42:26 | ANNOUNCED_SOURCE_CANDIDATE | Lanzamiento y especificación no certificados. |
| Bloqueador diario/semanal | 42:26–43:00 | ANNOUNCED_SOURCE_CANDIDATE | Guardrails locales no equivalen a bloqueo broker; ejemplos 500 USD/1% no universales. |
| Apex / fondeo | 46:23–51:12 | DECLARED_CONTEXT_ASR_CANDIDATE | Simulación/Live y condiciones narradas, no vigencia comercial ni cuenta autenticada. |

Resto de entradas v1: TFO, Tradovate, NinjaTrader, Apex Copier, Rithmic, FX Replay, Notion, Forex Factory, Position Size, MetaTrader y replicador MyFundFutures conservan su evidencia histórica. No añadir categorías ni contar funciones anunciadas como integraciones. Categoría 28 DOCUMENTED_ONLY.

## Cruce metodológico

| Tema | Ancla | Contraste / límite |
|---|---|---|
| Sesiones | 06:51–08:09; 27:59–28:05 | Un activo/una sesión ~90 min; horarios ASR ambiguos. No sustituir NY AM 09:30–11:00 / Asia 20:00–21:30 adjudicados. |
| Noticias y abstención | 08:09–09:11 | Compatible con [Section552](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7718764659); no veto diario ni buffer fijo. |
| Riesgo variable | 53:38–54:32; 54:54–55:07 | Compatible con [Section411](https://github.com/Marzza01/nasdaq-strategy-lab/commit/a3902be); selector y escalones no certificados, conservar revisión manual/abstención. |
| PB Trading | 21:29–22:06 | SOURCE_LINEAGE_CANDIDATE; no importar reglas de mentores. |
| Rendimiento | 12:40–13:26; 20:24–20:56; 38:00–40:27; 46:23–51:12 | Separar nominal, drawdown, cuotas, retiros, patrimonio, afiliaciones. Una decisión replicada no son 47 observaciones independientes. |
| Disciplina | 1:41:59–1:42:21 | Priorizar ejecución del proceso, no nuevo presupuesto ni regla de entrada. |

## Trazabilidad SRT

Hashes de registros previos, excepto 607: recalculado directamente del archivo local en Section619. El registro Issue607 omitía una d (63 caracteres); el SHA256 correcto tiene 64. No se recalcularon los otros 13 hashes en esta sección.

| Section | Intervalo s | SHA256 | Registro |
|---|---|---|---|
| 611 | 0–600 | 12ff6361cc061c1a405c7099f00ca1b6d013432bbc07ff403cbb0299ca500d42 | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7747149599) |
| 612 | 600–1200 | 6bc8b5936be091cb89a10f68cf02b9535c3959b8971eedf493904480cdfdc409 | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7748570437) |
| 613 | 1200–1800 | 38051c376cb5f7077656ee11cc2feab583e0088bdae3355444ad2435035dc23f | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7748734369) |
| 614 | 1800–2280 | 808f7c789c62292163a4909bf57833f4f89b8ef5457b04ae34df2759ce9b4080 | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7748797622) |
| 607 | 2280–2580 | f1669d06cb8fddbd489cb34f1606d412fdeac13e3525f86f9c0db6d4074763c4 | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7745151590) |
| 606 | 2580–2700 | 2c4dcc4bc216be00037395f83cf4128bacdb23171122dbbcc8506856a224072e | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7745069551) |
| 606 | 2700–2760 | 0d62cfef52c6fe71120a1a33b8349d7bc9bea64ffc8bd0cecbf804331959914b | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7745069551) |
| 608 | 2760–3060 | f5ada4097eca4bab53f1a7fbefe7504326b1f95367d70adef9a1228e2ac55e86 | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7745202898) |
| 609 | 3060–3360 | aa848ea39c33e53aa9f9aad1576e2a6cc0a2364ab1bd6cb14c0a0bc6faea1595 | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7745262334) |
| 610 | 3360–3960 | 2230f82a6cb9f1a203bab2630841d8cff0eb7bc9420f97eb9fc21ba7e5628d80 | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7745344392) |
| 615 | 3960–4560 | 01b036b420c729c3e9018135494d6a32692f92acb05e00d486b8d066855ac1c8 | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7748978399) |
| 616 | 4560–5160 | df6fcfd81d237d9c9e8e426a35d14b8bde12bf31e55820632de8e6ddf899ca8f | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7749059217) |
| 617 | 5160–5760 | 07e69aa546b7fd39e77d62b383895e74b2fbfd9d5a3e573094a84a10ffeb495e | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7749122193) |
| 618 | 5760–6357.01 | 44c7eb686e65755a455152cdf74ab3b97c1ead6b2851dfd4e39b01c3f046663d | [Issue](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7749216260) |

## Decisión

Sin evidencia discriminante adicional para BPR/IFVG ni muestra original M3. 27 checks técnicos cerrados, tres bloqueos abiertos; estimaciones 80/70/25 sin cambio, no rendimientos. No duplicar lógica ni promover hipótesis. Entrevista #41 candidata, no adjudicada. Solicitud Kibot preparada, no enviada. Fabio/Hybrid pausados. Sin ejecución, compras, código nuevo ni pruebas de software nuevas.
