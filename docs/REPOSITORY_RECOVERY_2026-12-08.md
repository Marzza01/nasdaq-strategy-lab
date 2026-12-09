# Repository recovery and backup boundaries (2026-12-08)

## Git history

All 243 refs in the 118 inspected bundles are reachable from the four published branch tips (including the Codex capture tree as an object, not a commit). The only previously unpreserved commit fe65daa is now anchored by archive/fabio-mbo-guard-2026-12-04. It is not merged into project-main. See GIT_BUNDLE_REMOTE_REACHABILITY_2026-12-08.csv. Original bundles remain local; no need to duplicate Git objects.

## Inventory and retention

LOCAL_ASSET_INTEGRITY_MANIFEST_2026-12-08.csv inventories 520 selected local files, with byte counts and SHA-256. An exact_repo_copy identifies a byte-identical tracked file or a member inside a tracked ZIP (separator ::). The source location is relative to the project directory; ../ entries denote parent-folder archives. These are inventory records, not backup copies. Absence of an exact byte match does not establish unique research content. Do not delete originals.

- Downloads: the 43-document folder and original v14 ZIP are already preserved. The earlier snapshot also contains two loose historical documents.
- Historical archive: 380 members match current tracked files/ZIP members; two older markdown versions are recoverable as normalized LF Git blobs. The original ZIP container bytes are local.
- Bootcamp: all 100 extracted VTT/TXT files have exact copies in the tracked ZIP. Historical IFVG playlist has its own tracked ZIP and 27 VTT tracks.
- Caption cache: 133/146 exact repo copies after preserving the additional daily-bias metadata snapshot. 13 local VTT copies represent seven distinct hashes, including Fede definitive-2026 and Fabio source tracks. Existing source retention policy deliberately excludes raw definitive-2026 text and unapproved source material; hash and provenance do not substitute for the original bytes.
- Media cache: 72/175 exact repo copies; 19 raw video/audio files, other visual crops and one generated HTML page have no exact match. Some are reproducible from original source media or existing research. No claim that every temporary file is uniquely needed.
- Market/replay data: data/ and local_replay_runs/ remain local; the historical data ZIP matches its local member contents. Market-data license/redistribution terms and approved off-device destination are not established. No raw market data or source audiovisual files uploaded by this change.
- Credentials, Python virtualenv, pycache and other regenerable environment files intentionally excluded. requirements-lock-observed.txt records the working environment, not proof of fresh installability.

## Restore

1. Clone the private GitHub repository with authorized credentials: git clone --branch project-main https://github.com/Marzza01/nasdaq-strategy-lab.git
2. Confirm the four remote refs and run git fsck --full.
3. Install Python matching the observed environment and create a new virtual environment. Try python -m pip install -r requirements-lock-observed.txt; exact versions are observed, not yet independently verified on a fresh installation.
4. Extract the versioned Bootcamp ZIP into the Bootcamp directory as required by source-review tools. Use the existing artifact manifest to verify every VTT/TXT hash. Use the tracked IFVG playlist directly.
5. Restore non-repository assets from an authorized backup, with paths and hashes matching LOCAL_ASSET_INTEGRITY_MANIFEST_2026-12-08.csv. Verify before use. Raw sources may require reacquisition where legally permitted. A clone alone cannot restore these local-only bytes.
6. Run the targeted repository recovery tests and the full suite once required data and dependencies are restored. Preserve strategy gates: no authorization to run a definitive B-2026 backtest is implied.

## Closure boundary

Git history preservation and code/document migration are separate from a complete off-device backup and from methodology completeness. Do not mark full-project disaster recovery complete until restricted/local-only source and market assets have an approved independent copy, and recovery has been tested. The JSON status explicitly records outstanding validation. No change to active Fede/Fabio trading logic.

## Actual clean-clone verification

Remote clone of 7688bc5 into a new temporary directory: 2,027 tracked paths, four remote branches, git fsck PASS, 243 bundle refs reachable, Bootcamp ZIP 105 entries and testzip PASS, 87 targeted tests PASS. Existing local Python environment used; no raw local files restored. Full discovery ran 1,386 tests, with 37 missing-file errors, three missing-source assertion failures, one independent terminology wording failure and two skips. The independent wording failure was corrected by making the existing non-equivalence boundary explicit; the six terminology tests now pass. No detector or risk rules changed. Full-suite recovery remains dependent on restoring local-only data and source assets.

## Verified repository-only asset restoration

Run python restore_repository_assets.py for a dry run; run python restore_repository_assets.py --apply to restore missing exact repository equivalents. The tool rejects paths outside the repository, verifies SHA-256 and size, does not download or overwrite existing files, and counts unresolved local-only rows. On the clean clone it restored 306 files, with one already present; the second dry run verified all 307 exact copies, zero conflicts and 213 local-only rows. This does not recover missing raw media, unapproved captions or market data from GitHub.

## Private local asset pack (verified on 2026-12-08)

The 213 manifest rows without exact GitHub equivalents have been preserved in a local ZIP with 207 distinct SHA-256-addressed payloads (3,805,585,323 payload bytes; 3,805,706,898 ZIP bytes). The source D: volume is physical disk 0 and C: is physical disk 1. The archive is outside the repository in the user's home folder NASDAQ_Strategy_Lab_Recovery. The market sample README permits private/internal research and backtesting but excludes redistribution and sharing; raw market and audiovisual assets remain outside Git. A separate physical disk in the same computer is not an off-device backup.

Use python backup_local_assets.py build PATH_TO_PRIVATE_ZIP on an intact workspace, verify PATH_TO_PRIVATE_ZIP to check all payload hashes and the repository manifest, and restore PATH_TO_PRIVATE_ZIP --root PATH_TO_CLONE to restore missing bytes (including the explicitly inventoried parent-folder archives). Do not put the private ZIP in Git. A real restore from the pack recovered 213/213 paths in the GitHub clone, no conflicts; the earlier repository-only restore verified the other 307 rows. Four new synthetic tests and nine existing recovery/terminology tests passed. The source originals remain unchanged.

## Restored workspace and independent Python environment validation

Fresh Windows Python 3.14.10 virtual environment; all nine exact locked package versions, pip check and core imports verified after the original pip command exceeded its time limit. Wheels were retrieved from the local pip cache, so this does not establish fresh network availability. The restored clone at 8c82449e25effda9f41ee11dfba8ec3be16cb263 passed all 1492 discovered tests across 217 modules, in sequential bounded batches. Two initial batch timeouts were resolved through isolated reruns, counting completed prefix modules once; zero failures, errors or skips. Detailed batch and module evidence: REPOSITORY_RESTORED_VALIDATION_2026-12-08.json. This validates technical recovery using the private pack, not trading performance or definitive 2026 methodology. Off-device backup remains unverified.
