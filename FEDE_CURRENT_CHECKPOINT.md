# Fede — checkpoint operativo vigente (16-dic-2026)

Este resumen reemplaza la guía de Section 639 **solo en la rama consolidada**. El historial original permanece en [d1ee734](https://github.com/Marzza01/nasdaq-strategy-lab/blob/d1ee73458a5cc08c9c7d0dfed0b0f41503c750c4/FEDE_CURRENT_CHECKPOINT.md). No es certificación metodológica.

## Referencia técnica
- Rama de continuación: `work/fede-data-integrity-integration`. Base de código y pruebas: [614a96a](https://github.com/Marzza01/nasdaq-strategy-lab/commit/614a96af2688e79d896450855a04e32cfce6a6e1). El presente cambio es documental; no atribuir pruebas a su nuevo SHA. Verificar HEAD real antes de ejecutar.
- Las ramas `work/fede-scenario-precedence-ui-integration` y `work/fede-section554-candidate` permanecen en d1ee734 como referencias anteriores. No modificar main/project-main ni fusionar ramas por este checkpoint.
- [Matriz v235](Fede/Research_Package_v14/Docs%20Modelo%20de%20Fede/Fede_Methodology_Status_Matrix_v235_2026-12-16.md): 28 categorías; 1 SOURCE_CLOCK_VERIFIED, 6 MANUAL_REVIEW_IMPLEMENTED, 17 PARTIAL, 1 DOCUMENTED_ONLY, 2 BLOCKED_INTEGRATION, 1 BLOCKED_SOURCE. 27 checks técnicos históricos, 11 correcciones/refuerzos, sin promociones.
- Cinco capacidades candidatas: cronología de bloques, TP, SL, BE FIFO y riesgo multiorden. 5/5 con SQLite aislado, 0/5 aceptación integral. [59/59 métodos aislados](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7762080798) corresponden a entornos con adaptadores/productores simulados, no a aplicación completa.
- [Puerta nativa ampliada](https://github.com/Marzza01/nasdaq-strategy-lab/issues/1#issuecomment-7762271727): 47 módulos únicos (7/14/12/8/6), 6/6 métodos propios del ejecutor reportados; los 47 módulos originales todavía no ejecutados conjuntamente. No sumar baterías históricas ni transferir sus resultados a HEAD nuevo.
- El 16-dic se comprobó de nuevo que git ls-remote falla por DNS github.com en el entorno de ejecución. El conector GitHub permite leer archivos/commits pero no demuestra disponer de una copia ejecutable. No se ejecutaron pruebas nuevas en esta reconciliación.
- La regresión 327/327 (b8b41fa) y las 25/25 específicas (e8d4eec) de Section 639 siguen siendo antecedentes, no evidencia de aceptación actual.

## Puertas de aceptación — las tres permanecen abiertas

| Categoría formal | Estado | Evidencia requerida para cierre |
|---|---|---|
| 23 Motor B-2026 | BLOCKED_INTEGRATION | M3: entrega autorizada de NQU26 del 20-ago-2026, 08:00–11:00 America/New_York (12:00–15:00 UTC, fin exclusivo), tick o resolución nativa suficiente, identificación de feed/contrato/reloj, permisos y baseline independiente 1m; reconciliación exacta OHLCV y cronología M1/M2, trigger y presupuesto. M1 17-ago: gap elegido y primer trigger aceptado/rechazado, candidatos 09:26/09:31, corte 09:33. M2 19-ago: evidencia de estado M1 anterior a 09:46–09:47 y trigger. Resolver alcance IFVG extremo/mecha/cuerpo, selección, precedencia, abstención y restantes condiciones fuente; aceptación de integración pertinente. |
| 10 VPR/BPR | BLOCKED_SOURCE | Explicación primaria inequívoca o ejemplo de solapamiento parcial no contenido, ambos bordes y cierre de formación observables; adjudicar término, pareja, límites, primer contacto, mitigación, invalidación y caducidad. Mantener BPR opcional aislado; no inferir obligatoriedad 2026. Sections631–632: ninguno de los 8 pares locales de los dos casos archivados es discriminante; no repetir mediciones. |
| 24 Validación de rendimiento | BLOCKED_INTEGRATION | Congelar reglas, versión de código, costes, criterios y calendario antes de ver resultados; verificar permiso, procedencia, cobertura y separación de fechas con admisión independiente documentada. Evaluar cohorte cronológica, métricas y incertidumbre preespecificadas. Sections569/589 son borradores, no congelación. Agosto20 es desarrollo incluso con nuevo proveedor. Cero holdout certificado. |

Estimaciones comunicadas 80/70/25 son orientativas, no porcentaje de certificación ni rentabilidad. 0/3 bloqueos eliminados. No aumentarlas por documentos o regresiones.


## Próxima acción material

1. Con copia original completa, dependencias instaladas y display disponible, ejecutar la puerta nativa en serie; empezar por blocks (7 módulos), luego take_profit, stop_loss, break_even y multi_order_risk. Registrar SHA real, JSON y causas de fallos. Un grupo aprobado no certifica todos. Ejemplo desde raíz limpia, sin instalar ni descargar desde el ejecutor:

   ```sh
   python -I -B fede_native_acceptance_gate.py --expected-head FULL_SHA_VERIFICADO --group blocks --output RUTA_NUEVA_FUERA_DEL_REPO.json
   ```

   Sustituir ambos marcadores por valores reales; para aceptación integral usar `--group all`. No usar una salida ya existente. El informe debe acreditar ejecución original y checkout limpio; no reemplazar pruebas nativas por simulaciones.
2. Kibot: solicitud de muestra gratuita NQU26 enviada el 15-dic-2026 según confirmación registrada en Issue #1, pendiente de respuesta/entrega. No reenviar ni comprar. Validar procedencia, permisos y cobertura al recibirla. No confundir con muestras fijas del 9-nov; agosto20 sigue siendo desarrollo.
3. Obtener evidencia primaria discriminante de IFVG/BPR de Fede; no repetir búsquedas sin nuevo material. Mantener separadas las variantes históricas y las reglas de 2026. No contactar a terceros en nombre del usuario.
4. Congelar reglas, costes y código antes de admitir holdout independiente; no inspeccionar resultados anticipadamente. Sin certificación, señales u órdenes.
5. Mientras no exista entorno de ejecución original, priorizar dependencias externas y defectos reproducibles; no multiplicar ejecutores, pruebas simuladas o documentos como sustituto de aceptación real.

Fabio/Hybrid pausados. Sin compras, Actions ni ejecución remota en esta reconciliación. Issue #1 registra el historial; objetivo 28/28 solo con fuente, implementación y aceptación.
