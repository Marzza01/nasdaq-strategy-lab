# Fede ? protected-swing evidence packet (section 475)

Date: 2026-12-13. Scope: historical Day47 (2025) top-down source context plus the six already-pending 2026 manual protected-swing cases. This packet is an evidence-navigation aid, not an adjudication.

## 1. Day47 targeted chart review

Source: Fede Bootcamp Day47, ?Top-down an?lisis?, YouTube ID `IBQs-wdBQ6g`, upload date 2025-04-04. Six of the 18 previously sampled original frames were reopened; frame and caption hashes match the existing manifest.

| Video offset | Frame | Source-supported observation |
|---|---|---|
| 02:02 | `day47_000202.jpg` | Visible top-down checklist: Daily Bias, liquidity sweep, POI, structure/continuation, opposing liquidity, IFVG, CISD retest and SMT. |
| 03:08 | `day47_000308.jpg` | Internal low distinguished from external liquidity low. The narrated example rejects a buy after an internal-only sweep without POI reaction/trend alignment. |
| 03:41 | `day47_000341.jpg` | Narrated sequence: high taken, POI reaction, bearish structure break and FVG invalidation. |
| 09:21 | `day47_000921.jpg` | The 1H causal high is described as broken while the 4H trend can remain bearish. |
| 19:31 | `day47_001931.jpg` | Previous-day high is described as a relevant 4H swing high/external-liquidity reference. The displayed MNQ 4H and MES 1H panes are not same-timeframe evidence. |
| 22:16 | `day47_002216.jpg` | Daily previous-low context and a Daily external swing-low objective are discussed. |

The automatic Spanish captions were re-opened over six pinned spans and matched the relevant terms. They are not independently audio-verified. The frames are screenshots, not exported OHLC/chart objects; exact prices and exact swing selection cannot be recovered from them.

### Source interpretation boundary

Day47 supports keeping **internal structure**, **external liquidity**, **causal swing**, and **higher-timeframe trend** as separate review concepts. In particular, a 1H causal swing break can coexist with a bearish 4H context. It does not define a universal pivot width, a protected-high/low formula, or an automatic promotion of an internal break into a 4H trend change. It is historical 2025 context and is not promoted to the definitive 2026 method.

## 2. Six-case candidate bridge

The existing manual protected-swing queue was joined by exact `event_id` to the existing causal swing-break audit. The audit was rebuilt from the current MNQ 1-minute sample and reproduced the committed parent report exactly.

| Date | Direction | Liquidity reference | Decision | Candidate records | Manual status |
|---|---|---|---:|---:|---|
| 2026-06-03 | short | prev_week_high | 09:55 ET | 20 | pending |
| 2026-07-31 | long | prev_week_low | 10:30 ET | 21 | pending |
| 2026-08-07 | short | prev_day_high | 10:00 ET | 20 | pending |
| 2026-09-25 | short | prev_day_high | 10:05 ET | 24 | pending |
| 2026-10-07 | short | prev_week_high | 10:28 ET | 21 | pending |
| 2026-10-14 | long | prev_day_low | 08:47 ET | 21 | pending |

**127 candidate records** were attached to the six exact manual cases. The parent audit contains 151 records; 24 records from the adjacent 2026-09-25 15m IFVG event were deliberately excluded because that event ID is not in the six-row manual queue.

| Candidate sensitivity | Records |
|---|---:|
| 15m, width 1 / width 2 | 24 / 24 |
| 60m, width 1 / width 2 | 24 / 24 |
| 240m, width 1 / width 2 | 23 / 8 |

At the decision cutoffs, the 127 candidate records show 50 with no strict wick breach, 17 wick-only, 43 wick and close beyond on the same bar, and 17 wick then close beyond later. These are candidate-level observations, not trades or source selections. The 240m width-2 inventory is sparse; a missing candidate is not evidence that no swing existed.

### Files

- `reports/fede_protected_swing_candidates_section475_2026-12-13.csv`: 127-row candidate inventory, including pivot/availability time, level, freeze/decision wick and close clocks.
- `reports/fede_protected_swing_cases_section475_2026-12-13.csv`: six-case summary and per-timeframe sensitivity counts.
- `reports/fede_protected_swing_packet_section475_2026-12-13.json`: pinned identities, source observations, counts and scope flags.

## 3. Manual review remains required

The original six-row queue is unchanged. All eight decision fields and three reviewer-evidence fields remain blank. No candidate has been assigned internal/external/causal scope; no Protected High/Low has been selected.

For each case, the reviewer still needs to determine, with source-frame/audio references where available:

1. Higher-timeframe directional context and its availability at the decision.
2. Which relevant external liquidity swing was taken, and whether the candidate structure is internal or external.
3. Whether an NQ/ES SMT existed at that same relevant swing and aligned with the higher-timeframe direction.
4. Whether the structure break and POI/FVG reaction were causally connected.
5. Which high/low Fede actually protected and the stop reference shown.
6. The intended liquidity objective and the separate expiry of SMT confluence versus invalidation of the protected swing.
7. Whether any failed-BOS rule belongs to another mentor; do not attribute it to Fede.

Day26's bearish Protected High and the 2025 checklist's bullish Protected Low remain separate historical examples. Day47 adds top-down context, not a symmetric lifecycle rule. Definitive-2026 confirmation remains open.

## 4. Validation

- Six Day47 frame identities and six caption spans checked against pinned hashes.
- Existing causal audit reproduced exactly.
- Six manual cases joined to 127 candidate records; 24 adjacent 15m records excluded.
- 25 focused tests passed (5 new packet tests plus 20 causal/protected-swing regressions).
- No source selector certified, no manual decision filled, no structure labels, no signals, no backtest trades and no live orders.
- MNQ minute data remains the existing exposed sample; no new data acquisition or independent holdout.

**Disposition:** useful source context and a much more actionable manual review packet, but G1 remains open. Do not promote width 1/2, Day47 hierarchy, or either historical Protected High/Low example into a definitive 2026 detector.


## Source crosswalk update

See Fede_Protected_Swing_Source_Crosswalk_v1_2026-12-13.md and report reports/fede_protected_swing_source_crosswalk_section476_2026-12-13.json. Day47 is SMT/liquidity hierarchy, while the July 2025 checklist is the separate Protected Low example; neither completes the 2026 selector.
