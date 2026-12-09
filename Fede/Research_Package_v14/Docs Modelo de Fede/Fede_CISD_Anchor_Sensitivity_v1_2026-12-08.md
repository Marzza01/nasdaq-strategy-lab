# CISD anchor and chronology sensitivity

Date: 2026-12-08.

## Source boundary

Day 34 (9p50OI_ZkOQ) describes CISD as change in delivery, associated with an OB reference (00:58-01:15), body close beyond the line (01:44-01:51; 05:10-05:36), last opposing candle close or next candle open (03:36-03:57; 05:00-05:10), and potentially an opposing series (02:33-02:44). CISD can precede or occur without a complete CHoCH (05:59-07:07; 09:37-09:54). The 2025 backtesting source QurhLU2tpns (21:06-21:27, 50:35-51:07) corroborates contextual use with liquidity and HTF POI, not a standalone entry. Captions are automatic; exact anchor, candle selection and lifecycle remain unresolved. CISD is not mandatory in the simplified 2025 checklist and is not established as a mandatory definitive-2026 rule. Keep OB geometry, CISD line, IFVG and BOS/CHoCH/MSS separate.

## Existing causal observation reconciliation

Join the 56 frozen anchor rows with the seven existing IFVG variant chronologies (six unique sweep groups). Each event variant has 1m and 5m observations with four engineering anchors. Preserve the later September variant separately. Verify source identities, timezone-aware times, frozen series availability, first close and postfreeze close chronology. The next completed candle open is an engineering sensitivity, not a source-selected anchor.

Of 14 event/timeframe groups, 13 have both last opposing close and next completed candle open available; 12 have unequal prices, one equal, one unavailable. Eight groups differ in first postfreeze close availability or presence among available anchors. Twelve first closes were already observable by the pre-penetration freeze. Neither a renewed close nor a first close before the sweep establishes a fresh CISD.

| First postfreeze observation relative to reclaim availability | Rows |
|---|---:|
| Before reclaim | 0 |
| Same reclaim availability timestamp | 12 |
| After reclaim | 21 |
| Not observed by decision | 22 |
| Anchor unavailable | 1 |

Same availability timestamp is not proof of an intrabar ordering. A close later than reclaim is a timestamp observation, not proof of causal linkage or fresh crossing, valid sweep, displacement, POI or CISD. The comparison does not recompute OHLC or determine whether the series is the one Fede would select. No source-matched original chart adjudication.

Tool: fede_cisd_anchor_sensitivity.py. Report: reports/fede_cisd_anchor_sensitivity_2026-12-08.json. No canonical anchor, CISD detector, expiry rule, signal or backtest authorized. Historical close guard remains unchanged; definitive 2026 applicability blocked.
