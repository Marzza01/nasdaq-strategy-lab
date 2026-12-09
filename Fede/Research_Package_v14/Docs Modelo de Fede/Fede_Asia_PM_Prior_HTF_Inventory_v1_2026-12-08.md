# Asia PM prior-session HTF geometry and observed liquidity

Date: 2026-12-08. Source-confirmed 20:00-21:30 NY clock; 1174 historical body-close IFVG associations. This extends section 113, not a source-adjudicated POI or strategy.

## Scope and chronology

Use the immediately preceding observed session only when all 1380 UTC-aligned minute bars are present. Construct complete 15m, 60m and 240m candles anchored at 18:00 NY, discard incomplete trailing buckets. No cross-session intraday FVG triples. Build Daily FVGs across three adjacent observed full-session rows; an observed incomplete session breaks the triple. This conservative definition excludes shortened sessions and does not validate the exchange calendar or unobserved missing trading dates. Historical Day22/32 daily liquidity concepts are not automatically definitive 2026 rules.

For previous-session FVGs and Daily FVGs, require formation before or at penetration bar start, direction matching the hypothetical reversal, and an observed intersection from penetration to decision. Compare contact and far-edge observations in all available minute bars after formation up to each cutoff. No interpolation or assumption that unavailable minutes contain no activity. First observed contact is not proof of first market contact; far-edge crossing can be a gap and not a fill. Decision close beyond near edge is geometry, not source-confirmed reaction. Prior intraday FVG history is restricted to the previous session; older intraday zones may exist.

Target references: previous full observed session 1H/4H strict pivots, widths 1/2, available only after right bars close; previous calendar week's Mon-Fri extremes only if all five observed sessions are full. This intentionally excludes holiday/short weeks, not a source-defined week filter. Preserve same-price provenance, compare direction to decision close, test observed level reaches after reference availability. No automatic target ranking. An unreached reference is only unreached in the observed bars; data gaps remain. Daily and weekly values never use a still-open current period.

## Results

132 dates, 128 with prior full session and 108 with strict previous week coverage. 31 Daily FVG geometries across the full sample (offline count, not a predictive feature). 1006/1174 associations contact a prior POI; 215 have first observed contact during event and 196 have first observed contact plus decision close beyond near edge. 504 have a contact with far edge not previously observed reached. The 15m/1H/4H/Daily contact counts are 770/423/43/600 respectively, first observed contacts 129/70/15/23. These overlap.

1153 associations have directional prior target references; 1114 have at least one price not observed reached. 5229 grouped price/association references, 3017 with all grouped references not observed reached. These are not independent trades. Prior-session and current-prefix reports overlap and must not be added without matching identities. No chosen POI, direction, target, expiry or visual clarity; no fills, signals or backtest.

Tool: fede_2026_asia_pm_prior_htf.py. Detailed private inventory data/derived/fede_full_session/asia_pm_prior_htf_inventory.json. Aggregate counts and raw file SHA-256 only in reports/fede_2026_asia_pm_prior_htf_summary_2026-12-08.json. 17 targeted tests passed. Full suite not rerun. Next: reconcile current and prior inventories per association, separate exact evidence from unconfirmed M1/M2/M3 conditions, and retain abstention.
