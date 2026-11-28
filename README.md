# Nasdaq Strategy Lab

Investigación de tres hipótesis independientes: A (Fabio / perfil y flujo), B (Fede / IFVG e invalidación con filtro SMT) y C (híbrido). Los modelos actuales son proxies experimentales, no reproducciones verificadas de las reglas de sus autores.

## Estado al 2026-11-28
- 132 sesiones sincronizadas ES/NQ/MNQ de 09:30 a 11:30 ET, con 120 barras de un minuto por instrumento y sesión.
- Validador de integridad: cero duplicados, nulos, OHLCV inválidas y precios fuera de tick; metodología de rollover del proveedor aún no documentada.
- Evaluación de cuatro variantes B: ninguna rentable en la muestra completa. B base + SMT: 349 operaciones, PF 0,792, neto simulado -$1.872,50.
- Diagnóstico marginal SMT: señales aceptadas con expectativa -$6,74 frente a -$3,97 de rechazadas en B base; intervalo por sesión incluye cero. Los shorts aceptados del B base fueron particularmente débiles (-$9,44 por evento), sin evidencia suficiente para cambiar dirección o reglas.
- Auditoría de fuentes de Fede: IFVG confirmado como concepto central en su canal oficial; reglas completas de DOL, CISD, sesgo superior, horarios y gestión aún no extraídas de material primario.
- 91 pruebas técnicas; el número de pruebas no mide rentabilidad.
- Sin feed en vivo, sin broker, sin órdenes y sin dinero real.

## Comandos
```powershell
py -3 market_data_audit.py
py -3 fede_smt_full_sample.py
py -3 smt_marginal_value.py
py -3 -m unittest discover -q
```

## Límites
OHLCV no contiene lado agresor, bid/ask ni profundidad. Los fills son aproximados y el proveedor no identifica en la página pública los contratos fechados ni el ajuste de rollover del sample. Los resultados no son expectativas de ingresos ni garantías futuras. No comprar datos ni conectar ejecución real sin autorización expresa.
