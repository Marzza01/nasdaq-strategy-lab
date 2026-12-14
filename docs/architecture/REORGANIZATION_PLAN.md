# NASDAQ Strategy Lab — integral repository reorganization

## Baseline

The inventory was generated from the full Git tree on 2026-12-13. The tree contains 3,601 entries and is not truncated. The root contains 1,320 files: 1,081 Python files (525 non-test modules/scripts and 556 `test_*.py` files), 209 Markdown files, and 22 CMD/PowerShell scripts. `reports/` contains 1,550 entries, including 752 files directly in its root. `Fede/` contains 715 entries.

These are structural counts, not a statement that every file is production code or current methodology.

## Intended layout

```text
.
├── AGENTS.md
├── README.md
├── CONTINUITY.md
├── pyproject.toml                 # only after dependency/runtime audit
├── src/nasdaq_strategy_lab/
│   ├── core/
│   ├── market_data/
│   ├── fede/
│   ├── fabio/
│   ├── hybrid/
│   └── integrations/
├── tests/
│   ├── shared/
│   ├── fede/
│   ├── fabio/
│   ├── hybrid/
│   └── smoke/
├── scripts/
│   ├── windows/
│   └── maintenance/
├── research/
│   ├── methodology/
│   ├── fede/
│   ├── fabio/
│   ├── hybrid/
│   └── shared/
├── docs/
│   ├── architecture/
│   ├── operations/
│   ├── methodology/
│   ├── audits/
│   └── research/
├── reports/
├── data/
├── integrations/
└── Fede/                          # provenance-preserving archive during migration
```

## Migration rules

1. Work only on this branch. Do not modify `main` or rewrite existing history.
2. Keep `project-main` as the comparison baseline; integrate only through a reviewed PR.
3. Preserve all source archives, manifests, checksums, original transcripts and historical research.
4. Do not commit raw market datasets, local replay inputs, Git bundles, credentials or other private/unapproved assets.
5. Do not promote 2024/2025 historical rules into the definitive 2026 model.
6. Keep Fede as the active model; Fabio and Hybrid remain preserved but paused.
7. Do not enable GitHub Actions, Git LFS, paid services, live feeds, broker connections or order execution.
8. Before code moves, inventory static/dynamic imports, entry points, CLI behavior, `__file__` path assumptions, working-directory assumptions and report destinations.
9. Before test moves, preserve test discovery, package imports, fixture paths and direct test commands.
10. Move in bounded batches. Record the old path, new path, blob SHA, reason and validation for each batch.
11. Keep compatibility entry points only when a real caller requires them; do not create hundreds of speculative shims.
12. Run the existing regression suite and focused tests after each migration batch. A test count alone is not market validation.
13. Preserve old report paths until every producer and consumer has been updated and verified.
14. Update README, AGENTS, CONTINUITY and issue tracking only after the corresponding changes are actually verified.

## Additional source/output catalogs

- [x] Verify all 206 documentation destinations against original Git blob SHAs and resolve all 206 legacy reference stubs.
- [x] Verify all 22 Windows launcher originals against their initial blob SHAs and confirm each root wrapper points to an existing canonical launcher.
- [x] Reconcile Fede, reports, data, Python and report catalogs against the current Git tree with no missing paths or blob-SHA mismatches.
- [x] Publish a current status report with explicit runtime and workstation validation gates.

- [x] Refresh the complete current-branch tree inventory (full tree, no truncation), including all newly created organization artifacts.

- [x] Generate a complete per-file Fede source inventory, including Git blob SHA and byte size.
- [x] Generate a complete per-file report inventory across root and nested output folders; no report paths are moved.
- [x] Generate a tracked-data inventory and document the boundary between tracked metadata and local-only market datasets.
- [x] Correct v14 GitHub documentation so it accurately states that both the extracted package and its original ZIP are versioned in this repository.

## Work phases

- [x] Create isolated branch from current `project-main`.
- [x] Create a separate tracking issue for repository organization.
- [x] Capture a full Git-tree inventory and proposed destinations.
- [x] Move all 206 root research/operating Markdown documents into `docs/reference/` by domain, preserving the originals and keeping root-path reference stubs.
- [x] Update README and CONTINUITY references to canonical documentation paths.
- [ ] Establish a local/remote test baseline and inventory Python import/path dependencies.
- [ ] Finalize file-by-file move map and identify non-movable compatibility assets.
- [x] Scaffold the `src/nasdaq_strategy_lab/` domain package tree and the `tests/` domain directories; [ ] finalize package metadata and test-runner configuration after the runtime/dependency audit.
- [ ] Migrate stable modules and tests in bounded batches.
- [x] Move all 22 CMD/PS1 launchers into `scripts/windows/`, keep root forwarding wrappers, and adjust paths to the repository root (native Windows validation still pending).
- [x] Move 206 root Markdown documents into `docs/reference/` with legacy root references.
- [ ] Reorganize report outputs only after path compatibility is proven.
- [ ] Run full regression, focused smoke tests, path/reference checks and integrity comparison.
- [ ] Publish final architecture map and open a draft PR for review.

## Current limitation

The inventory classifies files by path/name and proposes destinations; it does not claim that imports or runtime paths have been validated. The documentation and Windows launcher files have been centralized, and package/test directory scaffolds exist. Python modules, the 556 root tests and generated-report paths remain gated on dependency and runtime audits. The launchers still require native Windows validation.

## Markdown link audit

- [x] Add a local, dependency-free Markdown/HTML internal-link audit script. Runtime execution remains pending on the canonical workstation.

## Current branch snapshot
- Working branch is tracked in `docs/architecture/REORGANIZATION_STATUS_2026-12-14.md`.
- The complete tracked-file inventory is `REPOSITORY_INVENTORY_2026-12-14.csv` (the inventory excludes itself and its companion README to avoid self-referential hashes).
- Current per-domain catalogs cover Fede sources, all report outputs and tracked data.
- The initial 2026-12-13 inventory is retained as a historical baseline; do not interpret it as the current tree.
