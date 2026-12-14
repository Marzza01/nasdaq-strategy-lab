# Maintenance CLI migration review — 2026-12-14

## Scope

This targeted source review covers the two files provisionally classified as medium-risk maintenance scripts:

- `backup_local_assets.py` → `scripts/maintenance/backup_local_assets.py`
- `restore_repository_assets.py` → `scripts/maintenance/restore_repository_assets.py`

The source files were read from `chore/repository-reorganization`. No file was moved or modified.

## Verified source behavior

### `backup_local_assets.py`

- Defines a command-line interface with `build`, `verify` and `restore` operations.
- Uses `--root` with a default of `Path(__file__).resolve().parent`.
- Resolves the integrity manifest relative to the supplied root using `docs/LOCAL_ASSET_INTEGRITY_MANIFEST_2026-12-08.csv`.
- The build operation requires the private asset archive to remain outside the repository.
- Handles parent-directory asset paths from the manifest under a constrained validation rule.
- Reads and writes local files/ZIP payloads; the module documentation explicitly states that it never uploads data.

### `restore_repository_assets.py`

- Defines a command-line interface with a dry-run default and an explicit `--apply` flag.
- Uses `--root` with a default of `Path(__file__).resolve().parent`.
- Resolves the manifest and repository copies relative to the supplied root.
- Validates recovered bytes using both size and SHA-256 before writing.
- Does not download data; conflicting files are not overwritten.

## Migration hazard

Both scripts currently assume that the script's immediate parent directory is the repository root. Moving either file to `scripts/maintenance/` without changing its default root would make the default point at that subdirectory. The relative manifest path would then resolve incorrectly.

Both files also expose root-level CLI entry points today. Moving them without a compatibility wrapper or a documented caller migration would break invocations that still call:

- `python backup_local_assets.py ...`
- `python restore_repository_assets.py ...`

The two rows have therefore been reclassified from MEDIUM to HIGH risk, with the explicit gate `ROOT_DEFAULT_AND_CLI_COMPATIBILITY_AUDIT_REQUIRED`.

## Safe migration requirements

Before either move is approved:

1. Search all tracked documentation, scripts, launchers and automation references for both root-level command names.
2. Decide whether to preserve root-level forwarding wrappers.
3. If the implementation moves, calculate the repository root from the new location (for `scripts/maintenance/`, the repository root is two parent levels above the file's directory).
4. Preserve the current CLI arguments, operation names, dry-run behavior, checksum validation, conflict handling and archive-outside-repository guard.
5. Add tests for root discovery from both the canonical implementation and compatibility wrapper.
6. Verify that private local-only assets, archives, Parquet data and replay inputs remain outside Git and are never uploaded.
7. Run focused build/verify/restore tests using temporary fixtures before considering a full regression.

## Current decision

Keep both files at their existing root paths until the repository-wide caller search and runtime tests are available. Their proposed destinations remain provisional. Do not move them solely because the collision audit reports that the target paths are free.
