# Historical opportunity calendar - section 175

Source: Day33 historical Notion calendar, frame 780 in the existing primary visual reconciliation. Optional fifth tab extends the chart-enabled opportunity editor without modifying the original stores or interfaces.

Run from repository root:
    .venv/Scripts/python.exe fede_local_opportunity_calendar.py

Optional --db PATH and --assets PATH. The user must select an explicit origin before consulting a month. Calendar is grouped by civil source date, not a verified exchange session calendar. Monday-first layout, month navigation, leap years, counts of latest saved opportunity records, daily detail list, opening selected opportunities in the existing editor. Multiple records on a date are permitted. Older revisions remain in the history, not counted again. No-record days do not establish no-trade days, and reported dispositions do not establish actual trade counts or P&L. Origin/month changes invalidate prior results; successful new revision invalidates the calendar. Existing dirty-discard confirmation retained. Chart menu retained.

Validation: 27 focused tests passed (six new), warnings as errors; native hidden-window Tk 9.0 smoke passed. Tested date/month and origin filtering, multiple entries and revisions, empty days, leap years, navigation, opening selected records and declining discard. Only temporary synthetic data. No user data accessed, visual layout inspection, full regression or backtest. Calendar loads latest records for selected origin and requires manual refresh for external changes.

Source parity section 174 remains a historical snapshot. Calendar workflow now has a local counterpart; not exact Notion parity. Next: bounded recurring-error review of explicitly supplied daily tags and notes, without inferring errors, trades or complete-day coverage. Keep origin limitations explicit; do not aggregate supplied-fill performance or mix simulated and personal opportunities. Then assess actual/ideal identity and return to P0 source blockers. B-2026 blocked; Fabio paused.
