# Local-to-GitHub migration inventory ? 2026-12-07

## Sources inspected
- Local project: Proyectos_AI/nasdaq-strategy-lab; local Git branch master, no remote configured. 1,592 tracked files; approximately 1,003 report artifacts, 369 Python files and 201 Markdown files. Local history retained on D:.
- Downloads: Docs Modelo de Fede contains an older subset of the v14 package. Standalone MASTER_AUDIT.md/PROGRESS.md are older and are superseded by the extracted v14 package documents.
- Extracted v14 package: 59 documents/modules/tests; imported without its redundant ZIP.
- Bootcamp: index, source IDs, SHA-256 manifest and integrity/status metadata imported. The 50 VTT, 50 TXT and ZIP transcript contents remain local.
- Proyectos_AI also contains 118 Git bundle backups; they remain local and are not uploaded.

## Explicit exclusions
- data/: raw/derived Parquet and other market datasets (ignored locally); the one tracked source metadata JSON is retained.
- .venv, caches and local replay runs.
- Full Bootcamp and IFVG playlist transcript archives, all ZIP/BUNDLE archives and source media.
- Other projects under Proyectos_AI, including Meme Radar AI and Windows inventory.

## Security and integrity checks
- The only ZIP tracked in local Git history was fede_ifvg_playlist_caption_sources_2026-12-04.zip, containing 27 YouTube VTT caption tracks; it was removed from the imported Git history before publication.
- Six historical sk-pattern hits were checked and are false positives inside a public transcript-service URL slug, not credentials. Current tracked files produced no credential-pattern hits.
- No .env, private-key or credential-named paths were found in local Git history.
- The largest tracked current file is below GitHub's 100 MB per-file limit.

## Migration model
The local source and its original .git directory are not modified. A disposable clone is sanitized, augmented with the reviewed v14 and continuity files, and pushed to the private GitHub repository on branch project-main. The original local Git history remains on D: as a recovery source.
