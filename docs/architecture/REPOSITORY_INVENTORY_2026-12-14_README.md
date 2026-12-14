# Complete tracked-file inventory — 2026-12-14

This catalog includes every tracked Git blob in the branch snapshot except this CSV and this companion README, which are excluded to avoid self-referential hashes. Git tree directory objects are not listed. The tree was not truncated.

## Snapshot counts

- Full Git tree entries: 3,965 (3,867 blobs/files and 98 tree directories).
- Tracked files catalogued: 3,865 (excluding this inventory CSV and this companion README).
- Root files: 1,315.
- Root Python files: 1,081 (525 non-test modules/scripts and 556 `test_*.py` files).
- Root Markdown files: 209 (206 legacy reference stubs plus README.md, AGENTS.md and CONTINUITY.md).
- Root CMD/PS1 forwarders: 22 (20 CMD and 2 PS1).
- Fede files: 708.
- Report files: 1,516.
- Data files: 3.
- Documentation files: 257 (excluding this inventory CSV and its companion README).
- Integration files: 4.
- Script files: 28.
- Research files: 6.
- Package scaffold files: 13.
- Test scaffold files: 12.
- Additional test-suite files: 2 focused regression suites for the Python dependency and report-reference auditors, with 22 synthetic test cases total (not yet executed).
- Test-named Python files: 590 total (556 at root, 2 under tests/shared/, and 32 in Fede archival directories without package markers). The 558 root/package candidates are structural, not a verified runtime discovery count.

The root compatibility files are intentionally retained for now. The Python modules, tests, Markdown reference stubs and CMD/PS1 forwarding wrappers have not been removed merely to reduce the root count.

## Fields and limitations

- `git_blob_sha` identifies the exact Git blob object. It is not the file's SHA-256 digest.
- The action/risk columns are organizational guidance, not evidence of runtime validation.
- Root Python modules and tests remain in place until imports, dynamic loading, path assumptions, CLI entry points and test discovery are audited.
- The 206 root Markdown reference stubs point to canonical copies under `docs/reference/`; the three governance documents remain at root.
- The 22 root CMD/PS1 files are compatibility forwarders to canonical launchers under `scripts/windows/`; native Windows execution remains unverified.
- Report paths remain unchanged until producers and consumers are mapped.
- Historical source archives and methodology versions remain preserved.

## Pilot snapshot override — third batch

This experimental branch has 3,873 tracked blobs and 3,871 catalogued files, excluding this README and CSV. The earlier counts above describe the historical baseline, not this pilot. Five original implementation blobs are now under the package path, each with a root compatibility alias; root file counts are unchanged. The third batch is provisional and its 33 existing tests have not been executed.

Third-batch validation update: all 33 original methods now pass before and after relocation in the isolated Linux environment; four import-order checks and eight pilot file hashes verified. Full regression and native Windows validation remain pending. Counts unchanged.

## Pilot snapshot override — first test relocation

3,874 tracked blobs, 3,872 catalogued rows (excluding this README and CSV). One original test suite moved to tests/fede/ with a root discovery forwarder; root file count remains unchanged. Isolated discovery and invocation checks passed; full Windows regression remains pending.

## Pilot snapshot override — second test relocation batch

3,876 tracked blobs, 3,874 catalogued rows. Three original test suites and five implementation blobs are relocated in the pilot; root aliases remain. The second test batch is provisional and awaits execution.

Second test batch isolated runtime gate passed; snapshot counts unchanged (3,874 catalogued files / 3,876 blobs). Complete regression remains pending.

## Separate root-reduction experiment snapshot

3,875 tracked blobs, 3,873 catalogued rows (excluding this README and CSV). One original suite renamed within tests/fede with blob intact; only its generated root test forwarder retired. Compatible pilot unchanged. Root count 1,314 (formerly 1,315). Full consumer audit and native regression pending.

## Root-reduction experiment — second batch snapshot

3,873 tracked blobs, 3,871 catalogued rows (excluding this README and CSV). Two further original test blobs renamed with exact contents; only two generated root forwarders retired. Root count 1,312 (1,315 at compatible pilot baseline). Runtime verification of second batch, full caller audit and Windows regression pending.

Partial runtime update: 24 methods (HTF and scenario precedence) verified in isolated root-reduction fixture; rules/IFVG and combined discovery remain pending. Counts unchanged (3,871 catalogued files / 3,873 blobs; 1,312 root files).

Complete isolated three-suite runtime gate passed: 57/57 unique methods; counts unchanged (3,871 catalogued files / 3,873 blobs; 1,312 root files). This does not authorize integration.

Third experimental batch: 31 exact-blob moves from root to tests/fede; no new files or deletions of original contents. Inventory remains 3,871 catalogued files / 3,873 blobs, root count 1,281. Static validation only; 63 test method definitions pending execution.

Third batch dependency audit snapshot: one new JSON evidence file, 3,872 catalogued rows / 3,874 tracked blobs; root remains 1,281. No additional relocation or runtime execution.

Focused M1 subset gate snapshot: 3,876 tracked blobs, 3,874 catalogued rows; root remains 1,281. Two new tooling files; five synthetic fixture tests passed. No additional relocation or original M1 runtime execution.

Fourth experimental batch: one exact-blob context-rule test relocation. 3,876 tracked blobs / 3,874 catalogued rows; root count 1,280. Isolated 19-method regression passed before and after; full consumer audit and Windows pending.

Fifth experimental batch: one exact-blob reference geometry test relocation. 3,876 tracked blobs / 3,874 catalogued rows; root count 1,279. Three isolated original methods passed before and after, including 1,920 differential cases within one method. Full consumer audit and Windows pending.

Sixth experimental batch: one exact-blob FVG mitigation test relocation. 3,876 tracked blobs / 3,874 catalogued rows; root 1,278. Six original methods pass in isolation before/after; combined three-suite fixture passes 28 distinct methods. No production modification. Full validation pending.

Seventh experimental batch: two exact-blob historical bias test relocations. 3,876 tracked blobs / 3,874 catalogued rows; root 1,276. Eighteen distinct original methods pass in isolated before/after fixture. Full validation pending.

Eighth experimental batch: two exact-blob historical production relocations with root aliases retained. 3,878 tracked blobs / 3,876 catalogued rows; root remains 1,276. Combined 46-method isolated regression passed before/after; full validation pending.
