# Source-directed tooling extension - 2026-11-30

Fabio source: https://www.chartfanatics.com/strategies/auction-market-strategy
Public playbook reviewed: continuation out of balance, failed breakout reversion,
profile anchored to displacement leg, execution aggression at a relevant LVN,
return to balance POC in reversion. The exact anchor selection, significant LVN,
aggression thresholds and discretionary exits remain unverified; the continuation
example also describes a flow-based exit, so no single universal target inferred.
Course outline: https://worldclassedge.app/student-area/the-complete-order-flow/intro
Profile framing, IVB, candle profiles, big trades, tape speed, delta profile,
NASDAQ Effort. Outline only, not access to full lessons.

Implemented explicit interval profiles, causal cutoff, volume/delta per tick,
local minima descriptors and tape-per-second counts. Tested on one NQ/ES session.
The seven session cutoff profiles per market are tooling checks, not selected impulse
legs. Active seconds omit seconds with no prints; timestamps are feed receipt.
No resting orders or participant identity inferred. No strategy signals.

Fede: local rulebook references 1/2/3m execution and 15/30m intermediate context.
Added 2/3/30m bars from historical 1m MNQ/NQ/ES data with completeness flags.
No automatic setup selection, no source examples adjudicated. This is not proof
of faithful entry logic. Full strategy backtest remains blocked by missing labels
and numerical specs. No costs changed; Mixto remains research-only.

