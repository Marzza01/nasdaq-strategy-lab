# Management contract reconciliation and exact cost arithmetic

Date: 2026-12-08. Historical captions and definitive-2026 ASR/visual example reviews are source-separated. No trading performance or universal management rule inferred.

## Version boundaries

| Source | Risk/frequency | Stops, targets and management |
|---|---|---|
| Early 2024 IENxxlTLcpU | Evaluation 1% until +4%, then 2%; at -2% reduce to 0.5%; live 1% and one trade/day (02:26-03:21) | BE at TP1; illustrative 25/25/50 partials (10:48-12:48) |
| Distinct 2024 written-plan review tRmmte23LN4 | 0.5% per trade; conflicting 1% and 1.5% daily statements (05:29-06:16; 08:41-08:46) | Usually no partials, optional for distant target; no exact BE trigger (07:02-07:12) |
| Bootcamp 2025 Day 15/31/38 | Funded snapshot 0.5%, 1% daily and max two trades in Day 31/38; other Day 15 account/experience examples remain separate | Day 17: invalidation-based stop, next relevant liquidity, discretionary BE and possible partials; no universal buffer or R:R |
| Bootcamp 2025 Day 19 | Size from permitted monetary risk and stop distance; instrument, units and costs matter | Market/limit demonstrated; BE at entry can leave nonzero net due to costs (12:21-13:08). Position Sizer Calculator functional name and MetaTrader identified, exact publisher/version unresolved |
| Definitive 2026 IzV6U0RjU7k | 0.5-0.7% per trade, one per session if both sessions traded (20:05-20:30) | Manual first intermediate swing review, not final target (17:51-18:24); no universal destination, buffer, partial schedule or R:R. TP/SL ends search for another variable (18:24-18:40) |

The original Day 15/17/19 source reviews are ASR-complete, superseding stale pending-caption statements in the older contract. Independent audiovisual adjudication and exact tool/contract identity remain pending. The 2024 plans must not be merged; historical percentages and partials are not defaults for 2026. The 2026 M2 stop-tool illustration near entry is not a confirmed real amendment or cost-adjusted BE.

## Engineering corrections

The prior size_mnq added 1e-10 to the monetary budget before floor. Reproduced: nominal entry 100, stop 99, hypothetical equity 399.99999999, risk 0.5%, zero commission and slippage -> old result one contract despite an exact budget below USD 2. The corrected version uses exact rational arithmetic from decimal strings, floors the budget/per-contract cost without tolerance, and preserves decimal equity/risk/commission inputs from CSV validation and cost sensitivity. Output USD fields remain rounded to cents for presentation; the contract count is decided before rounding. Existing MNQ tick assumptions retained (not an independent verification of contract specification); the sizing calculation is nominal, not a guaranteed loss bound, margin check or broker rule.

A manual BE trigger on a later date with the same session label previously passed timestamp validation. Now the trigger must also have the same New York calendar date as entry. Existing bracket replay and session risk rules remain unchanged.

New fede_management_cost_review.py compares the modeled net effect of a stop at an already supplied actual entry fill against a hypothetical favorable tick offset covering explicit round-trip commission and adverse exit slippage. No double count of entry slippage: actual fill is already supplied. Ceiling rounds the cost-covering offset to the next whole tick. No gap/fill guarantee, stop amendment or execution permission. It does not check the selected target, available swing, or whether this theoretical level is currently marketable. These are engineering calculations, not rules from Fede. No actual stop is selected.

Synthetic test only: actual entry 100, commission USD 1.51/contract, exit slippage 1 tick, three contracts. Nominal entry-stop modeled net -USD 6.03; minimum cost-covering offset five favorable ticks; estimated net at that reference +USD 1.47. Neither the fee nor price is assumed to be a real trade or default. No historical replay run.

## Remaining boundaries

Manual SL/TP references, exact invalidation buffer, cost parameters, final BE destination, partial allocation and source-specific sizing base are still unresolved. Do not use 2024 25/25/50 as 2026 default. No Asia AM/PM or IFVG rule promotion, no B-2026 enablement. 62 focused tests passed, including strict budget boundary and cross-date trigger regression. Full suite not rerun in this checkpoint.
