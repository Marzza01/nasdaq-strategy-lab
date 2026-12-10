# Legacy schema compatibility review - section 177

Critical B-2026 integration dependency. Read-only compatibility diagnostics between v14 manual model adjudication and risk reservation schema and root timestamped manual review / opportunity and budget contracts. Existing v14 and root modules unchanged. Uses actual v14 validator for schema completeness, not as source truth. Legacy event IDs are opaque, not parsed to infer session or trade identity.

## Clock, identity and provenance

Classify entry timestamp with canonical NY source schedule. ASIA morning excluded, evening ASIA compatible with ASIA_PM clock only, NY_AM compatible with NY_AM clock only. Conflicting declared label, preparation, out-of-window and naive/missing clocks distinguished. NY civil date is derived for review; no futures trading-date certification or key migration. Compare claimed entry, chart capture, record-level availability and review cutoff. Missing or retrospective availability flagged. A complete v14 CONFIRMED record still lacks independent per-condition availability, selected gap/path identity, trigger feed coverage, chronological opportunity history, suitable-day evidence and declared budget/execution coverage. Return only null root assertions, empty execution reports with unknown coverage and abstain_or_review. PENDING/REJECTED does not prove no entry. No root contract calls or source decision promotions.

Legacy risk row review accepts exact supplied fields, checks clock/date/risk range, ID and reported outcome. A reservation or TP/SL label is not authenticated execution; outcome timestamp unavailable. No actual trade count or budget consumption inferred, no rows inserted or updated. Do not copy a historical ASIA key into an evening ledger merely because its label matches.

## Archived inputs

Rechecked exact SHA256 and label counts from prior migration audit: execution template 423 (167 morning Asia, 256 NY label), priority chronology audit 7 (1 morning Asia, 6 NY label), daily bias review 264 (132 morning Asia, 132 NY label). Tables overlap; counts not additive. NY label alone is not an eligibility assertion. Zero conversions. Only tracked blank v14 template and public historical tables inspected; no private ledger opened. Manifest binds eight source/schema files plus table hashes.

## Validation and next

45 focused tests passed (10 new), warnings as errors. Synthetic M1/M2/M3 confirmed records, conflicting clock labels, preparation/end boundaries, UTC midnight, retrospective chart, absent availability, pending/rejected, reservation with TP, invalid date/risk and archived table hashes. No full root regression, no new source media or backtest. This is a diagnostic prerequisite, not completed schema migration or risk integration.

Next: reconcile the legacy guard's manual confirmation path against the root review-only contract; design an explicit, non-executing common context envelope for source window, cutoff, declared budget, opportunity identity and evidence provenance. Prevent any old guard decision from being interpreted as a root-ready signal. Keep source-selected IFVG/POI/liquidity, M3 native 30s, session-history and risk-data blockers explicit. No real orders or new backtests. Fede priority exclusive; Fabio paused.
