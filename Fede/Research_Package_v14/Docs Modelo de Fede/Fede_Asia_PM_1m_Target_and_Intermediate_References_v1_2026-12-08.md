# Asia PM 1m target and intermediate reference coverage

Date: 2026-12-08. Section 128 M1 has a compatible 1m final target; section 127 M2 has separate 1m intermediate and 5m final liquidity references. Previous Asia context includes latest 5/15m pivots and other fixed/prior references, not this 1m inventory. This supplement closes that research coverage omission, not source selection.

## Method

Exact join sections 117 and 121, independently reproduce all historical 1/5/15m strict-close inversion identities and bounds. Current observed 18:00 NY prefix only. Enumerate all strict 1m confirmed high/low pivots using widths 1 and 2, not only latest, with confirmation clock and side. At lower FVG formation and historical inversion decision, retain strictly favorable prices using completed close and only pivots available by cutoff. Group exact price, preserve reference identities (width, pivot, availability). Track first observed touch since pivot candle end and separately since confirmation, including only completed bars before cutoff. Decision refs distinguish known by formation from also favorable at formation. Revalidate archived target state via section 120 helper. Conservatively combine exact prices: a reached reference in either inventory excludes that merged price from all-unreached. No prior-session 1m pivot completeness claimed.

Enumerate strictly intermediate unreached 1m price references between decision close and an archived unreached final candidate that survives the conservative merge. Distinct price only; no nearest-target ranking, no first-intermediate selection, no future touch used, no stop amendment. The pair relation is geometric, not an execution or break-even rule. Historical inversion-conditioned universe, not a live scanner.

## Results

132 dates, 2573 inversion identities. 2537 have directional 1m references; 2490 have at least one all-unreached price (both origin and availability definitions); 2555 at formation. 2281 have new unreached price not present in old price inventory, 10139 such price/inversion associations out of 13358 unreached 1m associations. 441 have an unreached 1m price with at least one newly confirmed reference since formation. Baseline 2551 with unreached prices; conservative merged 2571, 20 new, zero lost. 104 inversions have same-price reach disagreement across old/new reference groups; do not silently erase provenance. 2456 have distinct intermediate/final pairs, 45794 price pairs (not trades). No actual choice, fill or stop change.

## Reproduction and boundaries

fede_2026_asia_pm_1m_target_references.py; local ignored data/derived/fede_full_session/asia_pm_1m_target_references_inventory.json; aggregate reports/fede_2026_asia_pm_1m_target_references_summary_2026-12-08.json. Source hashes and archived linked/unlinked split recorded. No raw prices published. Focused tests cover causal cutoff, direction, reach, strict intermediate relation and exact reproduction. Prior inventories and execution gates unchanged. Full suite not rerun. Next: reconcile source-supported management requirements with the existing execution specification, explicitly distinguish observed intermediate touch, discretionary BE decision and order amendment; no automatic BE rule or further parameter grid without source evidence.
