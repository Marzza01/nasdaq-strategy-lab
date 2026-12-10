# Local chart journal interface - section 172

Date: 2026-12-09. Historical journal tooling. Optional chart-enabled launchers subclass both original offline Tk editors; original UI modules and databases unchanged.

Run from repo root:
    .venv/Scripts/python.exe fede_local_chart_journal_ui.py journal
    .venv/Scripts/python.exe fede_local_chart_journal_ui.py opportunities

Optional --db PATH and --assets PATH. The default assets directory is ignored data/local/fede_chart_assets. The menu Graficos locales provides attachment/preview for before and after daily journal charts, five opportunity after-chart groups (1m_3m, 5m, 15m, 1h_4h, 1d), and ideal-trade references. Scope follows the opened record, not a different origin or ID typed into the search fields. Native PNG decoder must accept the bounded selected bytes before explicit copy confirmation; no second read of the source after confirmation. Cancellation creates no asset. Exact content stored via existing scoped SHA256 store. Duplicate attachment preserves original field text. New reference updates draft only, clears old evidence reference (daily journal) or both field availability and evidence reference (opportunity), and requires explicit review and save. Unknown vs empty groups remain distinct except the group receiving an attachment.

Preview selects a canonical local reference from the current scope; verifies its hash and opens native Tk viewer with fit/original size and scrollbars. Arbitrary text and external URL references are not opened. Existing text entry validation is unchanged and can retain unverified or mismatched reference strings; preview refuses them. No actual source authenticity, time of availability, or encryption established. Scope is logical separation only. Attachment files persist if draft is abandoned; no automatic deletion. Original PNG metadata retained. Assets not included in the existing SQLite backup or JSON export. No JPEG support, no account isolation, no human layout inspection.

Validation: 23 focused tests passed, including five new helper tests, warnings as errors. Native Tk 9.0 hidden-window smoke passed for both editors: cancel without copy, attach, PNG decoding, viewer creation, cross-origin refusal, dirty draft and evidence reset. Synthetic temporary records and images only. No user files accessed, no full regression or new backtest.

Next: asset-aware journal backup/restore including revision references, explicit handling of missing files and unknown external references; no silent deletion of orphan assets. Then source/tooling gap reconciliation. B-2026 blocked; Fabio paused.
