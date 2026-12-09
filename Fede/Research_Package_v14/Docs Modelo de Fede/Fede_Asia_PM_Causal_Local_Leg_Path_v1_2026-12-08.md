# Asia PM causal local-leg path sensitivity

Date: 2026-12-08. Sections 122-123 distinguish the trigger-inclusive path and illustrative retrospective source-example legs. This experiment does not adjudicate the correct leg or FVG selection.

## Method

Match the 2573 distinct historical strict-close inversion identities across section 117, 121 and 122 inventories; independently recompute identities and trigger bounds. Two pre-inversion snapshots: formation close and inversion candle start. Use the frozen target prices from section 122 at each snapshot; ignore later reach flags. For each cutoff, six latest confirmed pivot proxies (1m/5m/15m, widths 1/2), pivot side equal to prospective reversal direction, and two recovery anchors using the latest completed recovery of references already frozen at formation. Penetration start is unavailable if the latest simultaneous recoveries disagree on that start. No future pivot or recovery availability. Recovery anchor clock is not necessarily the origin of the opposing displacement.

Restrict current-prefix same-TF FVG inventory to complete three-candle formations whose first bar starts at or after the selected anchor. Count full trigger overlap and exact unique-trigger identity along the directional price path. Compare all FVG directions vs opposing-origin direction only and three lifecycle definitions (geometric, untouched, far edge not reached). Reject missing anchors and report when the trigger is outside the selected leg; no fallback or automatically chosen anchor. This is a current-session scope, not a claim that older zones are irrelevant. Historical inversion cohort selection is retrospective; not a live signal scanner.

## Results

| Anchor configuration | Formation: all geometric unique full trigger | Inversion candle start: same |
|---|---:|---:|
| 1m width 1 | 1255 | 341 |
| 1m width 2 | 1239 | 423 |
| 5m width 1 | 349 | 230 |
| 5m width 2 | 291 | 193 |
| 15m width 1 | 151 | 143 |
| 15m width 2 | 77 | 90 |
| Latest recovery penetration | 198 | 103 |
| Latest recovery close | 225 | 115 |

Distinct inversions with any configuration passing this geometric observation: 1697 at formation, 732 at inversion candle start. These are not necessarily the same candidates or targets. Inversion-start 1m width 1 anchor is available for all but excludes the trigger formation triplet in 1815; width 2 excludes in 1480. Higher TF and recovery anchors have missing cases. All detailed counts preserve availability, direction restriction and lifecycle sensitivity. No choosing a configuration based on count.

## Bounded source examples

On the same bounded MNQ samples as section 123, independently test the latest causal low-pivot origin before the bearish inversion candle. M1 2026-08-17: two same-close historical inversions; 1m width 1 picks 09:30 low, confirmed at 09:32, excludes both complete formation triplets; width 2 has no confirmed low in the bounded sample. This does not reproduce the illustrative 09:29 leg. M2 2026-08-19: one same-close inversion; both widths pick 09:42 low, available 09:44/09:45, and retain the 09:42-09:44 triplet. Same-close inversion count is not the full FVG path count. Exact source chart feed and source-selected M1 zone remain unresolved. No fitted leg boundaries, no universal causal leg rule.

## Reproduction

Tool fede_2026_asia_pm_local_leg_path.py; local compact JSON data/derived/fede_full_session/asia_pm_local_leg_path_inventory.json, public aggregate reports/fede_2026_asia_pm_local_leg_path_summary_2026-12-08.json. Reproduce after sections 117, 121, 122 and source examples. Focused tests cover reproducibility, causal anchor availability, recovery ties and complete triplet restriction. Full suite not rerun. No raw prices published, model assignments, signals, fills, backtest or authorization. Next: compare displacement-origin candidates anchored in the preceding completed opposing candle sequence / causal CISD context and revisit source leg evidence. Do not promote historical CISD to a definitive mandatory rule.
