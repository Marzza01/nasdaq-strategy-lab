# Fabio ORB / IVB path audit - source-separated observations

Date: 2026-12-04

## Purpose

The original source review distinguishes two IVB examples and a separate balance/mean-reversion case:

- Model 1: opening range plus fixed opening profile; a profile reload location around the marked value/POC area and an example invalidation below VAL.
- Model 2: breakout and pullback, with executed aggression and price result used as context.
- Balance mean reversion is separate from the two breakout models.

The official vendor specification lists 15/30/60-minute RTH opening-range options, 30 minutes recommended, plus statistical Protection / Ext.Avg / Ext.Std-1 outputs and optional reaction zones. It does not publish the proprietary probability formula or exact trigger.

## What is added

`fabio_orb_path_audit.py` measures the post-range path on causally bounded, signed tick data:

- first strict print beyond the frozen opening-range high/low;
- first later boundary return to/through the corresponding range edge (not a source-qualified retest);
- first exact crossing of POC, VAL and VAH after each directional breakout;
- completed one-minute tape-bar volume, delta and open-to-close price response at each event.

This keeps the observed range-edge return (Model 2 location candidate) distinct from profile-level crossings (Model 1 location candidate). In the sample, the first return occurs in the same one-minute bucket as the breakout for each range duration, so it is recorded as a raw boundary return, not a confirmed pullback/retest. The one-minute effort/result descriptor is an engineering summary, not a source-confirmed candle setting or an absorption label.

## Current one-session observation

The report evaluates the existing NQZ6 2026-11-09 tick sample at a fixed 11:00 ET cutoff for 15-, 30- and 60-minute ranges. This adds a causal event sequence to the prior full-session geometry report; it does not add a new session or a validated trade.

See `reports/fabio_orb_path_audit_2026-12-04.json`.

## Explicit limits

- The source's word "near" does not specify a numeric tolerance; the audit only records exact price-level crossings.
- The 1-minute aggregation is not proven to be Fabio's candle duration.
- No Model 1/2 entry, invalidation, acceptance, stop, target, statistical protection or projection formula is inferred.
- No third-party price-only IVB rule is imported.
- One session cannot support expectancy, parameter choice, or a performance claim.
- No signal, backtest trade, P&L or live order is generated.

## Verification

Run `python -m unittest test_fabio_orb_path_audit test_fabio_syncster_opening_context`.


## Completed-close and post-acceptance path audit - 2026-12-04

A new causal observation separates four events that were previously conflated: (1) first strict tick beyond the frozen opening-range edge; (2) first later tick returning to/through that edge; (3) first completed one-minute bar closing strictly outside the range, available only at the bar end; and (4) first subsequent tick returning to/through the edge after that completed-close availability. Exact POC/VAL/VAH crossings are retained as a separate location family.

The one-minute completed-close test is an engineering acceptance proxy only. It is not a source-confirmed Fabio candle duration, acceptance rule, qualified pullback or entry condition. The post-acceptance return is not automatically a valid retest.

### One-session NQZ6 observation (2026-11-09, cutoff 11:00 ET)

| Opening range | First strict breakout | First immediate edge return | First completed 1m close beyond range (available) | Post-acceptance edge return |
|---|---|---|---|---|
| 15m | 09:45:15.166 | 09:45:15.170 | 09:46 bar; 09:47 available, close 27692.25, delta -85 | None by 11:00 |
| 30m | 10:10:44.447 | 10:10:45.095 | 10:10 bar; 10:11 available, close 27809.75, delta +518 | 10:11:07.400; 7.4s after availability |
| 60m | 10:30:11.469 | 10:30:11.474 | 10:31 bar; 10:32 available, close 27867.75, delta +11 | 10:33:33.136; 93.136s after availability |

All three immediate boundary returns occurred in the same one-minute bucket as the first breakout and before the first completed-close availability. After the close-based proxy, the 15m case did not return to the edge by the cutoff; the 30m case returned 7.4 seconds later and the 60m case 93.136 seconds later. The 60m post-acceptance path subsequently crossed VAH; no post-acceptance POC or VAL crossing occurred in these observations.

The new implementation and report are in fabio_orb_path_audit.py and reports/fabio_orb_path_audit_2026-12-04.json. Sixteen focused ORB/SYNCSTER tests and six source-reconciliation tests pass; the combined 40-test ORB/IVB, vendor-source and completion-gate run is green. No signal, backtest, P&L or live order is generated.

### Remaining evidence boundary

One NQ session cannot validate an ORB/IVB rule. The original sources do not yet specify the 1m candle duration, acceptance/retest qualification, minimum pullback delay/depth, Model 1 profile reload tolerance, exact Model 2 orderflow threshold, entry/invalidation or proprietary IVB Protection/Ext.Avg/Ext.Std-1 formula. These remain explicit blockers.


## Primary-source rule separation - 2026-12-04

The English auto-caption transcript of Fabervaale ENG's 2026-02-17 video now sharpens the two variants. Model 1 is the fixed opening-range profile: in the bullish example, the reload region is between VAL and POC, and acceptance below VAL/candle close below the relevant area is an example invalidation. Model 2 is breakout/pullback orderflow confirmation: aggressive sellers with zero result at POC (absorption) or seller exhaustion with aggressive buyer momentum. No thresholds or candle duration are supplied. The in-range mean-reversion fade is separate from both breakout models. The presenter quotes roughly 65-70% reach for the Protection target and a lower-probability TP2; this remains an author claim, not project validation. The vendor manual independently lists 15/30/60m (30 recommended), Protection, Ext. Avg, Ext. Std-1, Zones and daily bias, but does not disclose calculations.

See reports/fabio_orb_ivb_source_reconciliation_2026-12-04.json. The transcript is an auto-caption mirror; original audio/chart adjudication remains incomplete.


## Model 1 bullish VAL-to-POC location audit - 2026-12-04

The primary-video transcript describes the bullish Model 1 reload area as the region between value-area low and POC, and describes acceptance/candle close below VAL as an example invalidation. The audit now reports this interval separately from Model 2's orderflow path:
- first observed post-breakout print inside the inclusive VAL-to-POC interval;
- first completed one-minute close below VAL after the breakout, reported only as a timeframe-unspecified engineering proxy;
- explicit statement that the reviewed source does not establish short-side symmetry or an exact tick tolerance.

### One-session NQZ6 observation (2026-11-09, cutoff 11:00 ET)

| Opening range | Bullish VAL-to-POC interval | First post-breakout print inside interval | First completed 1m close below VAL |
|---|---:|---|---|
| 15m | 27457.00-27540.00 | None observed | None observed |
| 30m | 27481.25-27540.00 | None observed | None observed |
| 60m | 27602.25-27761.50 | None observed | None observed |

The local profile uses a 68% value-area fraction as an engineering setting; this is not confirmed as Fabio's personal setting. Exact price prints are counted only; no extra tolerance is invented. No observed event in this single session does not establish a universal absence of Model 1 opportunities. No entry, stop, target, trade or P&L is generated.
