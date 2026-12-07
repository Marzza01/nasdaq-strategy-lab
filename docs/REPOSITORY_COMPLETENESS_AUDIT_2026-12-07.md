# Repository completeness audit ? 2026-12-07

## Scope inspected

- Canonical local project: Proyectos_AI/nasdaq-strategy-lab.
- Parent Proyectos_AI: related caption/source archives, Git bundle backups and the 2026-12-01 data backup.
- Downloads/Docs Modelo de Fede: all 43 Fede documents, plus the loose MASTER_AUDIT.md and PROGRESS.md.
- Other projects and unrelated Downloads files were intentionally excluded.

## GitHub synchronization

- Repository: https://github.com/Marzza01/nasdaq-strategy-lab (PRIVATE).
- Active branch: project-main; upstream origin/project-main.
- GitHub Actions remains disabled; no Git LFS or paid service was added.
- The original D: working directory and local recovery branch were retained.

## Downloads reconciliation

- Files found in Downloads/Docs Modelo de Fede: 43.
- Two additional loose documents: MASTER_AUDIT.md and PROGRESS.md.
- Snapshot ZIP contains 45 original documents plus its README; bytes: 166,783; SHA-256: 6d106cb0c41aedc5c3585a68295bd29a18df7cdf4dfa57d7b99aa5e3f97e127f.
- All 43 folder filenames have counterparts in the extracted v14 package. The downloaded copies are preserved as historical/alternate snapshots rather than overwriting the canonical package. The two loose root documents are older than the consolidated v14 versions.
- Snapshot manifest: Fede/Research_Package_v14/source_archives/Downloads_Docs_Modelo_de_Fede_2026-12-07_MANIFEST.csv.
- The original Downloads folder was not modified; unrelated files were excluded.

## v14 source package

- Original ZIP: Fede_2026_Integrated_Updated_2026-12-06_v14.zip; bytes: 291,359; SHA-256: dd2ab8da45e592e8213c7e9de7c6b513f1093d31a711a86b8a72ccfe8f06b9d7.
- The original v14 ZIP is explicitly versioned in GitHub alongside the extracted documents, Python modules and tests.
- The extracted v14 package remains the active working set; the original ZIP is retained as source provenance.

## Bootcamp 50-lesson transcript library

- Index: 50 unique lesson days and 50 unique YouTube IDs.
- Organized library: 50 VTT + 50 TXT; 65,814 indexed timestamped cues.
- All 50 VTT SHA-256 values match the source index; all 50 TXT SHA-256 values match the index.
- The 50-video source archive IDs equal the 50 lesson IDs, and all 50 source VTT files are byte-identical to the organized VTT files.
- Final ZIP is versioned in GitHub: Fede/Bootcamp_50_Lessons/BOOTCAMP_50_LECCIONES_TRANSCRIPCIONES_2026-12-07.zip.
- ZIP integrity: PASS; entries: 105; bytes: 3,513,791; SHA-256: 808cfff647c39ede9544d13ee7a849106a4cc274236f272242e8100f6789d1ea.
- Extracted VTT/TXT folders remain local and ignored by Git; the original source ZIP remains local. These are automatic YouTube captions, not human-verified transcripts.

## Other caption archives

- Four caption archives were reconciled by video ID and SHA-256. See Fede/Source_Library/CAPTION_ARCHIVE_MANIFEST_2026-12-07.csv.
- The 32-caption archive contains 31 Bootcamp sources plus the separate definitive-2026 strategy video IzV6U0RjU7k.
- The 5-caption archive is an exact subset of the 50 Bootcamp sources.
- The expanded 10-caption archive contains nine Bootcamp sources plus the separate definitive-2026 strategy video.
- The raw definitive-2026 strategy VTT remains local under reports/_source_caption_temp/ by the existing source-library policy; its metadata and timestamped findings are versioned.
- Historical metadata JSON snapshots from the 32-caption archive are preserved under Fede/Source_Library/historical_metadata_snapshots_2026-12-03/.

## Git bundle backup audit

- Bundles found: 118; combined size: 1,819,652,643 bytes (1.82 GB).
- Bundle refs inspected: 243; commit refs: 242; all commit refs present in local reachable history: 242.
- Unique commit OIDs among bundle refs: 117; local reachable commits: 405.
- The only non-commit ref is a tree object c290c1e21cb730d5243114faf1fc9cf2317b844c in nasdaq-strategy-lab-git-20261203-fede-causal-review.bundle. It is a Codex diff-capture base tree, not a missing commit. The same bundle's master commit c4fbb94fab4e83b21de9d12cd5a00a97134fdd3b is already in local history.
- No unique commit was found in the 118 bundles. All bundles remain local as recovery backups and were not uploaded due their combined size.
- Detailed per-bundle ref audit: docs/GIT_BUNDLE_AUDIT_2026-12-07.csv.

## Market-data archive and local datasets

- Backup: nasdaq-strategy-lab-data-20261201.zip; bytes: 64,192,196; SHA-256: 03589cf8af3d8c14eb0801cb00313f0bec5573fdb0b968ad6fc904fd307e3e6e; ZIP integrity: PASS; direct file entries: 91.
- Current local data files: 88; local replay files: 4; SHA-256 manifest rows: 92.
- Same-path files present in both the backup and current project have hash mismatches: 0.
- The backup includes data/sample.zip, which itself passes integrity and contains 10 sample files. Three extracted sample artifacts in the current tree are represented inside that nested ZIP.
- Newer local file data/marketparquet/sample.zip is not part of the 2026-12-01 backup; it remains local and is listed in docs/LOCAL_DATASET_MANIFEST_2026-12-07.csv.
- Raw Parquet/market data and replay artifacts remain local. GitHub stores their manifest, not the raw datasets.

## Project boundaries

- Only NASDAQ Strategy Lab/Fede assets were included in this migration.
- Meme Radar AI, Windows inventory and unrelated projects under Proyectos_AI were not copied.
- Fabio and Hybrid historical artifacts remain preserved; active research priority remains Fede.
