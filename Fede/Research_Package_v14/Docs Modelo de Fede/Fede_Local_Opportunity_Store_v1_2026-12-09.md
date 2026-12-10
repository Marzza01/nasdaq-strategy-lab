# Local opportunity persistence - section 168

Date: 2026-12-09. Day33 historical journal tooling, independent from the 2026 causal opportunity ledger and supplied-fill journal. Reuses review_opportunity validation and canonical serialization/checksum helpers. New OpportunityStore defaults to ignored data/local/fede_opportunities.sqlite3, separate from the v1 supplied-trade database. No migration or writes to existing journal, no user database created in tests.

## Storage contract

SQLite application_id FOPP and schema version 1; unknown nonempty or incompatible databases refused. Separate origin namespaces source_example, simulation, personal_report; origin mandatory for lookup, history and listing. Same opportunity ID in different origins is a distinct record, not automatically linked or promoted. Within an origin the date/session of an ID is immutable. Multiple opportunities per civil date/session supported. Save validates raw and round-trip derived review; evidence availability and as_of normalized UTC, original event_at value offset retained so source date and displayed HH:MM remain valid across UTC midnight. No automatic timezone inference. Unknown vs explicit empty fields preserved.

Append-only revision API with explicit expected revision, idempotent identical input, revision reason for changes, nondecreasing as_of, BEGIN IMMEDIATE transaction, per-record SHA256 chain and stored identity/negative execution assertions checked on read. Original review version retained, not re-derived on read. Separate SQLite file prevents mixing with supplied fills. No performance aggregation, trade promotion, imported examples or source/decision authentication. Checksums are not encryption or tamper-proof; no detection of entire chain or tail deletion. No semantic duplicate detection across origins, account namespace, backup manager or UI. Source-example precise availability remains unknown; do not invent timestamps to populate database.

## Verification

Nine new tests plus nine Day33 validator and nine existing journal storage tests: 27/27 passed, warnings as errors, temporary synthetic databases only. Verified offset across midnight, distinct namespaces, ID reservation, revisions/reopen, stale editors, invalid input rollback, incompatible database refusal in both directions, corruption detection, manifest. Existing modules unchanged. No full regression or backtest.

Next: add offline opportunity UI or an isolated editor tab with explicit origin selection, evidence clocks and reported outcome/RRR interpretation; preserve distinction from actual fills, use temporary fixtures for native smoke test. Then assess backup/export and source-origin parity. B-2026 remains blocked; Fabio paused.
