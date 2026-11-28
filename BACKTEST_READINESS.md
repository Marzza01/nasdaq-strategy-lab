# Backtest readiness checkpoint — 2026-11-28 (updated)
Rubric: ten equally weighted milestones. Six are completed at prototype level (60% by milestone count only; not effort, accuracy, strategy profitability or probability of success).

| Milestone | Status | Evidence / remaining acceptance gate |
|---|---|---|
| Local historical ingestion and basic integrity | Done, sample scope | Local MNQ 10s bars and ES/NQ/MNQ 1m sample validated for duplicates, alignment and 120-minute window completeness. Data-source roll metadata still needs verification. |
| A independent signal prototype | Done, experimental | Value migration, rejection and absorption candidates; only one NQ tick session for flow tests. |
| B independent signal prototype | Done, experimental | IFVG/invalidation and SMT variants; 70-session 1m OHLCV proxy test completed, not a faithful reproduction of Fede's proprietary rules. |
| C independent signal prototype | Done, experimental | Hybrid prototype; only one NQ tick session and insufficient matched order-flow/profile data. |
| Chronological replay and estimated fees/slippage | Done, sample scope | Tick execution on one NQ session and OHLCV replay on 70 sessions; actual quote-aware fills still absent. |
| Risk and closed-trade stress prototypes | Done, sample scope | Funding screen, cost sensitivity, intratrade risk and persistent virtual books implemented; broad multi-session stress still pending. |
| Broad synchronized market coverage | Partial, still open | 132 common ES/NQ/MNQ 1m sessions from 2026-05-25 to 2026-11-25; 70 sessions used for Fede SMT proxy. Contract IDs/roll adjustment not disclosed by sample; no aggressor side/depth for Fabio. Need verified dated contracts and order-flow data. |
| Untouched chronological holdout | Open | May-Aug 70-session test was previously unseen but precedes later development data; not a strict forward holdout. Freeze rules and obtain a later untouched period. |
| Quote-aware execution sensitivity | Open | 1m OHLCV only; need BBO/TBBO or depth, fill latency/availability and realistic queue/fill assumptions. |
| Multi-session risk continuity | Partial, still open | Persistence across sessions implemented; validate with a longer chronological run, gaps, restarts, session resets and trailing risk reconciliation. |

## Current evidence
- Local MNQ 10s dataset: 63 sessions, 519,825 bars. Without SMT, two simplified proxies lost $4,183.50 and $2,705.00 respectively. This dataset has MNQ only and cannot test NQ/ES SMT.
- New MultiAlphas sample: 132 common 09:30–11:30 ET sessions with 120 1m bars each for ES/NQ/MNQ. A 70-session May-Aug Fede proxy test: base+SMT 192 trades, 40.62% wins, PF 0.902, net -$456 (-$6.51/session). Refined+SMT 55 trades, 30.91% wins, PF 0.618, net -$580.50. No variant was profitable across those 70 sessions.
- The earlier April sample had only five sessions and seven base+SMT trades (+$184.80). That small result and the derived +$22.96/day cost sensitivity are not a reliable daily expectation and are not supported by the 70-session extension.
- Fabio and hybrid: one known NQ tick session each; not enough to infer a daily return or consistency. Existing tick fields represent executed volume classification, not passive resting depth.
- Data limitations: the free 1m sample does not clearly state dated contract and roll-adjustment method. NQ/ES bars on 2026-11-09 matched the dated-tick sample OHLC; MNQ series comparisons across September rolls show differing price adjustment. Do not merge series without reconciliation.
- No verified profitability. No live feed connected. No prospective paper-trading sessions. No broker orders or real money.

Progress remains 6/10 milestones = 60% by the defined milestone count. Milestone 7 is partial, not complete. This percentage is an engineering coverage measure only.
