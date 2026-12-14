# Complete tracked-file inventory — 2026-12-14

This catalog includes every tracked Git blob in the branch snapshot except this CSV and this companion README, which are excluded to avoid self-referential hashes. Git tree directory objects are not listed. The tree was not truncated.

## Snapshot counts
- Tracked files catalogued: 3849.
- Root files: 1315.
- Root Python files: 0 (0 test files).
- Root Markdown files: 0.
- Root CMD/PS1 forwarders: 0.
- Fede files: 708.
- Report files: 1516.
- Data files: 3.
- Documentation files: 244.
- Integration files: 4.
- Script files: 27.
- Research files: 6.
- Package scaffold files: 13.
- Test scaffold files: 12.

## Fields and limitations
- `git_blob_sha` identifies the exact Git blob object. It is not the file's SHA-256 digest.
- The action/risk columns are organizational guidance, not evidence of runtime validation.
- Root Python modules and tests remain in place until imports, dynamic loading, path assumptions, CLI entry points and test discovery are audited.
- Report paths remain unchanged until producers and consumers are mapped.
- Historical source archives and methodology versions remain preserved.
