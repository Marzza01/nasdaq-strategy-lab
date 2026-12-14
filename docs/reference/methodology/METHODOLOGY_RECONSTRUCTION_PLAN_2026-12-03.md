# Methodology reconstruction plan - 2026-12-03

User-approved priorities: study Fede and Fabio deeply, complete analytical tools, integrate methods correctly. Full-strategy backtests later, parameter optimization postponed, mixed strategy after independent validation.

## Evidence and status

The 33-row master matrix reports/methodology_fidelity_matrix_2026-12-03.csv lists 15 Fede components, 17 Fabio components, one mixed dependency. Statuses: observable (5: measurement exists, not strategy validated), partial (20), proxy (2), missing (5), blocked (1). These are engineering inventory categories, not completion percentages or claims of source fidelity. Each row names a source, available code, input data and acceptance criterion. Sources: FEDE_PRIMARY_RULEBOOK_2026-11-28.md, FEDE_PRIMARY_VIDEO_RULE_AUDIT_2026-11-29.md, FABIO_SOURCE_RULEBOOK_2026-12-01.md, subsequent dated causal audits. Public source outlines rechecked 2026-12-03:
- https://www.worldclassedge.com/order-flow
- https://worldclassedge.app/student-area/the-complete-order-flow/intro
- https://www.chartacademy.com/masterclass/complete-order-flow-trading-system

Chart Academy describes Direction, Location, Aggression and distinct balance/directional operation; WCE lists Profile Framing, IVB, Big Trades, NASDAQ Effort, Candle Profile and tape execution, with ORB separate. The public outlines are not full lesson transcripts. The Chart Academy risk summary mentions 0.25% and stopping after three losses, not verified as universal across every Fabio model. No account was created, no paid data acquired.

## Integration increment: Fabio observable layers

fabio_layered_context.py connects existing raw-print profile, anchored profile, footprint/candle and tape modules at an explicit cutoff, using only observed prints. Demonstration NQZ6 2026-11-09 10:00 ET, arbitrary explicit interval 09:35-09:45, 5m candle. Developing cash profile volume 104312, delta +2408; anchored interval volume 37550, delta +1134; last 5m volume 12573, delta +149; tape and candle totals reconcile. The strict three-way alignment descriptor is true. No daily bias, IVB, POI, proprietary Big Trades/Effort, passive absorption, trade model or entry inferred. Arbitrary interval is not an adjudicated impulse A-B. One session only; not a strategy backtest. Source lesson visual access remains pending.

## Next acceptance gates (in parallel, no P&L)

1. Fede: source visual examples for Day 22/32, swing and range selection, relevant OB/Breaker, CISD anchor; work through six priority cases including early September variant. Model 3 remains manual only. Do not infer bias or select targets by outcome.
2. Fabio: obtain authorized lesson access for IVB I/II and management, source examples of profile framing and candle profile; obtain legally usable multi-session NQ prints and where needed quote/depth data. Do not infer proprietary formulas from marketing. ES is comparative only.
3. Validate each observable against source examples, then integrate model-specific decision review (drift vs scalp vs balance; Fede manipulation vs continuation vs pullback). Missing data or method remains unknown. Not every optional confirmation is mandatory.
4. Before economic testing, require source-linked complete decision examples, explicit execution/invalidation/exit rules, costs, and a locked independent test design. No tuning on the inspected 132 sessions.
5. Mixed stays blocked; live and real-money execution disabled. Legacy negative proxy results retained unchanged.

No new trade, P&L, historical strategy simulation, or parameter optimization was performed.


## Execution acceleration protocol ? 2026-12-04

The user approved a phased execution model: Fede first, Fabio second, Mixed third. The previous parallel two-track development policy is superseded for active work. Only F01 and F02 are active initially; all other non-blocked tasks are queued while preserving their evidence. Each work block must produce a bounded source-backed rule, tested executable change, reproducible adjudication or precise blocker, followed by a commit. See METHODOLOGY_EXECUTION_ACCELERATION_2026-12-04.md.
