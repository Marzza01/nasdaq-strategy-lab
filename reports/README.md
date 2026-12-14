# Reports and generated evidence

This directory contains generated research outputs, audit records, review artifacts and visual evidence. Existing report paths are intentionally preserved until all Python producers, tests, HTML viewers, documentation and review workflows that consume them have been mapped and updated together.

## Catalogs
- [Full report inventory](../docs/architecture/REPORT_FULL_INVENTORY_2026-12-14.csv): all tracked files under `reports/`, including nested directories, Git blob SHA, byte size, extension, provisional model scope and current path.
- [Root report migration map](../docs/architecture/REPORT_MIGRATION_MAP_2026-12-13.csv): provisional destination families for files directly under the report root.

## Producer/consumer audit
- [Report producer/consumer audit method](../docs/architecture/REPORT_PRODUCER_CONSUMER_AUDIT_2026-12-14.md): explains the read-only reference scanner, confidence classes, operation hints and limitations.
- The generated `repository_reorganization/report_reference_audit.csv` is a review lead only. Exact paths, basename matches, relative dashboard/document links and dynamic references must be checked manually; no report is moved automatically.
- Source-like HTML/Markdown/JavaScript/CSS files under `reports/` are included so local dashboard dependencies are not omitted. Generated JSON/CSV/SVG/image files remain indexed targets, not source documents.

## Rules
- Do not move or rename report files until producer/consumer references are audited.
- Keep Fede, Fabio, Hybrid and shared outputs separately identifiable.
- Preserve historical results and their timestamps; do not overwrite older evidence with newer output.
- Raw market datasets, replay inputs, private media and secrets remain local and must not be added here.
- Git blob SHAs in the inventory identify repository objects; they are not presented as SHA-256 file digests.
