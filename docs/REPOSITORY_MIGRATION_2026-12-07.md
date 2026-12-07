> Historical phase-1 migration record. The authoritative second-phase inventory is docs/REPOSITORY_COMPLETENESS_AUDIT_2026-12-07.md. Since phase 1, the final Bootcamp ZIP, original v14 ZIP and Downloads snapshot ZIP have also been versioned in GitHub; extracted transcripts, raw market data and source-caption archives remain local.

# Local-to-GitHub migration inventory ? 2026-12-07

## Sources inspected
- Local project: Proyectos_AI/nasdaq-strategy-lab; local Git branch master, no remote configured. 1,592 tracked files; approximately 1,003 report artifacts, 369 Python files and 201 Markdown files. Local history retained on D:.
- Downloads: Docs Modelo de Fede contains an older subset of the v14 package. Standalone MASTER_AUDIT.md/PROGRESS.md are older and are superseded by the extracted v14 package documents.
- Extracted v14 package: 59 documents/modules/tests; the original v14 ZIP was subsequently added to GitHub as a source snapshot.
- Bootcamp: index, source IDs, SHA-256 manifest and integrity/status metadata imported in phase 1. In phase 2, the final 50-VTT/50-TXT Bootcamp ZIP was added to GitHub; extracted VTT/TXT folders remain local.
- Proyectos_AI also contains 118 Git bundle backups; they remain local and are not uploaded.

## Explicit exclusions
- data/: raw/derived Parquet and other market datasets (ignored locally); the one tracked source metadata JSON is retained.
- .venv, caches and local replay runs.
- Extracted Bootcamp VTT/TXT folders, original source-caption archives, IFVG caption archive, raw data archives and Git bundle backups remain local; the Bootcamp final ZIP, v14 ZIP and Downloads snapshot ZIP are explicit reviewed exceptions.
- Other projects under Proyectos_AI, including Meme Radar AI and Windows inventory.

## Security and integrity checks
- The only ZIP tracked in local Git history was fede_ifvg_playlist_caption_sources_2026-12-04.zip, containing 27 YouTube VTT caption tracks; it was removed from the imported Git history before publication.
- Six historical sk-pattern hits were checked and are false positives inside a public transcript-service URL slug, not credentials. Current tracked files produced no credential-pattern hits.
- No .env, private-key or credential-named paths were found in local Git history.
- The largest tracked current file is below GitHub's 100 MB per-file limit.

## Migration model
The D: working directory was retained and connected to the private GitHub repository on branch project-main. The pre-migration history is preserved locally as local-archive-master; the published history was sanitized before push. See the completeness audit for the second-phase migration and source boundaries.
