# Metodología de investigación y adaptación — Nasdaq Strategy Lab
Fecha: 2026-11-28

## Prioridad acordada
La fase actual es de investigación financiera: detección de señales, backtesting, contraste y balance de estrategias, y forward testing virtual. No se desarrolla la herramienta definitiva ni se agregan funcionalidades de producto por ahora. El código experimental existente es infraestructura de medición; solo se modifica cuando sea imprescindible para obtener evidencia fiable. MEME RADAR queda intacto. Presupuesto y dinero real: USD 0; no contratar datos, fondeos ni conectar ejecución real sin autorización expresa.

## Validación
- Mantener Fabio (A), Fede (B) e híbrido (C) como hipótesis independientes, con balances virtuales separados. No asumir que replican fielmente a los autores.
- Priorizar 60–90 sesiones históricas sincronizadas, verificar contratos, horarios, integridad y granularidad; no mezclar P&L de NQ y MNQ.
- Congelar reglas antes de evaluar datos cronológicos no vistos. Registrar todas las variantes, incluso las deficitarias. Medir expectativa neta, drawdown sobre equity, costes, deslizamiento, frecuencia, exposición y rachas de pérdidas; evitar sesgos de anticipación y selección.
- Realizar al menos 30 sesiones prospectivas de paper trading una vez disponible una fuente autorizada de datos en vivo. Treinta sesiones son un mínimo de observación, no una garantía de robustez. Exigir también un volumen de operaciones suficiente y resultados resistentes en distintos regímenes.

## Adaptación futura (diseño propuesto, no implementado)
1. Observación continua: registrar contexto de mercado, volatilidad, liquidez/spread, volumen, señales aceptadas/rechazadas, versión de reglas, ejecuciones simuladas y resultado neto. Distinguir fallo de datos, fallo de ejecución y deterioro de la estrategia.
2. Diagnóstico diario: comparar métricas móviles con referencias históricas y por régimen (tendencia, rango, volatilidad). Alertar sobre deriva, datos anómalos o límites de riesgo. No reajustar parámetros por una sola pérdida o un día negativo.
3. Aprendizaje controlado: formular hipótesis de corrección y probarlas en candidatos separados con datos disponibles hasta el momento de decisión, validación walk-forward cronológica y costes realistas. Preservar un tramo de datos no utilizado para seleccionar parámetros.
4. Champion/challenger: mantener la versión vigente congelada y ejecutar candidatos en paralelo en simulación. Solo promover una versión si cumple criterios de riesgo y desempeño predefinidos, con evidencia suficiente y revisión humana durante esta fase. Registrar versión, motivo, datos, métricas y posibilidad de reversión.
5. Protección inmediata: ante datos faltantes, deterioro material o incumplimiento de riesgo, bloquear nuevas entradas virtuales o suspender el modelo afectado. Los límites no pueden relajarse automáticamente para recuperar pérdidas. No martingala, aumento automático de exposición ni modificación de capital real.
6. Separar adaptación operativa intradía (aplicar reglas previamente validadas y suspender cuando corresponda) del aprendizaje de parámetros (fuera del camino de ejecución, en ventanas programadas de evaluación). Si la evidencia no alcanza, conservar versión o abstenerse de operar. No confundir adaptación con garantía de rentabilidad.

## Estado de partida
Último corte confirmado: 73/73 pruebas técnicas, 6/10 hitos de backtesting a nivel prototipo. Persistencia de riesgo entre sesiones implementada en 64c9996, pendiente de validación multisesión amplia. Sin datos en vivo conectados, sin campañas prospectivas y sin aprendizaje autónomo implementado. El número de pruebas de software no mide la rentabilidad ni la precisión de señales.

