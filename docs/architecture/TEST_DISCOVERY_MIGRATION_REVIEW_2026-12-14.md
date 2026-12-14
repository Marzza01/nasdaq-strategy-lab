# Test discovery and migration review — 2026-12-14

## Purpose

The repository has a large root-level Python test collection and a new domain-oriented tests/ scaffold. Test files must not be moved until the existing discovery behavior, import relationships, fixtures, __file__ assumptions and local data dependencies are understood.

This is a static tree and documentation review only. No test runner was executed and no current pass/fail baseline is claimed.

## Current tree snapshot

The recursive Git tree contains 590 Python files whose basenames match test*.py:

| Location | Test-named files | Package/discovery note |
| --- | ---: | --- |
| Repository root | 556 | Root-level candidates for default test*.py discovery, subject to successful imports |
| tests/shared/ | 2 | Both are inside tests and tests/shared packages with __init__.py markers |
| Fede archival package directories | 32 | Stored in three archival directories without __init__.py; not candidates for ordinary recursive package discovery from the repository root |
| **Total** | **590** | Filename inventory, not a runtime test count |

The tests/ scaffold contains __init__.py markers in its root and in each of fabio/, fede/, hybrid/, shared/ and smoke/. The current two nested test modules are:

- tests/shared/test_audit_python_dependencies.py
- tests/shared/test_audit_report_references.py

The two new audit modules contain eight and thirteen synthetic test methods respectively. These 21 methods are not verified passes.

The 32 archival test-named files are retained under:
- Fede/Research_Package_v14/Docs Modelo de Fede/
- Fede/Research_Package_v14/Downloads_Addenda_2026-12-07/
- Fede/Source_Library/LegacyArchive_2026-12-06/

Their location and missing package markers are reasons not to automatically treat them as part of the active root test suite. They remain preserved source/history unless separately reviewed.

## Runner and configuration evidence

- tests/README.md says to preserve the current unittest discovery behavior until an equivalent runner is proven, but does not record the exact current command.
- No root pytest.ini, pyproject.toml, setup.cfg, tox.ini, setup.py or conftest.py was found in the current Git tree.
- requirements-lock-observed.txt describes an observed Windows Python 3.14.10 environment and does not list pytest. Its header says installability was not independently tested.
- The filename/package layout suggests 558 ordinary unittest discovery candidates (556 root files plus two under the package-marked tests/shared/ path). This is a structural expectation only; actual importability and discovered test count remain unverified.

## Historical test evidence — not the current baseline

CONTINUITY.md records earlier runs on different repository snapshots:

- At commit 8c82449e25effda9f41ee11dfba8ec3be16cb263 (2026-12-08), 1,492 tests across 217 modules passed in sequential batches, with zero failures, errors or skips.
- An earlier discovery at 7688bc5 recorded 1,386 tests, 37 missing-file errors, three missing-visual-source failures, one terminology wording failure that was corrected and retested, and two skipped tests.
- A separate historical Fede note warns that broad unittest discovery of imported fixture classes can execute some methods twice; counts should distinguish unique test methods from repeated executions.

These records establish historical validation only. They do not prove that the current project-main base or chore/repository-reorganization HEAD passes. Do not copy the historical counts into the current baseline.

## Migration hazards

Before moving any root test file:

1. Resolve its local imports, including imports of other test_*.py modules and fixture classes.
2. Review __file__, sys.path, working-directory changes and relative data/resource paths.
3. Identify shared fixtures, imported test classes and setup/teardown side effects.
4. Preserve the root-level runner entry point and package import names until an equivalent discovery path is verified.
5. Keep the 32 Fede archival test files separate from active tests unless their provenance and intended role are explicitly adjudicated.
6. Compare unique test methods, actual executions, skips, errors and failures; do not count retries or duplicate fixture execution as new coverage.

The existing scripts/audit_python_dependencies.py can provide import and path-reference leads, but its full-repository output and the focused tests have not yet been run on the canonical workstation.

## Required validation gate

On canonical workstation DESKTOP-VA9BGV3, first establish the exact interpreter and current test command against the unchanged source snapshot. Record the discovered modules and unique test methods, fixture/import errors, missing local assets, skips and failures. Only then migrate a bounded group of tests, rerun the same baseline command, and compare results.

No test files have been moved. The current test suite is not declared complete or passing by this review.
