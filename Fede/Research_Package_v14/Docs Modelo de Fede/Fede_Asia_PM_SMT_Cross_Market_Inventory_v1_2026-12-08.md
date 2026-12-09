# Asia PM cross-market SMT candidate inventory

Date: 2026-12-08. Source-clock window 20:00-21:30 New York. Historical Fede SMT review (4_45yosNbh0, o--7Hb4dloA, auWJG31y8dg; Day26 l568b_-taTY) supports one instrument taking corresponding liquidity while another does not, as context, not a standalone entry. Day26 links expiry to the intended objective. Exact swing correspondence, threshold and definitive 2026 applicability remain unresolved.

## Engineering implementation

Reuse the 152 MNQ first-reclaim references and 1,174 historical IFVG associations, independently reconstructed from raw MNQ prices. Compare each instrument's own corresponding 18:00-20:00 range or complete prior observed session extreme, never compare absolute NQ and ES prices. Strict high/low breach, available at bar close, is not necessarily an intersecting sweep. Use cumulative first breach after reference availability: neither, first only, second only, both or unavailable, at MNQ penetration, reclaim and IFVG availability. Later breaches cannot change earlier states; both means both breached by cutoff, not necessarily simultaneously. No automatic reactivation or direction assignment. No pivot matching, SMT strength, expiry or source validity inferred. MNQ and NQ track the same index and are a consistency comparison, not independent confirmation.

All three instruments have 125/132 contiguous 18:00-21:30 prefixes and 121/132 complete prior observed sessions in common. Whole-prefix completeness is a conservative offline cohort filter; it is not a live input and may exclude an otherwise observable earlier event. Missing coverage is unavailable, not no breach. The 132 operating windows remain complete. No source-matched chart timing, exchange calendar, tick order or execution assumed.

| NQ/ES state | At MNQ penetration | At reclaim | At IFVG association |
|---|---:|---:|---:|
| NQ only | 78 | 71 | 357 |
| ES only | 3 | 3 | 3 |
| Both | 56 | 64 | 736 |
| Neither | 6 | 5 | 5 |
| Unavailable | 9 | 9 | 73 |
| Total | 152 | 152 | 1174 |

74/152 reclaim references and 360/1174 associations show one-sided cumulative breach. Associations share events and are not trades. MNQ/NQ both at 143 reclaim references, MNQ only at nine; this is not a third independent vote. No target adjudicated; cannot establish Day26 expiry.

Tool: fede_2026_asia_pm_smt.py. Detailed local-only inventory data/derived/fede_full_session/asia_pm_smt_inventory.json; only counts and source hashes versioned. No raw prices published. Historical IFVG body-close proxy remains unconfirmed for definitive 2026. No signals or backtests, no legacy gate changes. Next: compare causal swing-based references and then POI/target availability; do not promote fixed-reference divergence into a confirmed SMT rule.
