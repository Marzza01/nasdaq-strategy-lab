# Test suite

The target test layout is organized by shared, Fede, Fabio, Hybrid and smoke-test domains. Existing root tests are not moved until their import paths, fixtures, `__file__` assumptions and current unittest discovery behavior have been measured. Preserve the current test command until a new runner has been proven equivalent.


## Focused reorganization tests

- `tests/shared/test_audit_python_dependencies.py`: nine synthetic cases for import/path dependency inventory, including joined path components, pathlib `/` composition, simple path-valued assignment chains, `Path.cwd()`/`Path.home()` origins and `Path(...).parents[index]` root derivation.
- `tests/shared/test_audit_report_references.py`: thirteen synthetic cases for exact/basename/dynamic references, HTML/Markdown relative links, missing assets, external links and JavaScript/CSS asset paths.

- `tests/shared/test_plan_python_migration_batch.py`: seven focused batch-planner tests, passed in isolated Linux temporary Git repositories. No full-tree scan or canonical Windows run.

The first two suites remain unexecuted; none of the three has been executed on the canonical workstation.


## Static discovery review

The current tree contains 591 Python files named test*.py: 556 at the repository root, three under the package-marked tests/shared/ directory, and 32 in Fede archival directories without __init__.py markers. The filename/package structure suggests 559 ordinary unittest discovery candidates, but this is not a verified runtime count.

No root pytest.ini, pyproject.toml, setup.cfg, tox.ini, setup.py or conftest.py was found, and the observed requirements lock does not list pytest. The exact current runner command and baseline remain to be confirmed on the canonical workstation. Historical test totals are not the current baseline.

See [the test discovery and migration review](../docs/architecture/TEST_DISCOVERY_MIGRATION_REVIEW_2026-12-14.md) before moving tests.

## Test migration planner

`tests/shared/test_plan_test_migration_batch.py`: seven isolated Git-fixture tests passed on Linux Python 3.13.5; these validate only the planner. Full repository scan and Windows validation remain pending. Run `python -m unittest tests.shared.test_plan_test_migration_batch`.

## Discovery equivalence audit

`python -m unittest tests.shared.test_audit_unittest_discovery` — 5/5 isolated unit tests passed. The auditor captures discovery without running test methods; run the same external copy from each clean checkout, save JSON outside the repo, and compare the two snapshots. See reorganization status for limitations and actual Git fixture evidence.
