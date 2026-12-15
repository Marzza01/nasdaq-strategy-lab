# Fede — contraste de uso histórico de software y replicación de cuentas (Section 559)

Fecha: 2026-12-14. Alcance: histórico; no certificación de configuración 2026.
Base: inventario de software del 4 de diciembre, revisión primaria de cuentas del 8 de diciembre y matriz candidata v228. No reemplaza ni altera esas fuentes. Rama candidata separada para preservar los dos commits de Section 554 sin promoverlos a la rama de integración.

## Fuentes

- [Inventario histórico de herramientas](../../../FEDE_TOOL_SOURCE_INVENTORY_2026-12-03.md) y [registro estructurado](../../../reports/fede_tool_source_inventory_2026-12-03.json).
- [Revisión primaria de cuentas y copia](FEDE_FUNDING_ACCOUNTS_AND_TRADE_COPYING_PRIMARY_REVIEW_2026-12-08.md).
- [Video hZuUgysaoUw](https://www.youtube.com/watch?v=hZuUgysaoUw): se reabrió el VTT es-orig archivado; 745 cues contados. SHA256 registrado en revisión anterior: 599b4327e98c67fe9f10d6415031c3530b34e84e5537f9fe0c3f9acb6f396f34 (no recalculado en esta sección). Fecha de publicación no disponible en el manifiesto; no etiquetar como 2024 o como configuración vigente.
- Day 4, Day 40, Day 41 e indicador TFO: referencias de inventario anterior, no nueva adjudicación de audio.

## Contraste adicional sobre el VTT reabierto

| Tramo nominal | Observación | Límite |
|---|---|---|
| 00:01:09–00:01:12 | Describe una operación maestra replicada a otras 14 cuentas; resultado correlacionado. | No prueba identidad de fills, cantidades, posiciones ni costes. |
| 00:05:49–00:05:56 | Nombra Apex Copier y dice que es el replicador que usa; otras empresas tienen otros replicadores. | Segunda declaración explícita en la misma fuente, no segunda fuente independiente. |
| 00:07:46–00:07:58 | Explica la réplica de 14 cuentas y conexión de Apex Copier con NinjaTrader; remite a tutoriales externos. | No describe protocolo de sincronización, errores ni configuración exacta. |

## Clasificación por función y evidencia histórica

| Herramienta / entidad | Función | Clasificación histórica | Evidencia de uso actual 2026 |
|---|---|---|---|
| ICT Killzones + Pivots [TFO] | Indicador de sesión y liquidez | Uso personal declarado junio 2025; identidad pública registrada | No verificada |
| TradingView | Gráficos y entrada de órdenes mediante conexión de broker | Preferencia personal histórica (Day 4) | No verificada |
| Tradovate | Broker/conexión | Elección declarada Day 4/40 | No verificada |
| NinjaTrader | Plataforma para replicación | Uso declarado Day 4 y hZuUgysaoUw | No verificada |
| Apex Trade Copier | Replicación | Uso declarado Day 40 y hZuUgysaoUw | No verificada |
| Rithmic | Conexión alternativa | Alternativa descrita, no elección personal en Day 40 | No verificada |
| FX Replay | Replay/backtest | Presentación Day 4 y uso Day 41 | No verificada |
| Notion | Journal | Presentación Day 4 y uso narrado Day 31/38 | No verificada |
| Forex Factory | Calendario | Presentación Day 4, contexto noticias Day 24 | No verificada |
| Position Size | Calculadora | Herramienta nombrada Day 4; editor no identificado | No verificada |
| MetaTrader | Plataforma alternativa forex | Presentación a estudiantes, no uso NQ establecido | No verificada |
| MyFundFutures replicator | Replicación alternativa | Intención de probarlo Day 40, no prueba de uso | No verificada |
| TradeSyncer | Replicación alternativa | Referencia secundaria en inventario | No verificada |
| Prop firms | Cuentas de evaluación/fondeo | Apex en ejemplos históricos, otras firmas exploradas o referidas; no software de señales | No verificada |

Las 14 filas corresponden a las 14 entradas del inventario previo; no son 14 herramientas de señales ni un conteo de integraciones verificadas. La separación explícita entre uso, presentación, alternativa y evidencia secundaria impide promover una herramienta al stack operativo sin fuente suficiente.

## Implicaciones de integración local

El flujo histórico distingue análisis, conexión de broker, replicación, dimensionamiento, journal y calendario. Las herramientas locales de geometría, riesgo y journal ya implementadas pueden revisar sus funciones de manera independiente, pero no equivalen a paridad con el software de terceros. La réplica de una decisión no debe contarse como decisiones M1/M2/M3 independientes; tampoco debe asumirse igualdad de ejecución entre cuentas. Estas son restricciones de diseño de auditoría, no reglas atribuidas a Fede.

Para una futura conciliación manual de copia, se requerirían identificadores anonimizados de decisión y cuenta, contrato, lado, cantidades y fills reportados, reloj, comisiones, rechazos y cierres. No hay especificación fuente suficiente para implementar un copiador ni un modelo universal de trailing drawdown. Ningún acceso, cuenta, compra, licencia, orden, transmisión o backtest se autoriza con esta revisión.

## Estado

Categoría 28 permanece DOCUMENTED_ONLY. Se amplía el vínculo entre dos referencias primarias históricas para Apex Copier/NinjaTrader, no se cierra la categoría ni se modifica el conteo de 28 categorías. Configuración, versión, latencia, permisos, tratamiento de rechazos y reglas actuales pendientes. Los cuatro errores históricos de Section 556 siguen abiertos. Sin cambios de código ni nuevas pruebas ejecutadas; rama principal y rama de integración intactas.