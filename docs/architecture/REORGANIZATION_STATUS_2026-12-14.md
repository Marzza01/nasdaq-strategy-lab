# Repository reorganization status — 2026-12-14

## Branch and protection
- Working branch: `chore/repository-reorganization`.
- Protected comparison base: `project-main` at `5bad59ba06ef3df4aa7d708a2f147005b9f9dcd6`.
- The original `main` and `project-main` branches have not been modified by this work.
- No pull request has been opened because executable migration and validation are incomplete.

## Completed organization work
- Centralized 206 root Markdown research/operating documents under `docs/reference/`, retaining root reference stubs.
- Verified all 206 canonical document blob SHAs match the original root-file SHAs in the initial inventory; all 206 legacy references resolve.
- Centralized all 22 CMD/PS1 launchers under `scripts/windows/`, retaining root forwarding wrappers.
- Verified all 22 launcher source SHAs match the original inventory and all 22 canonical launcher targets and wrappers exist. Native Windows execution remains unverified.
- Scaffolded `src/nasdaq_strategy_lab/`, `tests/`, `research/`, `scripts/` and the corresponding domain indexes without moving Python modules or tests.
- Added a read-only AST audit tool at `scripts/audit_python_dependencies.py`; its syntax-error inventory row width has a focused regression test, but neither the full audit nor that test has been run on the canonical workstation.
- Added `scripts/audit_markdown_links.py` to validate internal Markdown/HTML paths locally; it has not yet been run on the canonical workstation.
- Added per-file inventories for Fede sources, reports, tracked data and the whole repository.
- Added provisional migration maps for 1,081 root Python files and 752 root-level report outputs.
- Added `scripts/audit_report_references.py` to inventory exact report paths, basename references, unresolved paths and dynamic report-directory templates; Python call sites receive read/write hints when visible from direct AST context.
- Added thirteen synthetic regression cases for the report-reference scanner and documented its confidence classes and limitations in `REPORT_PRODUCER_CONSUMER_AUDIT_2026-12-14.md`.
- Reviewed all 31 tracked HTML files under `reports/`; confirmed `fede_b2026_manual_review_6_unique/index.html` links CSV/SVG/Markdown assets, `fede_liquidity_cycle_review_queue/index.html` links CSV/JSON/SVG and a sibling HTML page, and `fede_daily_bias_chart_pair/index.html` links twelve sibling HTML pages. Corrected the scanner to include source-like report documents and resolve relative HTML/Markdown/CSS/JavaScript paths. Generated JSON/CSV/SVG/image files remain targets, not source documents.
- Added `TEST_DISCOVERY_MIGRATION_REVIEW_2026-12-14.md`: the tree has 590 test-named Python files (556 root, 2 under `tests/shared/`, 32 in Fede archival directories without package markers). The 558 root/package candidates are structural only; current runtime discovery is unverified.
- Corrected v14 documentation: both the extracted package and original v14 ZIP are versioned in this repository.
- Corrected the complete-inventory README after independently reconciling root counts against the recursive Git tree.

## Current tracked-file catalogs
- Fede source collection: 708 tracked files.
- Reports and generated evidence: 1,516 tracked files.
- Tracked files under `data/`: 3 (two README indexes and one source metadata JSON); raw market datasets and replay inputs remain local.
- Root Python files: 1,081, including 556 tests.
- Root Markdown: 209; 206 are reference stubs and three are root governance/continuity documents.
- Root CMD/PS1: 22 compatibility wrappers.
- The current full tracked-file inventory contains 3,857 rows for 3,859 tracked blobs, excluding itself and its companion README to avoid self-referential hashes; it records exact Git blob SHAs, not SHA-256 file digests.

## Integrity checks completed
- 206/206 documentation moves: original blob SHA matches canonical destination; all legacy references resolve.
- 22/22 Windows launcher moves: original blob SHA matches the migration log; canonical target and root wrapper exist.
- Fede, reports, data, Python migration and root-report migration catalogs were reconciled against the current Git tree with no missing paths or blob-SHA mismatches at the time of verification.
- Full tree API response is not truncated (3,956 entries: 3,859 blobs and 97 tree directories at the latest inventory snapshot).
- The inventory README root counts were reconciled against the Git tree: 1,081 Python files (556 tests), 209 Markdown files and 22 CMD/PS1 wrappers.
- The [migration destination collision audit](MIGRATION_DESTINATION_COLLISION_AUDIT_2026-12-14.md) checked all 1,081 Python and 752 report destinations: zero duplicate target paths, zero existing-file collisions and zero parent-file conflicts. This is path availability only, not runtime or dependency validation.
- The full inventory was reconciled after the test discovery review: zero missing paths, zero stale blob SHAs/sizes and zero extra rows.

## Pending work
- Run the AST import/path audit in the canonical local environment.
- Confirm the exact current test command and establish the unittest baseline, unique test count and fixture/path behavior on the canonical workstation; the 558 structural candidates are not a verified discovery result.
- Run the updated report-reference scanner and inspect exact-path, basename, unresolved, dynamic and relative dashboard/document candidates on the canonical workstation.
- Audit static/dynamic imports, `__file__` assumptions, CLI entry points and report/data consumers before moving executable files.
- Migrate Python modules and tests in bounded, verified batches.
- Reorganize report outputs only after producer/consumer updates are proven. The updated scanner and its thirteen focused tests have not been executed; its results must be manually adjudicated and are not runtime proof.
- Run the 22 Windows launchers on the canonical workstation.
- Run full regression and focused smoke tests.
- Open a draft PR against `project-main` only after these checks pass.

## Environment limitation
The connected Desktop Commander device is `DESKTOP-NE02F0F`, not the canonical development workstation `DESKTOP-VA9BGV3`. No test execution or Windows runtime validation is claimed. Do not substitute the connected device for the canonical source environment.

## Safety constraints
- No edits to `main` or `project-main`; no history rewriting or deletion of original sources/backups.
- No raw market Parquet files, replay inputs, private source media, Git bundles, credentials or secrets added to Git.
- No GitHub Actions, Git LFS, paid services or additional spend.
- Fede remains the only active model; Fabio and Hybrid remain preserved and paused.
- No live feeds, broker connection, trading signals or order execution.

## Static review of the dependency auditor — 2026-12-14
- Found and corrected a CSV schema defect: syntax-error inventory rows were one field shorter than the 12-column header.
- Added a focused regression test at `tests/shared/test_audit_python_dependencies.py` to verify row width and syntax-error classification.
- The regression test has **not** been executed. Runtime validation remains gated on the canonical workstation `DESKTOP-VA9BGV3`; this change is not represented as a passing test.


## Static dependency auditor coverage review — 2026-12-14
- Reviewed the first AST auditor and found it omitted relative imports, possible `from package import member` submodule edges, file-based dynamic loaders, `runpy`, `find_spec`, common imported aliases, `sys.path`, working-directory operations and common file/data I/O path calls.
- Expanded the auditor to emit a separate dynamic-loading inventory and broader path-reference inventory; relative imports are now retained and possible from-import submodule edges are labelled as candidates, not confirmed imports. Path composition calls now emit every explicit positional component rather than only the first argument, and pathlib `/` expressions record their path operands. Simple path-valued assignment chains, `Path.cwd()`/`Path.home()` origins and `Path(...).parents[index]` results are followed syntactically; scope is not resolved.
- Added nine focused synthetic regression tests covering syntax-error CSV shape, relative/local imports, dynamic loaders, path assumptions, complete `os.path.join`/`Path.joinpath` components, pathlib `/` composition, simple path-valued assignment chains, `Path.cwd()`/`Path.home()` origins and `Path(...).parents[index]` root derivation.
- Coverage, false-positive risks and remaining static-analysis blind spots are documented in `STATIC_DEPENDENCY_AUDITOR_REVIEW_2026-12-14.md`.
- Neither the focused tests nor the full repository audit has been executed. No runtime success is claimed. Validation remains gated on canonical workstation `DESKTOP-VA9BGV3`.
- No production Python module, test or report was moved.


## Maintenance CLI migration review — 2026-12-14
- Inspected both files currently mapped to `scripts/maintenance/`: `backup_local_assets.py` and `restore_repository_assets.py`.
- Both use `Path(__file__).resolve().parent` as the default repository root and resolve the local asset integrity manifest relative to that root. Moving either file unchanged would point the default root at `scripts/maintenance/` and break the default manifest lookup.
- Both currently expose root-level CLI entry points; moving them without forwarding wrappers or a caller migration would break existing root-level invocations.
- Reclassified both map rows from MEDIUM to HIGH and added the gate `ROOT_DEFAULT_AND_CLI_COMPATIBILITY_AUDIT_REQUIRED`.
- Findings and safe-migration requirements are documented in `MAINTENANCE_CLI_MIGRATION_REVIEW_2026-12-14.md`.
- The Python migration map now classifies all 1,081 rows as HIGH risk: 1,079 retain the general import/path/CLI/test gate and these two maintenance CLIs have the additional root-default/CLI compatibility gate.
- Both files remain at their original root paths. No archive, private asset or repository content was restored or moved.

## Nested Python scope reconciliation — 2026-12-14

A recursive Git-tree review at reorganization HEAD `34da5165869eda95ed618e6c80c50338c707870b` returned 3,956 entries and 1,148 tracked `.py` files. The existing migration map is explicitly a **root-level** map, so its 1,081 rows are correct for that scope; they are not a count of every Python file in the repository.

| Python scope | Files | Disposition |
|---|---:|---|
| Root-level Python | 1,081 | Covered by the provisional map: 525 non-test modules/scripts and 556 root tests. |
| Nested Python | 67 | Outside the root-level map; classified below, not silently omitted. |
| **Total tracked Python** | **1,148** | Static Git-tree count only. |

The 67 nested files divide into 34 test-named files and 33 other Python files:

- **Nested tests (34):** two active synthetic auditor test modules under `tests/shared/` (22 test methods total) and 32 preserved Fede test-named files in the three historical/source-package directories identified by `TEST_DISCOVERY_MIGRATION_REVIEW_2026-12-14.md`. The 32 are not promoted into the active root test suite; their provenance and intended role remain separate.
- **Four active extracted Fede 2026 tools** under `Fede/Research_Package_v14/Docs Modelo de Fede/`: `fede_2026_model_adjudication.py`, `fede_2026_risk_guard.py`, `fede_2026_strategy_guard.py` and `fede_b2026_10s_1m_source_reconciliation.py`. The Fede code audit and master audit already describe these as reference tools; they are not directly integrated into the root candidate/replay pipeline. The strategy guard imports the risk guard and adjudicator by sibling module names. The 10s/1m reconciliation tool uses repository-root-relative data/report paths and declares a repository-root execution contract. Preserve these paths and contracts; any future move requires its own import, CLI and data-path review.
- **Two dated Addenda copies** of the risk guard and 10s/1m reconciliation tool under `Fede/Research_Package_v14/Downloads_Addenda_2026-12-07/`. Their blob SHAs differ from the active extracted files; retain them as dated snapshots and do not replace or merge them automatically.
- **Six legacy source scripts** under `Fede/Source_Library/LegacyArchive_2026-12-06/`: IFVG, scenario precedence, cross-timeframe POI overlap, ten-second chronology, Bootcamp caption availability and Sep-25 bar reconciliation. Keep these historical artifacts separate from active production code.
- **One Bootcamp library builder** at `Fede/Bootcamp_50_Lessons/_tools/build_bootcamp_library.py`. It derives the repository root from `Path(__file__).resolve().parents[3]` and references a local caption archive outside the repository; moving it unchanged would alter its root calculation.
- **Three reorganization auditors** under `scripts/`: Markdown links, Python dependencies and report references. They belong to the new maintenance tooling area, not the root migration map.
- **Seventeen `__init__.py` package markers** under the `src/` and `tests/` scaffolds. Preserve them; they establish the intended package/discovery structure.

### Migration decision

- The 1,081-row Python map remains correctly scoped to root-level files; no nested file is added to it by filename alone.
- No nested Python file is moved by this review.
- Keep active Fede reference tools, dated Addenda, legacy source scripts, audit tooling and package markers in their current locations until their respective compatibility requirements are reviewed.
- This is a static Git-tree and source-header/path review. It does not execute the auditors or tests and makes no runtime-validation claim.


## Navigation and access checkpoint

- Added [the Spanish navigation hub](../navigation/README.md) and seven resource indexes, with 3,540 direct links: 1,081 root Python files, 1,516 reports, 708 Fede source files, and 235 Markdown documents under docs/ at the starting snapshot.
- All catalog paths were matched to the tracked-file inventory. The root README exposes the new hub. Grouping uses provisional migration/source classifications and does not certify rules.
- Commit `c84ae65d5551a84e9f4c70769f1328cbd526470c` published eight new Markdown files and updated the root README and inventory. The new tree contains 3,867 tracked blobs, with 3,865 catalog rows and the two self-reference exclusions. All rows were checked against Git tree paths, blob SHAs and byte sizes; zero mismatches. Earlier counts above describe the prior snapshot.
- User priority: finish repository organization and improve information access before resuming Fede feature development. The isolated Fede integration branch remains intact. No Python module/test or existing report was moved in this checkpoint; dependency and runtime gates remain open.


## First Python relocation pilot

An isolated experimental branch `chore/reorganization-pilot-source-schedule` was published at `76a454c76071dbb154e499e201fcc1c373ccd583`, derived from `55dcde6`. The source schedule module is relocated byte-for-byte into `src/nasdaq_strategy_lab/fede/definitive_2026/`, retaining the observed legacy root import as a module-identity alias. In the Linux Python 3.13.5 sandbox, original source and test hashes matched GitHub, three existing self-contained clock tests passed before and after relocation and after restoring the exact package markers, and both import orders returned the same module object. The two remaining source-schedule tests and full regression were not run. GitHub inbound code search was incomplete; installed-package namespace, all callers and native Windows validation remain pending. The pilot is deliberately not integrated into this branch; existing root Python counts and catalogs here remain unchanged. No additional market rules, Desktop Commander usage or private data.


## Second Python relocation batch

Published the next batch on `chore/reorganization-pilot-source-schedule` at `a437cd702308e5683855070cd0435094366fb6aa`. Two more definitive-2026 implementations (HTF alignment and scenario precedence) moved byte-for-byte into the package with their observed legacy import names preserved. Original source/test Git hashes matched (4/4). Actual isolated Linux unittest execution: 24/24 existing methods passed before and 24/24 after relocation; four fresh-process import-order identity checks passed. The pilot now contains three relocated implementations; 3,869 inventory rows / 3,871 tracked blobs checked with no SHA, size or path discrepancies. Existing root tests remain in place; compatibility aliases do not yet reduce root file count. All inbound consumers, installed-package namespace, full regression and native Windows remain pending. The principal reorganization branch retains its original executable layout until the pilot is approved. No Desktop Commander, changes to source rules, raw data, or trading execution. Next: resolve dependency-auditor coverage and establish a repeatable bounded batch procedure before larger moves.


## Read-only batch migration selector

Added `scripts/plan_python_migration_batch.py` and `tests/shared/test_plan_python_migration_batch.py`. The selector checks clean tracked Git state, exact coverage of the root Python map, source Git blob hashes, destination collisions (including case-insensitive and parent-file conflicts), a conservative AST allowlist and literal identifier references in tracked text files. It ranks candidates by the number of Python and other text reference files and emits a JSON review shortlist; it never moves files, imports project code or authorizes migration. The existing map covers 1,081 root Python files, of which 115 non-test rows propose destinations under the package namespace; 115 is the initial scan population, not the number of safe moves.

Actual Linux validation: seven synthetic tests using temporary real Git repositories passed (7/7, zero errors/failures); source and test Git blob hashes matched the tested files. The full repository scan, existing dependency-auditor tests, full regression and native Windows validation have not been performed. The canonical workstation was still unavailable; only device availability was checked, without remote file access or execution. Windows checkout line-ending differences can cause conservative source-hash rejection; literal references and AST hints cannot prove absence of dynamic/external consumers. No new migration was made; three pilot implementations remain in the separate pilot branch. No market logic changes or data access.

Usage from a clean checkout of this branch: `python scripts/plan_python_migration_batch.py --limit 20` (JSON on stdout), and `python -m unittest tests.shared.test_plan_python_migration_batch -v` for the focused tests. Review the results and run the baseline before each bounded batch.

## Root test migration batch selector

Added `scripts/plan_test_migration_batch.py` (read-only, no project imports or migration authorization). It validates the tracked map against root `test_*.py` files, reads exact committed Git blobs instead of line-ending-transformed worktree files, scans supported text files for literal consumers and Python AST imports, flags sensitive path/discovery constructs and cross-test imports, checks package markers, stale hashes and destination collisions, and reports both final `test_` and transitional `suite_` paths. Unreadable source or nonregular tracked paths block the shortlist. Ranking is a review queue, not approval. Static coverage is limited; full caller/fixture/CLI/runner audit remains necessary. The map currently proposes 556 root test paths: Fede 474, shared 47, Fabio 32, Hybrid 3. No tests moved in this commit.

Seven fixture tests executed in isolated Linux Python 3.13.5 with actual temporary Git repositories, all passed, zero failures/errors. Published blob IDs match local tested files. Tests cover literal and cross-import detection, dirty checkout, incomplete map, collision and missing marker, sensitive constructs and stale blob, unreadable file, invalid destination. Full repository execution and native Windows validation remain pending. The independent relocation pilot remains at `9fb9608`; main and project-main are untouched.

## Unittest discovery comparison gate

Added `scripts/audit_unittest_discovery.py` to capture raw/normalized discovered IDs, duplicate counts, loader failures, Git HEAD, interpreter and scope; compare snapshots conservatively. A clean checkout including non-ignored untracked files is required before and after capture. The same auditor should be used from outside both clean checkouts, with output files outside the repositories, and the same interpreter/pattern. Example: `python /external/audit_unittest_discovery.py capture > /external/before.json`, then capture after migration and `python /external/audit_unittest_discovery.py compare /external/before.json /external/after.json`. Capture imports test modules and can trigger import-time hooks or side effects; use trusted checkouts. It does not run test methods. The normalization is a naming heuristic for migrated suites in known domain packages; review raw IDs and actual file identity, since matching normalized IDs alone does not establish identical test bodies or fixture behavior. New tool tests can change discovered counts between different snapshots and must be reconciled explicitly, not silently dropped. Equivalence is not migration authorization; full execution, inbound callers and Windows regression remain necessary.

Actual Linux Python 3.13.5 validation: five unit tests passed, and a separate temporary committed Git fixture demonstrated identical discovery before/after relocation, rejection of duplicate discovery, loader import failure and untracked-file dirty checkout. A deliberately failing test body was not executed by capture. Published source and test blobs match the tested bytes. The tool has not been run against the complete NASDAQ checkout. Pilot remains at `da1926a`; no root forwarders were retired and no new suites or production modules relocated. No Desktop Commander or methodology changes.
