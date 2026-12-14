# Migration destination collision audit — 2026-12-14

## Scope

This is a read-only path-availability audit of the provisional migration maps against the complete Git tree on branch `chore/repository-reorganization`.

- Snapshot commit: `f7c3fba30e71409937103c6773983d2e4352ccdc`.
- Recursive Git tree: 3,949 entries, 3,852 tracked blobs and 97 tree directories; the API response was not truncated.
- Python migration map: 1,081 root-level Python files.
- Report migration map: 752 root-level report outputs.

## Python destination map

| Provisional destination group | Files |
| --- | ---: |
| `src/` | 115 |
| `research/` | 395 |
| `tests/` | 569 |
| `scripts/` | 2 |
| **Total** | **1,081** |

| Collision check | Result |
| --- | ---: |
| Duplicate proposed destination paths | 0 |
| Proposed destinations already occupied by tracked files | 0 |
| Proposed destinations whose parent path is a tracked file | 0 |

## Report destination map

| Check | Result |
| --- | ---: |
| Root report outputs mapped | 752 |
| Proposed destinations outside `reports/` | 0 |
| Duplicate proposed destination paths | 0 |
| Proposed destinations already occupied by tracked files | 0 |
| Proposed destinations whose parent path is a tracked file | 0 |

## Interpretation and limits

The provisional maps do not contain duplicate target paths or collisions with currently tracked files at this snapshot. This confirms only that the proposed paths are available in the Git tree.

It does **not** establish that a move is safe. The Python map is filename-based, and every row remains gated. This audit does not inspect runtime imports, dynamic loading, `__file__` assumptions, working-directory behavior, CLI callers, fixtures, test discovery, report producers or report consumers.

No Python source, test or report file was moved by this audit. All original paths remain intact.

## Required gates before migration

1. Run the AST dependency/path audit on the canonical workstation `DESKTOP-VA9BGV3`.
2. Review local import edges, dynamic imports, path references, entry points and test-to-test imports.
3. Establish the existing unittest discovery and focused invocation baseline.
4. Select one bounded module group and migrate its complete dependency closure.
5. Run focused tests and compare generated outputs before starting another batch.
6. Keep report outputs in place until their producers and consumers have been traced and updated together.

The connected non-canonical workstation must not be substituted for the canonical development environment. No GitHub Actions, paid services, raw market datasets or private source media are required for this path audit.
