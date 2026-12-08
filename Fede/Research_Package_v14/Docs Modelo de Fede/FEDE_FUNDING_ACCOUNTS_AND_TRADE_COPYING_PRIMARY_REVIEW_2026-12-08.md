# Fede Esses - Funding accounts and trade-copying workflow: primary-source review

Date: 2026-12-08

**Status: ASR_CONTENT_REVIEWED. Historical funding guide; publication date is not present in the recovered playlist manifest. Spanish automatic captions were reviewed; original audio and account statements were not independently verified. This is funding operations, not a new entry methodology.**

## Source identity

- Title: How I Got $750,000 in Funding in 14 Days (Step-by-Step Guide)
- Video ID: hZuUgysaoUw
- URL: https://www.youtube.com/watch?v=hZuUgysaoUw
- Duration: 13:01
- Track: Spanish original automatic captions (es-orig)
- Caption cues: 745
- VTT SHA-256: 599b4327e98c67fe9f10d6415031c3530b34e84e5537f9fe0c3f9acb6f396f34
- Publication date: not supplied in the recovered playlist manifest.

The title and funding totals are speaker claims, not independently verified account balances or payouts. The speaker describes a historical Apex evaluation/activation example and says the results occurred during an unusually favorable week.

## Timestamped findings

| Topic | What the source describes | Time |
|---|---|---|
| Funding claim and account copier | The speaker claims 15 funded accounts of $50,000 each (nominally $750,000) and says one trade is copied to the other accounts. A win or loss is replicated across all linked accounts. The title says 14 days; later he says he passed the 15 accounts in seven days. | 00:00:01-00:01:17; 00:05:18-00:05:40 |
| Simulated capital model | He explains that the displayed funded capital is simulated/demo capital; the firm pays an agreed share of profits rather than handing the trader the full notional account balance. | 00:01:22-00:01:42 |
| Small-account comparison | He compares a small personal account (for example, $500) with the larger notional size offered by a prop firm and uses 0.5% risk per trade as his example. | 00:01:44-00:02:22 |
| Evaluation example | The historical example describes a $37 challenge, a 6% target to pass a $50,000 evaluation, then a further 6% profit example before a possible $2,000 withdrawal. These are the video-era terms/examples, not current verified rules. | 00:02:31-00:03:14 |
| Activation and total cost | An activation fee is mentioned (example: $10). The speaker estimates roughly $1,600 total for the 15-account package, but the captioned arithmetic is not fully clear and includes a promotion. Do not treat this as a current price quote. | 00:03:14-00:04:18 |
| Read firm rules | He stresses that each funding firm has its own rules and traders should read them before trading. He gives Apex as the example. | 00:04:32-00:04:50 |
| Trailing drawdown example | He describes a 5% trailing drawdown and explains that the threshold can rise as the account makes new highs. He illustrates how a later retracement can threaten the account even if the trade had been temporarily profitable. The exact calculation is not independently verified here. | 00:04:47-00:05:18; 00:10:56-00:11:59 |
| Scaling after withdrawals | The speaker proposes using the first three withdrawals to recover costs and then reinvesting some profits into additional evaluations/accounts. He gives an example of adding five accounts and later scaling toward the firm's stated account cap. | 00:06:00-00:07:30 |
| Trade-copying software | He names Apex Copier and NinjaTrader as the tools he uses to copy a master trade to the other accounts. He says other firms may use different copier tools. | 00:07:40-00:08:08 |
| Account cap claim | He says Apex allows up to 20 accounts in the example and extrapolates a hypothetical payout across 20 accounts. This is a historical claim and must not be treated as a current platform rule. | 00:08:10-00:08:31 |
| Challenge risk model | He describes risking 0.5% per trade and generally targeting 1:2 or 1:3 R:R, sometimes up to 1:4. He says his wins commonly range around 1.5%-2%, with 1% also acceptable in the example. | 00:09:18-00:10:22 |
| Why not 1% risk | He argues that 1% risk is too aggressive for the 5% trailing drawdown model because the threshold ratchets upward with open/unrealized gains; a later return to break-even can still leave the account close to breach. | 00:10:25-00:11:59 |
| Claimed loss tolerance | He simplifies the 0.5% model as requiring about ten consecutive losing trades to lose the account. This ignores possible trailing-threshold ratchets, fees, slippage, commissions and firm-specific rules, so it is not a reliable universal survival calculation. | 00:12:00-00:12:20 |
| Transparency / documentation | He says he intends to document account progress and withdrawals through 2025, including both successes and failures. The video itself does not provide independently verified statements. | 00:12:22-00:13:01 |

## Historical interpretation

1. The video describes a prop-firm funding workflow, not a new trading entry model. The speaker refers viewers to a separate 2025 strategy video for the actual trading method.
2. A master trade is copied across multiple funded accounts using Apex Copier and NinjaTrader. This multiplies both gains and losses; it is not diversification.
3. The historical evaluation example uses a 6% target and a $37 challenge, with an activation fee and a later withdrawal example. Promotions and firm rules may change.
4. The speaker's risk preference is 0.5% per trade with 1:2/1:3 R:R, based on a 5% trailing drawdown example. This is his historical approach, not a general recommendation.
5. The trailing drawdown explanation is central: unrealized profit can raise the trailing threshold, and a return to break-even may still leave little remaining drawdown room.
6. The scaling workflow reinvests some withdrawals into more evaluations after several payouts. The exact number of accounts, costs, cap and payout amounts are historical claims.
7. The speaker acknowledges that the week in which he passed the accounts was unusually favorable and that other traders may take longer.

## Conflicts and unresolved details

- **Title vs timeline:** title says 14 days; the speaker later says he passed the 15 accounts in seven days. These may describe different milestones; the clip does not reconcile them.
- **Capital vs payout:** $750,000 is the sum of nominal account sizes, not cash owned or withdrawable capital.
- **Challenge economics:** the $37/$10 examples and estimated $1,600 total include a promotion and unclear arithmetic; no current price is established.
- **Trailing drawdown:** the exact high-water mark, threshold floor, intraday/eod update and treatment of unrealized gains are not fully specified.
- **Account cap:** the 20-account statement is a historical Apex claim, not current verified policy.
- **Risk survival:** ten consecutive 0.5% losses is an oversimplification when trailing drawdown can ratchet with open profit and when fees/slippage/commissions apply.
- **Copying:** the clip does not document copier failure modes, execution divergence, rejected orders, latency, or how risk is coordinated across accounts.
- **Payout terms:** exact profit split, payout schedule, consistency rules, minimum trading days and withdrawal restrictions are not fully specified.
- **Methodology boundary:** the clip does not define the entry model; it points to a separate strategy video.

## Version boundary and implementation decision

- Classify as funding/account-management operations, not as a trading methodology or entry signal.
- Record Apex Copier and NinjaTrader as historical tooling examples only; do not assume current compatibility, prices, limits or firm rules.
- Keep account copying, evaluation fees, payout workflow, trailing drawdown and trading entry methodology as separate components.
- Do not use the 0.5% risk preference or ten-loss claim to overwrite the separate 2026 risk contract.
- IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False remains unchanged; unresolved_body_vs_wick remains open.
- Asia remains unresolved and the B-2026 backtest gate remains blocked.
- No funding account was opened, no fee paid, no copier configured, no signals/backtest trades/live orders or production-code changes were created.
