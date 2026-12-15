# Fede — contraste de variantes de entrada por versión (Section 560)

Fecha: 2026-12-14. Categoría 25, PARTIAL. Base: matriz candidata v228, Section 559 y auditorías primarias existentes. No es una especificación operativa ni sustituye las fuentes.

## Fuentes consultadas

- [Tres entradas y cuatro confirmaciones 2024](../../../FEDE_2024_IFVG_ENTRY_TYPES_AND_A_PLUS_CONFIRMATIONS_PRIMARY_REVIEW_2026-12-04.md): g_2-xiQZVOs y bCt1oslhvY4; revisión ASR previa.
- [Estrategia 2025](FEDE_2025_BEST_DAY_TRADING_STRATEGY_PRIMARY_REVIEW_2026-12-08.md): tbkXsppmGcU; revisión ASR previa, no adjudicación visual independiente.
- [Continuación y Rebalance junio 2025](FEDE_2025_TWO_ENTRY_METHODS_AND_REBALANCE_PRIMARY_REVIEW_2026-12-08.md): b3J2WrpJVa8; VTT reabierto (2053 cues), diez frames anteriormente verificados, no nueva adjudicación de frames.
- [Tutorial julio y dos modelos agosto 2025](../../../FEDE_2025_IFVG_PRIMARY_REVIEW_2026-12-04.md): VKhWcTvovCc y 4pTAGalGa9U; VTT reabiertos (1457 y 1035 cues). En esta sección se contaron los cues y se contrastaron ventanas, no se recalcularon hashes ni verificó audio humano.
- fede_ifvg_version_scope.py y su auditoría Section 206: alcance del comparador IFVG previamente documentado. No se repite la comparación de geometría.

## Catálogo contextual, no equivalencias

| Fuente / versión | Contexto de entrada | Referencia SL | Objetivo / límite |
|---|---|---|---|
| Abril 2024, entrada 1 | Bias HTF, ruptura 15m, retroceso descuento con POI e IFVG LTF | Mínimo relevante (ejemplo long) | Swing high; variante de toma menor de liquidez |
| Abril 2024, entrada 2 | Barrido de swing de Londres durante NY, continuidad, IFVG 2m en ejemplo | Vela generadora del IFVG | Equal highs / swing 15m; sesión y timeframe del ejemplo |
| Abril 2024, entrada 3 | CHoCH 15m, retroceso incluso fuera de descuento en ejemplo, toma de liquidez y reacción FVG, IFVG LTF | Swing o vela IFVG | Liquidez relevante; ejemplo 3m |
| Estrategia 2025, tbkXsppmGcU | Bias y liquidez HTF, reacción POI, continuación IFVG; preferencia por camino de un gap | Actualización narrada: debajo de vela creadora IFVG | Swing relevante, obstáculos y R:R contextual |
| Mismo vídeo, variante | Reacción o retroceso FVG cuando IFVG no ofrece R:R adecuado | Vela creadora FVG | No confundir disparador FVG con cierre IFVG |
| Junio 2025, método 1 | PDCC/DOL, reacción POI, sweep, continuidad, IFVG; CISD/retest/SMT contextual | No universal | Swing cercano, ejemplos 5m/15m |
| Junio 2025, método 2 | Barrido relevante, reacción POI, IFVG y recorrido claro de rebalance | Swing protegido o vela IFVG | Ineficiencia 5m / swing cercano; potencialmente contra tendencia |
| Julio 2025, tutorial | Barrido, cierre invalidante IFVG, bias y un gap en camino | Preferencia explícita por último mínimo en ejemplo long; cuerpo de vela creadora como alternativa | Liquidez próxima, variable |
| Agosto 2025, continuación | Dragon Liquidity seleccionada, toma contraria, reacción FVG HTF y liquidez interna + IFVG LTF | No fórmula universal | Camino sin obstáculo hacia objetivo elegido |
| Agosto 2025, rebalance | Objetivo diario alcanzado tras acumular liquidez e ineficiencias, reacción POI y liquidez interna + IFVG | No fórmula universal | Primera ineficiencia de al menos 5m en explicación |

Las diez filas son contextos de enseñanza (incluyen revisiones y alternativas), no diez modelos mutuamente excluyentes. Etiquetas numeradas de abril 2024 y junio 2025 no son IDs M1/M2/M3 de 2026.

## Contraste directo de tres ventanas de captions

| Video / ventana | Observación delimitada | Consecuencia para la auditoría |
|---|---|---|
| b3J2WrpJVa8, 34:45–35:12 | Presenta continuación como primera opción; si falta, rebalance cuando exista; si ninguno existe, no operar. | Jerarquía histórica, no prueba de que ausencia de continuación sea condición suficiente. No deducir cuándo se declara ausente. |
| 4pTAGalGa9U, 09:20–10:50 | Explica el rebalance tras alcanzar Dragon Liquidity (ej. London High o PDH/PDL) dejando ineficiencias y liquidez; busca reacción HTF, toma interna e IFVG hacia primer FVG mínimo 5m. También comienza explicándolo si no hay continuación. | La exposición de agosto aporta condiciones específicas adicionales; no se afirma que junio las excluyera ni que agosto sea una sustitución universal. Separar objetivo previo alcanzado del objetivo posterior del rebalance. |
| VKhWcTvovCc, 13:50–14:13 | Tras cierre de la vela, menciona stop bajo último mínimo o cuerpo de vela creadora del IFVG, declara preferir último mínimo y aclara que la ubicación varía. | No confundir cuerpo de la vela con su extremo; no convertir la preferencia de julio en regla obligatoria ni ignorar la referencia distinta de tbkXsppmGcU. |

## Decisiones de integración y próximos criterios

- Conservar la versión de fuente, contexto y referencia de objetivo y stop seleccionados en cada expediente. No inferir orden temporal de sweep/BOS cuando la fuente de abril permite ambos órdenes.
- La ausencia de una confirmación como paso numerado en una checklist posterior no prueba su prohibición ni obligatoriedad. No fusionar la checklist larga/corta de junio con las cuatro confirmaciones de abril.
- Si se revisa un caso de agosto, conservar por separado el objetivo diario ya alcanzado, el POI de reacción y el destino de rebalance; no aplicar esta estructura automáticamente a junio ni a M3 de 2026.
- Próxima adjudicación con evidencia discriminante: delimitar cómo declara Fede alcanzado el objetivo diario, cuáles ineficiencias permanecen pendientes, selección del primer FVG, rango del cuerpo/extremo del stop y cuándo una continuación deja de ser candidata. Sin audio/visual adicional no se cambia el detector ni se añade un gate obligatorio.
- No duplicar los comparadores existentes de IFVG ni la revisión de riesgo/objetivos local. No se creó algoritmo de entrada, señal, orden o backtest. El estado definitivo 2026 no cambia.

## Estado

Se preservan las 28 categorías y el estado PARTIAL de categoría 25. Los cinco documentos previos y las ventanas VTT reabiertas son fundamento de esta consolidación, no certificación nueva de las reglas. 21 checks publicados; candidato 22 y cuatro errores históricos pendientes. No nuevas pruebas ejecutadas ni cambios de producción. Rama candidata independiente; main/project-main e integración intactos.
