# Data boundary and inventory

Only approved, distributable samples and integrity/source manifests belong in this repository. Raw market Parquet datasets, replay inputs and other local-only source assets remain outside Git.

## Source metadata
- `source_transcripts/`: metadata for the separate definitive-2026 source video; raw transcript text is intentionally not stored in Git.

## Catalogs
- [Tracked data inventory](../docs/architecture/TRACKED_DATA_INVENTORY_2026-12-14.csv): all files currently tracked under `data/`, with Git blob SHA and byte size.
- [Local dataset manifest](../docs/LOCAL_DATASET_MANIFEST_2026-12-07.csv): local-only datasets, SHA-256 and classification.
- [Repository completeness audit](../docs/REPOSITORY_COMPLETENESS_AUDIT_2026-12-07.md): retention and recovery boundaries.

Never infer that a file is safe to publish merely because it exists in the working directory. A Git blob SHA is not a SHA-256 digest of the file bytes.
