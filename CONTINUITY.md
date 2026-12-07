# NASDAQ Strategy Lab ? Continuity

Current checkpoint: FEDE_CONTINUIDAD_2026-12-07.md. Read this first when opening a new chat or resuming work.

## Priority and guardrails
- Work exclusively on Fede until the complete audit is closed. Fabio and Hybrid remain paused; their historical files are preserved, not actively developed.
- Bloom Universal and Meme Radar AI are separate projects.
- Do not infer or invent rules. Keep 2024/2025 historical material separate from definitive 2026 methodology. Distinguish source availability, source review, specification, implementation, software tests and market validation.
- No live trading, real orders or unsupported profitability claims.
- Additional spend budget: $0. No paid services, Git LFS or GitHub Actions.
- Full Bootcamp VTT/TXT captions and market Parquet datasets remain on the local D: drive; this repo contains indexes/hashes and research code/docs only.

## Local canonical source
D:\Copia de seguridad HP diciembre 2026\Copia de seguridad HP diciembre 2026\Proyectos_AI\nasdaq-strategy-lab

## Repository policy
- Update this file and the detailed continuity checkpoint only at meaningful milestones.
- Use Issue #1 for the Fede master audit.
- Keep original local backups and Git history; never replace the D: source with a GitHub checkout without backup and reconciliation.

## Git synchronization ? 2026-12-07
- Active local branch: project-main; upstream: origin/project-main (private GitHub repository).
- Local-only branch local-archive-master preserves the pre-migration history. Do not push it: it contains the old tracked IFVG caption ZIP. The GitHub history was sanitized to remove that archive.
- Full Bootcamp VTT/TXT folders, the Bootcamp ZIP, IFVG caption ZIP, v14 source ZIP, Parquet datasets, .venv and bundle backups remain on the D: drive. They are excluded by .gitignore.
- The index, hashes, source-status metadata and v14 extracted documents/code/tests are versioned in GitHub.
- The original D: project path remains the working directory. Do not replace it with a fresh clone or delete local-only sources.
