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
