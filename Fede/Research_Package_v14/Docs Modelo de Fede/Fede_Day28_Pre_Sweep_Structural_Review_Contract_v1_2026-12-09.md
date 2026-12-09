# Day28 ? manual structural review of the pre-sweep approach

Date: 2026-12-09. Section 140 primary visual examples and historical Day28 only. No new source inspection. Standalone research tool; no changes to definitive 2026 IFVG or B-2026 gates.

## Review contract

fede_day28_pre_sweep_review.py accepts complete contiguous aware OHLC bars through a decision, a manually selected approach start, swept reference and sweep bar, exact FVG identity, final and optional intermediate reference, and manual clarity. All evidence must be available by the cutoff; swept reference known before selected sweep bar; reference history outside supplied prefix rejected or blocked. UTC elapsed-time checks avoid wall-clock discontinuities. Historical search TFs 1/2/3/5m; this is not a list of universal definitive 2026 TFs. Origin can be manually recognized by decision rather than pre-sweep; no inferred source anchor. Evidence strings and prices supplied by caller are not authenticated. Missing selection returns unresolved.

Count complete formation triplets starting at or after selected origin and ending strictly before sweep bar. All gaps and opposing-to-signal gaps counted separately; record lifecycle at sweep start without excluding by mitigation. Formations on sweep bar and subsequent formations separate. Exact selected identity (creation index, direction, bounds) must be in the preceding triplets. Require observed strict penetration of selected level and record earlier penetrations since release; releases inside bars leave unresolved history. Historical first strict-close inversion must occur on the decision bar strictly after sweep bar. This is a conservative engineering convention; same-bar sweep/inversion and formation order remain unresolved, not asserted invalid by source. Both all-gap and opposing-gap counts must equal one for manual_geometry_consistent; no manual deletion of extra geometric zones. These restrictions may abstain on source-valid examples. No fixed leg start, active-zone filter, gap count exception or numerical minimum established.

Final and optional intermediate price references are favorable to completed decision close; intermediate strictly between close and final. Track observed reach since reference availability and whether that history is covered; not a guarantee of future reach. Targets do not define the approach membership. Unknown final target or clarity blocks readiness; optional intermediate absence is not an inferred management plan. Manual_geometry_consistent is an engineering review result, never a valid entry or execution permission.

## Source cases

The March13 single marked gap and March12 two marked gaps remain retrospective source evidence. The two case assertion slots remain null: no verified complete original OHLC prefix or decision-time selections. No backdating later visual interpretation. No automatic timeframe choice or application to 2573 unadjudicated Asia inversions. Existing diagnostic inventories preserved.

## Validation

Eight new synthetic/reproduction tests cover both sides, all four TFs, one/two gaps, wrong leg and identity, same-sweep-bar formation, first inversion too early, unresolved clarity/targets, intermediate order, reached and incomplete target history, earlier sweep, future evidence, gaps in prefix and future-bar exclusion. 28 focused tests passed including existing historical IFVG, source-version, path gate and M2 annotation tests. Full general regression not repeated. Report reports/fede_day28_pre_sweep_review_2026-12-09.json references section 140 report hash and null source assertions. No raw market data published, no trades, backtests, signals or execution authorization.

Next: review selected swept references and the origin of their approaches in primary examples (M1 and Day28) against original chart identities and available data. Resolve the remaining one-or-two gap statement and historical audio if accessible. Keep source selection separate from synthetic geometry; no further parameter sweep without a source question.
