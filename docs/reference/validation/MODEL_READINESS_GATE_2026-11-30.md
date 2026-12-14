# B-2026 model readiness gate — 2026-11-30

**Overall status:** research only; no model promoted; live trading disabled.

## Fede B-2026

- Status: blocked_pending_manual_adjudication_and_numeric_specs
- Priority candidates: 7
- Minute-boundary alignment: 7/7
- Manual adjudications: 0
- Ready execution specifications: 0
- Historical scenarios executed: 0

Boundary alignment verifies timestamp/price mapping only; it does not adjudicate a Fede setup or prove an executable fill.

## Fabio order-flow

- Status: blocked_insufficient_multiweek_tick_history
- Valid dated sessions: 1
- Distinct ISO weeks: 1
- Same-contract NQ/ES pairs: 1

One paired NQ/ES tick session supports pipeline testing, not multiweek strategy validation.

## Frozen OHLCV proxy models

| Proxy | Trade equivalents | Net USD | Net after +1 USD/equivalent | Status |
|---|---:|---:|---:|---|
| A_migration_breakout | 827 | -4526.00 | -5353.00 | blocked_negative_in_sample_net |
| A_value_rejection | 699 | -2929.00 | -3628.00 | blocked_negative_in_sample_net |
| B_refined_baseline | 518 | -5145.50 | -5663.50 | blocked_negative_in_sample_net |
| C_migration_context | 61 | -485.50 | -546.50 | blocked_negative_in_sample_net |
| C_rejection_context | 21 | 18.00 | -3.00 | research_only_cost_sensitive |

The +1 USD cost is a hypothetical sensitivity stress, not a quoted broker fee.
Session profit factor is not trade-level profit factor.

## Mixto / hybrid C variants

| Variant | Trades | Win rate | PF | Net USD | Positive months | Net after +1 USD/trade | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| C_migration_context | 61 | 36.07% | 0.704 | -485.50 | 2/6 | -546.50 | blocked_negative_in_sample_net |
| C_rejection_context | 21 | 42.86% | 1.036 | 18.00 | 3/7 | -3.00 | research_only_small_sample_and_cost_sensitive |

The +1 USD/trade calculation is a sensitivity test; original source-report cost assumptions are unchanged.
The positive C-rejection result is small, concentrated and cost-sensitive; it is not a demonstrated edge.

## Screening policy

- Additional-cost stress: 1.00 USD/trade.
- Internal sample screen: at least 100 trades.
- Internal stability screen: at least 4 positive months.
- Untouched out-of-sample data and prospective demo validation remain mandatory.

Internal research screens only; not source rules, statistical guarantees or proof of profitability.

## Decision

**Do not promote Fede, Fabio or Mixto to real-money operation.**
Next evidence gates: manual source-backed adjudication of Fede's seven priority cases and additional licensed dated-contract NQ/ES tick sessions for Fabio.

No data was purchased, no broker was connected, and no orders were sent.
