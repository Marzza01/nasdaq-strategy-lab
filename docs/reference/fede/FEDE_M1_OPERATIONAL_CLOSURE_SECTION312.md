# M1 operational closure — section 312

User direction: respect Fede's documented methodology and tool-use rules, rather than demand exact replication of every discretionary personal decision. Research hypotheses may resolve discretion for offline evaluation; never attribute them to Fede or overwrite source certification. Keep source, implementation and validation separate. Fede M1 only. No signals, real orders, costs, or unverified demo connection.

## Frozen first offline hypothesis

Module: fede_m1_offline_policy.py. Version M1_HYPOTHESIS_V1. Policy SHA256 6419435d4697b4b477c687cbaaa41559d1c419d4e06235246fa4d4cd0dbeea13. Uses exact observer output/prefix/history via existing review. Only synthetic_test/offline_replay accepted. No changes to production capture, source conditions, ledger or original matrix v94.

| Method | Documented basis (IzV6U0RjU7k, Aug27 2026; section309 crosswalk) | V1 engineering hypothesis, not a source rule |
|---|---|---|
| Opening | 09:32–10:43 opening manipulation and FVG reaction; early window illustrated | First 30 minutes of each source session; prior completed linked penetration/contact/departure |
| Liquidity and POI | 16:21 manipulation; 19:30 two highs and POI | Select eligible pair by latest penetration, higher POI TF, stable pair digest |
| IFVG | 14:48 inversion; 19:46 completed candle in example | Current first strict close |
| Approach | 19:30 one opposing FVG in illustrated path | From linked penetration bar start; formation-bar membership; exactly one opposing FVG formed and inverted now |
| HTF | 13:28–13:53 15m/1H/4H context | Session18, width1, within-session variants; all three sufficient and at least two align with candidate |
| Target | 10:02 clear objective; 19:11–19:46 illustrated local target | Nearest local confirmed forward pivot with at least one unobserved threshold reference |
| Multiple candidates | Discretion unresolved | Stable lexicographic record ID within one cut; not economic ranking |

V1 produces retrospective scenario eligibility, not orders or backtest trades. Does not yet select stops, size contracts, enforce session/day budget across cuts, simulate entry, management or exit. A separate full policy and causal replay need to be frozen before testing held-out sessions. No current live use. Do not revise V1 after examining its outcome without a new version and recorded reason.

Four new tests: synthetic selection and source separation, exclusions, live-input refusal and tie, bound exposed Aug17 archive comparator and digest tamper. 17 focused tests passed including regressions. Aug17 09:33 NY, five nominal days, two candidates: both excluded by HTF rule (15m lower highs/lows, 60m and 240m higher highs/lows), one additionally by approach uniqueness. This is a real discrepancy between hypothesis and retrospective illustration, not an error in source or evidence that V1 is faithful. Do not force an entry or optimize on this exposed case. Not a holdout or performance result.

## Completion gates — eight areas

100% means the corresponding stated acceptance criteria are met, not the count of commits or subjective confidence. No artificial percentages assigned. Preserve existing tool inventories and matrix source statuses.

| Area | Acceptance for completion | Status after section312 |
|---|---|---|
| Tools and indicators | M1-relevant tools specified, tested against reference geometry, causal boundaries and documented use; unrelated historical tools tracked separately | Advanced, offline verified subset; scope audit remains |
| Analysis/decision engine | Explicit versioned policy for every M1 decision and tie, full causal replay with reasoned exclusions, no future data | Partial: V1 candidate eligibility |
| Capture | Native compile/export, authorized actual dated-contract receipt, continuity and latency measured | Offline bridge verified; native pending |
| Persistence | Exact durable risk/position/decision evidence, backup/restore, interruption handling of new policy | Existing evidence verified offline; policy-specific record pending |
| Risk/management | Source risk range/frequency enforced, explicit stop/TP/BE/partial assumptions and conservative execution model including costs | Declared risk/position review verified offline; automatic scenario lifecycle pending |
| Methodology | Rules of use mapped to evidence; discretionary engineering choices documented, checked for contradictions and versioned; no claim of identical trader judgment | Source crosswalk and initial hypothesis; validation pending |
| Live data | Written entitlement for actual use, permission for private processing/retention, verified feed and timing | External blocker |
| Demo/forward evaluation | Sandbox-only route validated, frozen policy, independent historical evaluation plus prospective journal with initial 30 new sessions, no profitability promise | Pending |

Next: bind explicit stop, target and risk assumptions to V1, one-per-day or per-session budget, causal historical entry/exit with ambiguity and costs, use existing bracket replay rather than old proxy as definitive Fede. Freeze and evaluate a separate version if source-inspired alternatives are needed. Audit exposed versus unexposed date boundaries before independent evaluation; do not call existing exposed archive holdout. Provider access and actual source evidence remain distinct external requirements, but do not block offline hypothesis evaluation.

## Section 313 — fixed-bracket baseline
Added fede_m1_offline_bracket.py, M1_BRACKET_BASELINE_V1, versioned separately from frozen eligibility V1. Selects strict-close adverse bar extreme plus one tick (engineering assumption), binds existing stop inventory and V1 local target. Declared equity, risk percent within documented 0.5–0.7%, commission and slippage; exact whole-contract sizing at decision close, checked against existing risk review. Requires simulated receipt at cut, vetoes invalid next-open geometry or risk over cap without resizing or examining later bars. Accepted bracket uses existing minute replay (adverse slippage, stop-first ambiguity, gap-through stop, session-end close). Opening veto/fill at same opening is a simplified offline execution assumption, not proven broker behavior. No automatic BE or partials in baseline; no multi-cut budget or independent performance sample. Five new tests, 34 focused tests passed. Actual exposed Aug17 policy still excludes both; positive binding test explicitly mocks eligibility and uses synthetic future bars, not an accepted historical trade. No live/demo execution, signals, source promotion or production capture changes. Next chronological per-session/day research budget and full-cohort replay with input identity and exposure audit.

## Section 314 — offline chronological budget
Added one_daily/one_each_session research budget with NY civil dates and a filled-scenario consumption rule, independent of outcome. No-fill rejections preserve budget; chronological duplicate/reversed cuts rejected. Fixed equity per scenario, no compounding. 12 focused tests passed (3 new). Full exposed Sep16 NY AM tape replay verified 420 bars, 7710 history minutes, 28 candidates/22 cuts. 17 cuts outside opening window, 2 wick-only, 3 full evaluations excluded. Zero positions, no performance inference. No Asian historical run or full-day coverage, held-out sample, BE/partials, production persistence or live/demo. Do not count zero positions as successful strategy validation. Next predeclare cohort and management assumptions before evaluation.

## Section 315 — optional automatic BE comparator
Separate M1_BRACKET_BE_V1 uses nearest confirmed local intermediate pivot (including previously reached), first touch confirmed at close, entry-price stop active next bar. Explicit engineering assumptions from source 17:51-18:07, not a mandatory Fede rule. No valid intermediate => fixed bracket; costs/gaps can yield net loss. 39 focused tests (6 new) passed; no historical BE evaluation or automatic partials. Fixed baseline retained; existing cohort runner not changed. Live/demo prerequisites unchanged.

## Section 316 — optional partial + BE comparator
Separate M1_BRACKET_PARTIAL_BE_V1 closes floor(n/2) contracts at the intermediate threshold (adverse slip), keeps remaining contracts under next-bar BE; one contract uses BE only. Explicit engineering assumption, not source percentage. Stop-first ambiguity, gap and session close handling, exact per-leg quantities and aggregate cost accounting. 44 focused tests passed (5 new). No historical management evaluation or cross-session integration of variants yet. Baseline preserved. Next predeclared multi-session cohort evaluation, exposure audit and independent sample.

## Section 317 — paired exposed cohort
Predeclared first two complete paired eligible civil dates Sep16/17, 4 windows, same input and economics, one_each_session, fixed/BE/partial variants. 1680 bars, 96 candidates/80 cuts; all 17 evaluated cuts excluded across all modes. 52 late, 11 wick-only. Overlapping exclusions: sequence25, approach25, HTF21, target4, close4. Zero positions cannot establish strategy performance or compare management. 5 focused tests (2 new), full cohort runner passed. Next gate-level diagnosis of source vs engineering constraints, separate version if justified, no outcome-driven tuning. Exposed archive only; independent evaluation and live/demo remain pending.

Section 318: source restriction audit and separately frozen eligibility V2; see FEDE_M1_POLICY_V2_SOURCE_AUDIT_SECTION318.md. V1 unchanged. 9 focused tests passed (5 new), exposed Aug17 1/2 eligible with documented higher-TF conflicts. No source label or P&L. V2 bracket/cohort integration remains next.

Section 319: V2 bound to fixed, BE and partial management with distinct version hashes; prior V1 default and hashes retained. 9 focused tests (2 new), positive August prefix plus synthetic path. Same four exposed windows as section317 with input/cut checks: zero accepted positions, V2 sequence20/direction16/HTF4/target4/close4/path1 overlapping exclusions. Prior V1 report reused. No independent or performance validation; next diagnose sequence and expand predeclared sample without outcome-based tuning.

Section 320: eight additional exposed windows, 188 candidates, 41 early strict-close candidates, two V2 eligible. Conditional Sep24 followup first complete historical simulated bracket: one contract, $40 initial risk vs $50 cap, -$40 net stop; earlier candidate rejected at $66.50/contract. Exact nine result hashes reproduced, 6 focused tests (3 new). Three management variants represent one scenario; one-contract partial fallback, no BE activation. No independent performance conclusion or live/demo. V1/V2 frozen.

Section 321: predeclared chronological extension Sep30/Oct5 NY and Asia, 4/4 windows, 1680 bars, 95 candidates, 18 evaluated/budget-blocked cuts per mode. One insufficient risk rejection; one shared simulated target exit +$2 net and two subsequent budget-consumed cuts; no historical BE/partial activation. 7 focused tests (2 new). No policy changes, independent sample or live/demo. Across prior reports two historical scenarios (conditional Sep24 -$40, Oct5 +$2), not a performance certification. Next durable policy evidence and remaining coverage.

Section 322: separate offline V2 SQLite decision journal, atomic three-mode groups, duplicate/conflict checks, chained hashes, budget reconstruction and verified backup. Eight focused tests (3 new); exposed Oct5 Asia full replay identical, 3 groups/9 results, reopened every cut and backup exact. Temporary DB only, not live causal journal or independent source verification; no crash/power loss or automated resume proof. Remaining archive and provider/demo unchanged.
