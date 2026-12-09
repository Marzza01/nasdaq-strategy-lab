# FVG/POI selection sensitivity - historical versus definitive 2026

Date: 2026-12-08.

## Source boundaries

Historical 2024 Best Entry Model, 04:44-05:02: change timeframe when multiple competing gaps remain on the path; abstain if none is clear. Five A+ examples, 8S2r0eqPt4g, 04:08-04:23: selected FVG and confirming close must be evaluated on the same timeframe. Day 28 (2025), 07:19-07:50, 09:24-09:37 and 14:41-15:09: single clear FVG toward selected liquidity target, change timeframe when competing gaps remain. These statements are caption-derived historical evidence, not universal definitive-2026 rules.

Definitive 2026, IzV6U0RjU7k, 13:28-13:53: review 1H, 4H and 15m context before lower-timeframe entry. M2 (17:24-17:42) illustrates a 5m FVG POI and 1m IFVG trigger; these are different roles, not a contradiction of historical same-timeframe inversion confirmation. The M2 example mentions a single FVG on the path. It does not establish a general ranking, timeframe priority, gap lifecycle policy or body-versus-wick criterion.

Keep POI context, original FVG/IFVG trigger, and target-path inventory separate. A higher-timeframe POI does not imply that a lower-timeframe close can confirm the inversion of a higher-timeframe FVG. An alternative path timeframe with one counted gap is not automatically a valid trigger.

## Reproducible sensitivity

Input: existing causal target/FVG path inventory of 65 rows, 13 event/target cases, seven candidate variants from six unique sweep groups. Each case has 1m, 2m, 3m, 5m and 15m observations. The audit validates cutoff timestamps and nested lifecycle counts; it does not recompute OHLC or independently verify data upstream. Targets are existing prior-day/week engineering proxies and alternatives, not a complete liquidity universe.

| Count definition | Single gap on original trigger TF (all 13) | No single-gap TF (all 13) | Multiple single-gap TFs (all 13) | Single gap on original trigger TF (7 proxies) |
|---|---:|---:|---:|---:|
| All geometric intersections | 2 | 7 | 0 | 1 |
| Untouched gaps | 10 | 1 | 8 | 6 |
| Not fully filled gaps | 3 | 3 | 2 | 2 |

The candidate timeframe set changes with the count definition in 12/13 cases and 7/7 proxy cases. Ten of 13 cases (six of seven proxies) have at least one single-gap candidate timeframe other than the original IFVG timeframe. A new same-timeframe confirmation review would be required before treating those alternative timeframe observations as trigger candidates under the historical rule. This is not a confirmed 2026 eligibility rule. One target was already touched before the original candidate decision; no automatic target replacement.

## Engineering decision

New tool: fede_b2026_fvg_selection_sensitivity.py. Output: reports/fede_b2026_fvg_selection_sensitivity_2026-12-08.json. The tool compares existing counts, preserves case and sweep identity, and selects no timeframe. All target/visual clarity adjudications remain false. Do not choose the policy with the most candidates, treat geometric overlap as reaction, or count variants as independent trades. The existing Day-28 path gate and B-2026 candidate logic are unchanged.

F01-03 and F01-07 remain PARTIAL. Exact POI geometry, HTF weighting, gap ranking, mitigation/expiry, trigger timeframe selection, definitive 2026 IFVG rule and source-matched replay remain unresolved. Zero signals/backtest trades; no automatic ranking.
