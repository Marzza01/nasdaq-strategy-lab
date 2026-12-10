# Liquidity and POI cutoff review - section 185

Date: 2026-12-10. Scope: previously documented M1/M2 gap and POI hypotheses, original source IzV6U0RjU7k. The source's M1 narration describes two highs and a single FVG on the path; it does not specify a numerical pivot width, first-breach rule or reclaim requirement. This checkpoint uses the existing hashed joint geometry and local NQ/MNQ minute data, not a new audiovisual inspection.

## Prefix-only results (New York time)
| Model | Gap formation | Comparator | Cutoff | Close below POI | Both reference highs breached (pairs) | Both reclaimed (pairs) |
|---|---|---|---|---|---|---|
| M1 | 09:26 | Wick observed at bar completion | 09:31 | No | 1/3 | 0/3 |
| M1 | 09:26 | Strict close | 09:33 | Yes | 3/3 | 3/3 |
| M1 | 09:31 | Wick and strict close | 09:33 | Yes | 3/3 | 3/3 |
| M2 | 09:44 | Wick observed at bar completion | 09:46 | Yes | Not evaluated | Not evaluated |
| M2 | 09:44 | Strict close | 09:47 | Yes | Not evaluated | Not evaluated |

M1 at 09:31: high references 09:10 and 09:27 breached; first reclaimed by 09:28, second not reclaimed yet. The 09:30 high exists at cutoff but is not breached until 09:32. At 09:33 all three first breaches and reclaims are observable; only one pair for the earlier gap has that gap formed before both first breach bars, and that pair does not have both width-1 pivots confirmed before breach. No universal combination of those engineering conditions is imposed. Both M1 and M2 first wick comparators share the POI first-contact bar; intrabar order is unknown. The candidate M1 final target and both M2 targets remain ahead and unreached at every respective cutoff. No M2 sweep identity inferred. M3 native 30s remains unavailable.

## Implementation and limitations
Six policy/candidate snapshots per feed, 12 across two correlated feeds; three M1 high-pair combinations at each of four snapshots per feed. Duplicate clock/policy states and correlated instruments are not independent events. Exact input hashes checked; all observations computed from prefixes truncated at the comparator clock, no later bars used by inspect(). Source-selected gap, reference pair and POI remain null. No new trades, signals, backtests or rule promotions. No raw prices published. The result narrows the contextual evidence required to distinguish candidate timings; it is not proof of the actual source choice.

Focused regression: 24 tests, 10 new; includes IFVG packet and joint geometry suites. Last full regression remains 2050 on 56ebab2. B-2026 blocked. Fabio paused. Next: compare target and liquidity selection provenance with original source, including explicit rejected alternatives and prior opportunity history.
