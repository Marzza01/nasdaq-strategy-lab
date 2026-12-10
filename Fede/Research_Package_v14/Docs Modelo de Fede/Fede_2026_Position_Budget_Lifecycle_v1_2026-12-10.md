# Position lifecycle and session budget reconciliation - section 195

Date: 2026-12-10. Source IzV6U0RjU7k. Reopened original automatic captions; hash d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e matched. At 909-929s the source discusses possible additional contracts and a tighter stop in an illustrated M3, not a mandatory scale-in schedule. At 1072-1088s the speaker describes often moving to break-even at an intermediate extreme distinct from the target. The 1211-1232s trading plan remains separately documented in section 194. No universal partial schedule, exact BE destination, fee treatment or reentry after BE is certified. No independent audio correction.

## Implemented research-only lifecycle
Join existing risk-plan/position reconciliation to the later session budget ledger. Bind declared account scope, prior context and risk-plan hashes, trade identity, later budget digest and cutoff. Require matching session/date/cutoff; match reported trade, opportunity, model, entry clock and evidence availability. Retain blockers if prior opportunity history, execution reports or budget mode changes. A supplied entry consumes a reported slot even when its later ledger link is missing; no broker authentication or actual count inferred. An exit or stop amendment never releases that slot under the conservative engineering policy.

| Supplied lifecycle | Remaining quantity | Session slot |
|---|---:|---|
| Full entry, no exit | Original quantity | Consumed reported |
| Partial exit | Positive remainder | Consumed reported |
| Stop amendment acknowledged | Actual supplied remainder | Consumed reported |
| Full exit at TP/SL/BE/manual reason | Zero | Consumed reported |
| Full exit without reason evidence | Zero | Consumed reported; reason unresolved |

Closure reason is a separate supplied assertion with the last exit clock and available evidence, not inferred from a price match. A nominal break-even fill can still have negative net USD due to fees. No assumed broker protection or implicit partial-entry/scale-in rules. Current join is scoped to a single full MNQ entry and later cutoff within the same source session; cross-session position lifecycle and actual broker/order records remain pending. Account binding is a reviewer assertion, not verified account-wide execution coverage. No actual source lifecycle promoted.

## Validation
51 focused tests passed (11 new), warnings as errors. Includes acknowledged BE after a partial, full exit without reason, nominal BE fees, incomplete/mismatched ledger linkage, late evidence, earlier history preservation, immutable inputs and manifest. No orders, reentry authorization, signals or backtests. Full regression remains 2050 at 56ebab2; 79 added tests since that baseline. B-2026 blocked, Fabio paused. Next: consolidate regression and reconcile master closure matrix before further source adjudication.
