# Fede — checkpoint operativo vigente (Section 639)

Fecha: 2026-12-15. Este resumen sustituye las indicaciones de reanudación antiguas de CONTINUITY.md y FEDE_CONTINUIDAD_2026-12-07.md, que se conservan como historia. No es una certificación de la estrategia.

## Referencia técnica
- Base de código verificada: [e8d4eec](https://github.com/Marzza01/nasdaq-strategy-lab/commit/e8d4eec879aef18827d11d047cd19c1bcbbb7be7), Section 638.
- Ramas funcionales: `work/fede-scenario-precedence-ui-integration` y `work/fede-section554-candidate`. Verificar ambos HEAD antes de cualquier cambio. No modificar main/project-main ni sustituir el checkout local.
- [Matriz maestra v234](Fede/Research_Package_v14/Docs%20Modelo%20de%20Fede/Fede_Methodology_Status_Matrix_v234_2026-12-15.md): 28 categorías (17 PARTIAL, 6 MANUAL_REVIEW_IMPLEMENTED, 2 BLOCKED_INTEGRATION, 1 BLOCKED_SOURCE, 1 SOURCE_CLOCK_VERIFIED, 1 DOCUMENTED_ONLY). Sin promociones. 27 checks técnicos locales cerrados.
- Regresión ampliada Section635: [327/327 en 28 módulos](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7750627954), código b8b41fa, 131 archivos Python coincidentes, no suite global.
- Section638: [25/25 pruebas específicas](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7750876583) con -W error, código e8d4eec; 10 identidades históricas excluidas (5 nuevas referencias de inventario), 132 fechas explícitas y envolventes conservadoras. El inventario no es exhaustivo; ningún holdout admitido. No sumar ambas baterías como pruebas únicas ni atribuir 327 al último commit.
- Section602: [ruta Kibot probada con ticks sintéticos](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7744239981); sin cinta original. Section630: [linaje DodgysDD](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7750176583) apoyado por captions, no herencia automática. Section636: [replicador declarado históricamente](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7750777738), nombre exacto pendiente de imagen/audio. Sin reglas nuevas.

## Puertas de aceptación — las tres permanecen abiertas

| Categoría formal | Estado | Evidencia requerida para cierre |
|---|---|---|
| 23 Motor B-2026 | BLOCKED_INTEGRATION | M3: entrega autorizada de NQU26 del 20-ago-2026, 08:00–11:00 America/New_York (12:00–15:00 UTC, fin exclusivo), tick o resolución nativa suficiente, identificación de feed/contrato/reloj, permisos y baseline independiente 1m; reconciliación exacta OHLCV y cronología M1/M2, trigger y presupuesto. M1 17-ago: gap elegido y primer trigger aceptado/rechazado, candidatos 09:26/09:31, corte 09:33. M2 19-ago: evidencia de estado M1 anterior a 09:46–09:47 y trigger. Resolver alcance IFVG extremo/mecha/cuerpo, selección, precedencia, abstención y restantes condiciones fuente; aceptación de integración pertinente. |
| 10 VPR/BPR | BLOCKED_SOURCE | Explicación primaria inequívoca o ejemplo de solapamiento parcial no contenido, ambos bordes y cierre de formación observables; adjudicar término, pareja, límites, primer contacto, mitigación, invalidación y caducidad. Mantener BPR opcional aislado; no inferir obligatoriedad 2026. Sections631–632: ninguno de los 8 pares locales de los dos casos archivados es discriminante; no repetir mediciones. |
| 24 Validación de rendimiento | BLOCKED_INTEGRATION | Congelar reglas, versión de código, costes, criterios y calendario antes de ver resultados; verificar permiso, procedencia, cobertura y separación de fechas con admisión independiente documentada. Evaluar cohorte cronológica, métricas y incertidumbre preespecificadas. Sections569/589 son borradores, no congelación. Agosto20 es desarrollo incluso con nuevo proveedor. Cero holdout certificado. |

Estimaciones comunicadas 80/70/25 son orientativas, no porcentaje de certificación ni rentabilidad. 0/3 bloqueos eliminados. No aumentarlas por documentos o regresiones.

## Próxima acción material

1. Obtener muestra gratuita personalizada de [Kibot](https://www.kibot.com/custom-order.html) con permiso de investigación y cobertura solicitada, sin compra. El titular debe solicitarla con nombre/email elegido o adjuntar exportación autorizada. Petición aún NO enviada, archivo NO recibido. No confundir muestras fijas del 9-nov con M3 de agosto.
2. Obtener fuente primaria discriminante de Fede sobre IFVG y BPR, idealmente acompañada de ejemplo completo y reloj. No contactar en nombre del usuario sin autorización y canal definido.
3. Si llega un insumo, validar identidad y alcance antes de leer o promover. Si no llega, mantener los bloqueos explícitos; solo corregir defectos reproducibles y pertinentes, no repetir búsquedas, transcripciones, geometrías ni regresiones sin cambios.
4. Preparar validación independiente únicamente tras congelación y admisión, no inspeccionar precios de candidatos holdout por anticipado.

Fabio/Hybrid pausados. Presupuesto adicional $0. No órdenes, backtest de rendimiento, GitHub Actions ni servicios pagados. Desktop Commander exclusivamente si hace falta para pruebas/recuperación autorizada. Issue #1 mantiene la auditoría y el historial por sección.
