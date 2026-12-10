# Local opportunity interface - section 169

Date: 2026-12-09. Day33 opportunity journal tooling only. Offline Tkinter editor built on the independent OpportunityStore and existing validator; existing supplied-fill journal unchanged.

## Interface

Four tabs: identity/status, 18 properties and per-field availability/evidence reference, validation/history, saved records filtered explicitly by origin. Source_example, simulation and personal_report are separate namespaces. No automatic origin/disposition evidence, timezone or source date inferred; as_of starts with current UTC clock when opening a new draft. Origin and ID must match opened record; saved date/session immutable. Blank value means unknown; explicit empty JSON list and existing null are preserved. JSON input for five structured properties (planned_rrr, confluences, after_chart_refs, ideal_chart_refs, trigger_review) rejects duplicate keys and nonfinite constants. Preserve original untouched numeric risk representation. Field evidence is user-supplied and not authenticated; no automatic proof that a revision's changed claim was known at its declared time. Preview without persistence, confirmation before save, stale revision protection, dirty-discard prompt and history. Changing filter clears previous listing. Chart references are text, not image upload/display.

Run from repository root: .venv/Scripts/python.exe fede_local_opportunity_ui.py [--db PATH]. Default isolated ignored data/local/fede_opportunities.sqlite3. --manifest writes only public capability manifest. Opening the actual application can create the local database; tests use temporary databases exclusively.

## Validation

31 focused tests passed (7 new editor tests), warnings as errors; native Tk 9.0 smoke passed with hidden window, synthetic data and mocked confirmation, including preview, cancel, save, origin filter isolation, history and revision. No visual layout inspection by a human or real user records. No full regression. Existing journal UI, store and validator untouched.

## Limits and next

No broker integration, fill/P&L aggregation, automatic source import, account namespace, encryption, backup/export, chart upload, or 2026 causal ledger bridge. Structured input is still technical JSON. Next: local backup/export and restore verification for both separate SQLite stores, with explicit origin scope for export and no overwrite of existing DB; do not expose private journal records. Then audit actual tooling gaps versus source. No execution or backtest. Fabio paused.
