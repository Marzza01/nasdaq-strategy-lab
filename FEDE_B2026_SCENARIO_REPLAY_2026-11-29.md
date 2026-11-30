# Fede B-2026: offline MNQ scenario replay bridge

Date: 2026-11-29

## Purpose

The module **fede_b2026_scenario_replay.py** connects manually completed execution
specifications to the local MNQ 1-minute OHLCV history. It does not detect or
adjudicate setups, infer prices, create signals, or connect to a broker.

Only rows explicitly marked **ready_for_scenario_replay** are considered. Each
candidate must also pass the execution-spec validator, satisfy the one-trade-
per-date/window rule, and match the historical minute-bar boundary convention.

## Entry-reference rules

- **inversion_close**: timestamp must equal IFVG availability and the explicit
  entry reference must match the previous 1-minute bar close.
- **next_bar_open_assumption**: timestamp must be exactly one minute after IFVG
  availability and the explicit price must match that bar's open. This remains
  a research assumption, not a universal source rule.
- **retest**: accepted only when the explicit price matches the current minute
  open or previous minute close. Intrabar prices that cannot be ordered from
  1-minute OHLC are blocked and require finer execution data.

The replay uses the verified entry reference plus adverse entry slippage.
Opening gaps after an inversion-close entry are processed as stop/target gaps
rather than incorrectly moving the entry to the later open.

## Execution assumptions inherited from the bracket engine

- MNQ tick: 0.25 points; USD 0.50 per tick per contract.
- Commission round-trip and adverse slippage per side are mandatory inputs.
- Stop gaps fill at the worse opening price plus adverse slippage.
- Target gaps do not receive favorable price improvement.
- If stop and target are both touched in one minute, stop-first is assumed and
  the bar is marked ambiguous.
- Manual break-even is activated only after the trigger minute closes; the
  entry-price stop applies from the next minute. Costs can leave a nominal
  break-even exit net negative.
- The complete remaining path through the strategy window is required.

These are explicit OHLC research conventions, not observed queue fills, BBO
execution, or proof that Fede uses every convention.


## Position sizing

The bridge uses the validated execution specification's risk-based MNQ contract
count. Per-contract risk includes stop distance, two-sided adverse slippage and
round-trip commission. The integer contract count is applied to gross P&L and
commission; the report keeps risk budget, estimated risk per contract and
estimated total risk visible. This is still a nominal estimate: gaps can exceed
the stop, and broker margin, liquidation and account rules are external.


## Historical data audit

Source: **data/multialphas_sample/MNQ_1m_sample.csv**.

- 181,440 one-minute bars loaded.
- 132 CME trading dates indexed.
- 264 complete strategy windows (Asia and NY AM).
- 0 duplicate timestamps.
- 0 invalid OHLCV rows.
- 0 off-tick OHLC values.
- All 90 minutes are required for each replay window; missing bars are not
  interpolated or fabricated.

The source dataset is OHLCV and its provider does not identify dated contracts
or document the continuous-series rollover/adjustment method. It does not
contain BBO, queue position or full aggressor-side depth.

## Current readiness result

The default 423-event execution template was processed:

| Gate | Result |
|---|---:|
| Source event rows | 423 |
| Rows marked ready for scenario replay | 0 |
| Historical scenarios executed | 0 |
| Live trading authorized | No |

The runner correctly returns **blocked_no_ready_execution_specs**. This is not
a failed backtest; no historical strategy replay was started because no human
adjudication and complete numeric execution spec has been supplied.

## Usage

Run the default offline check with:

**py -3 fede_b2026_scenario_replay.py**

Optional paths:

**py -3 fede_b2026_scenario_replay.py --specs reports/fede_b2026_execution_template_423.csv --data data/multialphas_sample/MNQ_1m_sample.csv**

Outputs:

- reports/fede_b2026_scenario_replay_423.csv
- reports/fede_b2026_scenario_replay_423.json

No live trading, brokerage order routing or automated adjudication is present.
A completed scenario replay would still not establish out-of-sample
profitability or authorize real money.


## Verification

- 56/56 focused tests pass across bracket replay, execution-spec validation,
  the scenario bridge and the seven-case boundary audit.
- Full repository suite: 564/564 tests pass.
- The default 423-row template remains blocked with zero ready specs; no
  historical strategy scenarios were executed.
