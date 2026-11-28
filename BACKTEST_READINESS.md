# Backtest readiness checkpoint — 2026-11-28
Rubric: ten equally weighted milestones. Six completed at prototype level (60% by milestone count only, not effort, accuracy or probability of profit). Proposed engineering rubric, not a previously agreed project estimate.

| Milestone | Status | Evidence / acceptance gate |
|---|---|---|
| Local historical ingestion and basic integrity | Done, sample scope | Existing NQ/ES trades and MNQ OHLCV; imported sample tests. External Databento export still unverified. |
| A independent signal prototype | Done, experimental | amt_migration, amt_rejection, amt_absorption |
| B independent signal prototype | Done, experimental | IFVG and SMT variants |
| C independent signal prototype | Done, experimental | hybrid_replay |
| Chronological replay and estimated fees/slippage | Done, sample scope | tick_execution, multi_paper; next-bar decisions |
| Risk and closed-trade stress prototypes | Done, sample scope | funding_screen, risk_stress, risk_paper |
| Broad synchronized outright trade coverage | Open | >=60 distinct matched sessions including aggressor side, dated contracts, DST/roll and completeness checks |
| Untouched chronological holdout | Open | Lock candidate settings before holdout; report every candidate and costs; no optimization on holdout |
| Quote-aware execution sensitivity | Open | Bid/ask and fill latency/availability; distinguish modeled and observed fills |
| Multi-session risk continuity | Open | Persist books, reset daily limits explicitly, retain trailing peaks, reconcile gaps |

Coverage: B old baseline 63 Sep-Nov plus 5 April OHLCV sessions; B SMT 5 April adjusted-bar MNQ sessions plus one known November NQ trade session (different instrument, do not pool P&L). A and C with actual trade delta only one previously seen NQ session. No live paper sessions. 68 unit tests passed at checkpoint. Five winners out of seven April SMT trades (71.4%) is an observed win rate, not signal detection accuracy, not an estimate reliable enough for deployment. No verified profitability. Paper trading readiness and full project readiness are separate from this rubric. No expenses, no broker, no real money.
