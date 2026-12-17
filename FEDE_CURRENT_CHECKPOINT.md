# Fede — checkpoint operativo vigente (16-dic-2026)

Este resumen reemplaza la guía de Section 639 **solo en la rama consolidada**. El historial original permanece en [d1ee734](https://github.com/Marzza01/nasdaq-strategy-lab/blob/d1ee73458a5cc08c9c7d0dfed0b0f41503c750c4/FEDE_CURRENT_CHECKPOINT.md). No es certificación metodológica.

## Referencia técnica
- Rama de trabajo `work/fede-data-integrity-integration`. La ejecución integral corresponde al commit [8e6b710](https://github.com/Marzza01/nasdaq-strategy-lab/commit/8e6b710277838a640ceb0e810750f2abcca2de95). Este checkpoint posterior solo registra los resultados.
- Las ramas `work/fede-scenario-precedence-ui-integration` y `work/fede-section554-candidate` permanecen en d1ee734 como referencias anteriores. No modificar main/project-main ni fusionar ramas por este checkpoint.
- [Matriz v236](Fede/Research_Package_v14/Docs%20Modelo%20de%20Fede/Fede_Methodology_Status_Matrix_v236_2026-12-16.md). Se conservan los 28 estados de v235 y los tres bloqueos formales.
- **5/5 grupos aprobados en Windows**. Pasaron 47/47 módulos y 200/200 métodos distintos (195 propios y 5 importados). Cero omisiones, fallos o errores. Git quedó limpio. [Informe nativo v3](reports/fede_native_acceptance_8e6b710_2026-12-16.json).
- Módulos aprobados por grupo. Bloques 7/7, TP 14/14, SL 12/12, BE FIFO 8/8 y riesgo multiorden 6/6. Se ejecutaron las pruebas originales, incluidas las de Tk y las que usan componentes simulados. No sumar los [resultados parciales](reports/fede_worker_observations_ea53af7_2026-12-16.json).
- [Cobertura subminuto](reports/fede_subminute_tests_8e6b710_2026-12-16.json) verificada aparte con 5/5 métodos. Ocho entradas coincidieron por SHA-256 con el informe versionado. Se reprodujeron las 173.207 barras de 30 segundos y el informe completo. La muestra de noviembre y las series de septiembre a noviembre no cubren la ventana original NQU26 de agosto.
- Para repetir la prueba se requiere una copia limpia del commit elegido, Git, Python con dependencias, pantalla Tk y las muestras locales del [manifiesto](docs/LOCAL_DATASET_MANIFEST_2026-12-07.csv). Ejecutar desde la raíz con una salida nueva fuera del repositorio.

```sh
python -I -B fede_native_acceptance_gate.py --expected-head 8e6b710277838a640ceb0e810750f2abcca2de95 --group all --output ../acceptance.json
```

## Puertas de aceptación — las tres permanecen abiertas

| Categoría formal | Estado | Evidencia requerida para cierre |
|---|---|---|
| 23 Motor B-2026 | BLOCKED_INTEGRATION | M3: entrega autorizada de NQU26 del 20-ago-2026, 08:00–11:00 America/New_York (12:00–15:00 UTC, fin exclusivo), tick o resolución nativa suficiente, identificación de feed/contrato/reloj, permisos y baseline independiente 1m; reconciliación exacta OHLCV y cronología M1/M2, trigger y presupuesto. M1 17-ago: gap elegido y primer trigger aceptado/rechazado, candidatos 09:26/09:31, corte 09:33. M2 19-ago: evidencia de estado M1 anterior a 09:46–09:47 y trigger. Resolver alcance IFVG extremo/mecha/cuerpo, selección, precedencia, abstención y restantes condiciones fuente. La prueba v3 cubre las cinco herramientas. Las futuras reglas adjudicadas requerirán pruebas propias. |
| 10 VPR/BPR | BLOCKED_SOURCE | Explicación primaria inequívoca o ejemplo de solapamiento parcial no contenido, ambos bordes y cierre de formación observables; adjudicar término, pareja, límites, primer contacto, mitigación, invalidación y caducidad. Mantener BPR opcional aislado; no inferir obligatoriedad 2026. Sections631–632: ninguno de los 8 pares locales de los dos casos archivados es discriminante; no repetir mediciones. |
| 24 Validación de rendimiento | BLOCKED_INTEGRATION | Congelar reglas, versión de código, costes, criterios y calendario antes de ver resultados; verificar permiso, procedencia, cobertura y separación de fechas con admisión independiente documentada. Evaluar cohorte cronológica, métricas y incertidumbre preespecificadas. Sections569/589 son borradores, no congelación. Agosto20 es desarrollo incluso con nuevo proveedor. Cero holdout certificado. |

Estimaciones comunicadas 80/70/25 son orientativas, no porcentaje de certificación ni rentabilidad. 0/3 bloqueos eliminados. No aumentarlas por documentos o regresiones.


## Próxima acción material

1. Priorizar evidencia de los tres casos de agosto. El resultado técnico solo cubre las reglas implementadas en el commit probado. No repetir la batería sin un cambio relevante o una necesidad de verificación.
2. Kibot: solicitud de muestra gratuita NQU26 enviada el 15-dic-2026 según confirmación registrada en Issue #1, pendiente de respuesta/entrega. No reenviar ni comprar. Validar procedencia, permisos y cobertura al recibirla. No confundir con muestras fijas del 9-nov; agosto20 sigue siendo desarrollo.
3. Obtener evidencia primaria discriminante de IFVG/BPR de Fede; no repetir búsquedas sin nuevo material. Mantener separadas las variantes históricas y las reglas de 2026. No contactar a terceros en nombre del usuario.
4. Congelar reglas, costes y código antes de admitir holdout independiente; no inspeccionar resultados anticipadamente. Sin certificación, señales u órdenes.

Fabio e Hybrid siguen pausados. Las pruebas usaron una copia temporal en Windows. Los datos privados permanecen en el equipo. Sin compras, Actions, órdenes ni medición de rendimiento.
