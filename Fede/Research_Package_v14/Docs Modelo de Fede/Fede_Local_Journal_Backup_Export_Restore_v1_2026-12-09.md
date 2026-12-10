# Local journal backup, export and restore - section 170

Date: 2026-12-09. Historical journal tooling only. Both separate SQLite stores supported by a single-store-at-a-time command-line utility. Existing stores and UIs unchanged.

## Backup and recovery contract

Explicit store kind and existing source path required. Source opened read-only; SQLite online backup captures committed pages, including WAL content. Validate expected schema identity, SQLite integrity and every existing revision chain on a private temporary snapshot. ZIP contains exactly database.sqlite3 and manifest.json with database SHA256, size, store kind, version, revision counts and canonical history SHA256. Verify archive contents and revision integrity before publishing or restoring. Refuse mismatched kind, extra archive members, corrupt hashes, unknown schema, missing source, databases larger than 512 MiB for backup/restore, and existing destination. Restore also refuses existing SQLite -wal/-shm/-journal sidecars. No path extraction from archive member names. Only new destinations; no replacement of a running database. Destination and parent directory must be chosen by the user; use a private directory not tracked by Git. Keep the application closed when switching to a restored database.

## Export

JSON includes supplied raw inputs and all checked revisions, not merely latest rows. Opportunities require exactly one explicit origin, source_example, simulation or personal_report. Complete backup contains all three origins, including private records. Supplied-fill journal has no origin field: export is explicitly scoped to supplied_journal, not certified as personal-only. No performance aggregation, automatic import or conversion to executions. Do not share raw export or backup publicly.

## Commands (from repository root, choose unused destination paths)

    .venv/Scripts/python.exe fede_local_journal_backup.py backup --kind journal --source data/local/fede_journal.sqlite3 --destination data/local/journal_backup.zip

    .venv/Scripts/python.exe fede_local_journal_backup.py backup --kind opportunities --source data/local/fede_opportunities.sqlite3 --destination data/local/opportunities_backup.zip

    .venv/Scripts/python.exe fede_local_journal_backup.py verify --kind journal --archive data/local/journal_backup.zip

    .venv/Scripts/python.exe fede_local_journal_backup.py restore --kind journal --archive data/local/journal_backup.zip --destination data/local/journal_restored.sqlite3

    .venv/Scripts/python.exe fede_local_journal_backup.py export --kind opportunities --source data/local/fede_opportunities.sqlite3 --origin simulation --destination data/local/simulation_export.json

Use analogous commands for the other store. --origin applies only to opportunity export, not full backups. Missing parent directories are not automatically created by the destination writer. No default live user data accessed by this checkpoint.

## Verification

28 focused tests passed, including ten new tests, warnings as errors. Synthetic temporary databases only. Exact journal history and separate opportunity origins recovered; scoped export, exclusive destinations, wrong store rejection, corrupt archive/revision rejection, WAL snapshot, orphan SQLite sidecar refusal and manifest verified.

## Limits and next

No encryption, authentication, scheduled backup, independent/off-device copy, retention manager, GUI or cross-database atomic snapshot. Hashes detect accidental changes but cannot establish authentic source evidence or detect deletion of an entire revision chain before backup. Exclusive writes are not a crash-atomic publishing mechanism; verify backup before relying on it. Archive verification is bounded but reads database bytes into memory. No personal records inspected or backed up, no full regression and no backtest. Next: guided chart reference attachment/viewing and privacy boundaries, followed by reconciliation of remaining historical journal/tooling gaps; avoid claiming feature parity with Notion or TradePath. B-2026 blocked, Fabio paused.
