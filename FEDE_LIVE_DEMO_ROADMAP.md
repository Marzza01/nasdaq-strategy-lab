# Fede B-2026: live observation and demo forward testing
User-directed priority, 2026-12-10. Fede only; Fabio and hybrid paused. No real-money order routing, paid subscriptions, or paid credits. No external demo order routing until the sandbox is identified, verified and explicitly configured. No account credentials in the repository. Do not reuse the old A/B/C proxy engine as definitive Fede.

| Gate | Deliverable | Acceptance condition | Current status |
|---|---|---|---|
| 1 | Finalized-bar observer | Strict chronology, identity, causal geometry, 30s and 60s, fail closed | Core implemented, offline tests only |
| 2 | Authorized live feed | Confirm provider, entitlement, cost, dated MNQ contract, exchange and receipt times, delay, warmup and continuity; no delayed feed presented as live | Pending |
| 3 | Reliable observer service | Private persistent event log, deterministic restart/replay, duplicate/gap reconciliation, stale-data and disconnect halt, calendar/rollover, measured processing latency | Pending |
| 4 | Methodology integration | Full HTF and reference-market context where required, M1/M2/M3 conditions, selection, abstention; unresolved items remain explicit | Pending |
| 5 | Internal paper books | Explicit versioned hypotheses, original risk and management rules or declared engineering assumptions, causal simulated fills/costs, independent books | Pending |
| 6 | External demo adapter | Verified sandbox-only endpoint/account allowlist, no live endpoints or credentials in code, idempotent orders, broker simulation reconciliation, emergency halt | Pending |
| 7 | Prospective evaluation | Frozen versions, journal all decisions/rejections/data faults; net P&L, R, drawdown, profit factor, sample count and execution quality; at least 30 new sessions as initial observation target, not proof of profitability | Pending |

Gate 2 and source adjudication are the next priorities. Gate 1 is not a running service. Input kinds synthetic_test, offline_replay and external_unverified are explicitly untrusted. Current observer uses only MNQ finalized bars and existing historical geometry/context comparators. It requires a contiguous 120-minute warmup (preparation label in code is engineering warmup, not the source's 15-minute preparation rule), does not support empty intervals, does not yet reconcile provider sequence numbers, and has no authenticated wall clock, quotes or external feed. Source comparison is separate from performance; no hypothesis selected by profitable outcome. The historical exhaustive audit checkpoint remains preserved but not transferred across changed fingerprints. Existing source blockers and original matrix statuses remain visible.
