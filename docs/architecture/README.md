# Repository architecture

This directory is the canonical home for repository structure, design decisions, migration inventories and validation records.

## Current working branch
`chore/repository-reorganization`, forked from the verified `project-main` checkpoint `5bad59ba06ef3df4aa7d708a2f147005b9f9dcd6`.

## Target architecture

- `src/nasdaq_strategy_lab/`: reusable Python modules, separated by domain and model.
- `tests/`: unit, integration and smoke tests, grouped by model/domain.
- `scripts/`: operational entry points and maintenance commands.
- `research/`: exploratory studies, one-off diagnostics and non-production experiments.
- `docs/`: architecture, operating procedures, methodology and audit records.
- `reports/`: generated outputs grouped by model and report family.
- `data/`: manifests and explicitly approved sample assets only; raw/private market datasets remain local.
- `integrations/`: external platform adapters, including NinjaTrader.
- `Fede/`: provenance-preserving source library and v14 research package until a separately reviewed archive migration.

## Safety principle

No file is moved merely because its name suggests a category. Before moving executable code or tests, the migration must account for imports, dynamic imports, CLI execution, `__file__`-relative paths, generated-output paths and test discovery. Source evidence and historical model variants remain distinct from the definitive 2026 Fede methodology.

See [the reorganization plan](REORGANIZATION_PLAN.md), [the current complete tree inventory](REPOSITORY_INVENTORY_2026-12-14.csv), [the migration destination collision audit](MIGRATION_DESTINATION_COLLISION_AUDIT_2026-12-14.md), [the static dependency auditor coverage review](STATIC_DEPENDENCY_AUDITOR_REVIEW_2026-12-14.md), [the maintenance CLI migration review](MAINTENANCE_CLI_MIGRATION_REVIEW_2026-12-14.md), and [the report producer/consumer audit method](REPORT_PRODUCER_CONSUMER_AUDIT_2026-12-14.md), and [the test discovery migration review](TEST_DISCOVERY_MIGRATION_REVIEW_2026-12-14.md).

## Complete inventories

- [Fede source inventory](FEDE_SOURCE_INVENTORY_2026-12-14.csv): every tracked file in `Fede/`, with Git blob SHA and byte size.
- [Full report inventory](REPORT_FULL_INVENTORY_2026-12-14.csv): all tracked files in `reports/`; current paths are preserved.
- [Tracked data inventory](TRACKED_DATA_INVENTORY_2026-12-14.csv): all tracked files under `data/`.
- [Current full repository inventory](REPOSITORY_INVENTORY_2026-12-14.csv): complete Git tree snapshot and migration classification.
- [Current reorganization status](REORGANIZATION_STATUS_2026-12-14.md): verified file organization, inventories, integrity checks and outstanding runtime gates.


## Navigation by model and resource

- [Repository navigation hub](../navigation/README.md): direct links to root Python code/tests, reports, Fede sources and canonical Markdown documents. Use this for day-to-day access while the migration remains pending.

## Batch migration tooling

- [Read-only Python batch selector](../../scripts/plan_python_migration_batch.py): check tracked sources and prioritize candidates for manual review; no automatic moves. See [current status](REORGANIZATION_STATUS_2026-12-14.md) for commands and limitations.

For root test migration review, run `python scripts/plan_test_migration_batch.py --limit 20` against a clean checkout. Output is a review-only shortlist, not authorization. See the current reorganization status for validation scope.

- Discovery comparison gate: `scripts/audit_unittest_discovery.py capture` / `compare BEFORE AFTER` (use the same external script in both checkouts, save snapshots outside the repo). See the current status and tests README. Discovery is not regression execution.
