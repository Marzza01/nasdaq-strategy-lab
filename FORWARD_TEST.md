# Forward testing

## Estado actual (2026-11-28)
No hay feed en vivo autorizado ni campañas prospectivas activas. Los scripts de paper trading se han probado en replay/smoke tests con sesiones históricas ya conocidas; esto no equivale a paper trading en tiempo real.

## Requisitos antes de iniciar una campaña
1. Seleccionar una fuente de datos autorizada y confirmar su licencia, retraso, cobertura y coste. No comprar ni contratar sin autorización expresa.
2. Identificar contratos fechados y reglas de rollover; validar timestamps, zonas horarias, sesiones y continuidad.
3. Obtener para Fabio datos de operaciones con lado agresor y, si se pretende medir absorción pasiva, BBO/profundidad.
4. Congelar por separado versiones de A, B y C y sus libros virtuales; no mezclar NQ y MNQ.
5. Añadir reconciliación de huecos, reconexión, duplicados, reinicios, sesión/roll y persistencia del libro.
6. Completar al menos 30 sesiones prospectivas de paper trading y una muestra suficiente de operaciones en distintos regímenes. Treinta sesiones son un mínimo de observación, no una garantía.

Los resultados históricos de 132 sesiones son exploratorios y no sustituyen una prueba prospectiva. No se habilitan órdenes de broker ni dinero real.


## Sample externo de abril ya consumido - 2026-11-29

El sample publico MarketParquet del 6 al 10 de abril se utilizo para auditar dos proxies B sobre MNQ OHLCV. No contiene delta ni contratos fechados, no prueba el modelo A ni el hibrido C y no es la estrategia completa de Fede. Al haberse inspeccionado, no debe reutilizarse como holdout intacto. Ver APRIL_B_PROXY_EXTERNAL_AUDIT_2026-11-29.md.
