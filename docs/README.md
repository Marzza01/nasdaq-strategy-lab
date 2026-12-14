# Documentation index

This folder is the canonical home for repository documentation.

## Current status
- [Repository reorganization status](architecture/REORGANIZATION_STATUS_2026-12-14.md): completed organization work, integrity checks and remaining gates.

## Architecture and governance
- [Architecture overview](architecture/README.md)
- [Reorganization plan and completion gates](architecture/REORGANIZATION_PLAN.md)
- [Initial baseline inventory (3,601 Git tree entries)](architecture/REPOSITORY_INVENTORY_2026-12-13.csv)

## Research reference library
- [Reference library index](reference/README.md)
- `reference/fede/`: Fede methodology, source reviews and audits.
- `reference/fabio/`: Fabio research and source reviews.
- `reference/hybrid/`: hybrid-model research and stability audits.
- `reference/methodology/`: cross-model methodology and evidence protocols.
- `reference/validation/`: backtest readiness and validation gates.
- `reference/operations/`: operational policies and platform decisions.
- `reference/shared/`: shared data, portfolio and research audits.

## Existing audit and provenance records
- Repository completeness, recovery and backup audits remain directly under `docs/`.
- Market-data and local-asset manifests remain under `docs/`.
- Original source archives and v14 research package remain under `Fede/` to preserve provenance.

## Important
Historical source reviews are not automatically current rules. Keep Fede 2024/2025 material separate from the definitive 2026 methodology. Fabio and Hybrid remain preserved and paused. No raw local market datasets, private media or Git bundles are to be added without a separate distribution review.

## File inventories and migration maps

- [Fede source inventory](architecture/FEDE_SOURCE_INVENTORY_2026-12-14.csv): every tracked file in `Fede/`, with Git blob SHA and byte size.
- [Full report inventory](architecture/REPORT_FULL_INVENTORY_2026-12-14.csv): all tracked files in `reports/`; current paths are preserved.
- [Tracked data inventory](architecture/TRACKED_DATA_INVENTORY_2026-12-14.csv): all tracked files under `data/`.
- [Python migration map](architecture/PYTHON_MIGRATION_MAP_2026-12-13.csv): provisional destinations for root Python files; gated on dependency audit.
- [Report migration map](architecture/REPORT_MIGRATION_MAP_2026-12-13.csv): provisional destinations for root reports; gated on producer/consumer audit.

- [Current full repository inventory](architecture/REPOSITORY_INVENTORY_2026-12-14.csv): complete pre-artifact snapshot of the working branch.

## Documentation domains
- [Audits and integrity evidence](audits/README.md).
- [Operations and continuity](operations/README.md).
- [Methodology documentation](methodology/README.md).
- [Research documentation](research/README.md).
