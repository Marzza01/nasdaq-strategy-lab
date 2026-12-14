# Test suite

The target test layout is organized by shared, Fede, Fabio, Hybrid and smoke-test domains. Existing root tests are not moved until their import paths, fixtures, `__file__` assumptions and current unittest discovery behavior have been measured. Preserve the current test command until a new runner has been proven equivalent.


## Focused reorganization tests

- `tests/shared/test_audit_python_dependencies.py`: nine synthetic cases for import/path dependency inventory, including joined path components, pathlib `/` composition, simple path-valued assignment chains, `Path.cwd()`/`Path.home()` origins and `Path(...).parents[index]` root derivation.
- `tests/shared/test_audit_report_references.py`: thirteen synthetic cases for exact/basename/dynamic references, HTML/Markdown relative links, missing assets, external links and JavaScript/CSS asset paths.

These are test cases added to the repository, not verified passes. Neither suite has been executed on the canonical workstation.


## Static discovery review

The current tree contains 590 Python files named test*.py: 556 at the repository root, two under the package-marked tests/shared/ directory, and 32 in Fede archival directories without __init__.py markers. The filename/package structure suggests 558 ordinary unittest discovery candidates, but this is not a verified runtime count.

No root pytest.ini, pyproject.toml, setup.cfg, tox.ini, setup.py or conftest.py was found, and the observed requirements lock does not list pytest. The exact current runner command and baseline remain to be confirmed on the canonical workstation. Historical test totals are not the current baseline.

See [the test discovery and migration review](../docs/architecture/TEST_DISCOVERY_MIGRATION_REVIEW_2026-12-14.md) before moving tests.

## Experimental pilot: relocated Fede rules/IFVG suite

`tests/fede/suite_fede_2026_rules.py` holds the unchanged original suite. The root `test_fede_2026_rules.py` remains the only default-discovery entry. Use either `python -m unittest test_fede_2026_rules` or `python -m unittest tests.fede.suite_fede_2026_rules`, not both together. Isolated Linux discovery retained 33 unique methods and five separate invocation modes passed; full repository/Windows baseline remains pending. See the pilot record under docs/architecture. The nonstandard `suite_` filename is temporary to avoid duplicate discovery; a tests-only scan does not discover this suite yet.

## Experimental pilot: second test batch (runtime pending)

Two further exact test blobs are relocated: `tests/fede/suite_fede_2026_htf_alignment.py` (7 methods) and `tests/fede/suite_fede_2026_scenario_precedence.py` (17 methods). Legacy root entries remain the sole default-discovery paths. Explicitly run either the legacy or canonical module names, not both. This new relocation has not been runtime-tested yet.

Second-batch validation update: 57/57 isolated default-discovery tests before and after migration, with identical normalized IDs and no duplicates; 24/24 through each explicit module route, individual script modes passed, 4/4 class identity checks. Full checkout and Windows remain unvalidated.

## Root-reduction experiment (not the compatible pilot)

In `chore/reorganization-root-reduction-experiment` only, HTF is now named `tests/fede/test_fede_2026_htf_alignment.py`; its root test forwarder has been retired. Run `python -m unittest tests.fede.test_fede_2026_htf_alignment`. Root and tests-only discovery passed in an isolated seven-method fixture, but the old root module invocation fails intentionally. Do not merge or infer full-suite equivalence. Other relocated suites retain their provisional suite_ names and root discovery entrypoints.

### Root-reduction experiment: second batch (runtime pending)

Only in `chore/reorganization-root-reduction-experiment`, all three relocated suites now use their final `tests/fede/test_fede_2026_{htf_alignment,rules,scenario_precedence}.py` paths. Run `python -m unittest tests.fede.test_fede_2026_htf_alignment tests.fede.test_fede_2026_rules tests.fede.test_fede_2026_scenario_precedence` from repository root. Legacy root and provisional suite_ invocations for these three are retired on this branch. The 50 newly relocated methods and combined 57-method discovery are pending execution after retirement. Compatible pilot remains available; do not merge.

Partial root-reduction verification: HTF and scenario precedence passed 24/24 before and after removing both forwarders in an isolated 13-file exact-hash fixture. Root and tests-only discovery, explicit canonical invocation and negative controls for the retired scenario names were verified. Rules/IFVG (33 methods) and combined 57-method discovery after retirement remain pending.

Complete isolated root-reduction verification: all 57 original methods passed before and after retiring the three test forwarders (19/19 baseline and 16/16 canonical exact hashes). Normalized discovery IDs matched, no duplicates; root discovery, tests-only discovery and combined canonical invocation each passed 57/57. Six retired-name negative controls behaved as expected. Full checkout and Windows validation remain pending.

### Experimental M1 offline test batch (execution pending)

The 24 chronological-batch files (342, 343, 345–366) and seven HTF-upgrade files (367–373) have moved to `tests/fede/` without root aliases. They contain 63 statically counted test methods and depend on production modules and report/manifest inputs. Use package-qualified unittest names from the repository root, e.g. `python -m unittest tests.fede.test_fede_m1_offline_chronological_batch342`. No runtime validation of this batch has been performed; full discovery, consumers and Windows regression are pending. Previous compatible branch remains unchanged. Do not merge the experiment.

Third-batch dependency audit: see `docs/architecture/M1_OFFLINE_TEST_RELOCATION_DEPENDENCY_AUDIT.json` for checked paths, Git blob identities and targeted regression commands. The 63 methods remain unexecuted after migration; two local data paths are not tracked, but their necessity for individual test methods is not established. Do not regenerate reports or run replay entrypoints merely to satisfy discovery.

### Focused M1 subset gate

The complete static partition now identifies 29 of 63 methods that require the untracked baseline CSV; the remaining 34 are candidates, not proven independent. `scripts/run_m1_relocation_subset.py` reads the audit JSON and validates all 31 suite blobs and method identities. Copy the same runner and JSON outside each clean checkout; use `--layout before` or `--layout after` from the respective repository root. The default is a static plan; add `--run` only in trusted environments. Five Linux synthetic Git-fixture tests passed, including 34 selected synthetic methods before and after, 29 deliberately failing excluded methods not run, and rejection of dirty/changed blobs, duplicate partition, both layouts and skipped methods. Exact worktree bytes are required; line-ending conversion can block the gate. No original M1 methods executed. Do not integrate on this evidence alone.

### Fourth experimental batch — context rules

`test_fede_context_rules.py` moved unchanged to `tests/fede/test_fede_context_rules.py`. In a four-file exact-blob Linux fixture, all 19 original tests passed before and after root discovery; tests-only discovery and `python -m unittest tests.fede.test_fede_context_rules` also passed 19/19. The old root module invocation intentionally fails in this experiment; caller audit and full Windows regression remain pending. No production code or private data changed; no original M1 offline methods were executed. Do not merge yet.

### Fifth experimental batch — reference geometry

`test_fede_reference_geometry.py` moved unchanged to `tests/fede/test_fede_reference_geometry.py`. In an exact four-blob Linux fixture, 3/3 original methods passed before and after relocation, including the differential method covering 1,920 deterministic cases. Tests-only discovery and `python -m unittest tests.fede.test_fede_reference_geometry` passed 3/3. Old root module invocation intentionally fails; full caller audit and native Windows regression pending. Production module unchanged. Do not merge yet.

### Sixth experimental batch — FVG mitigation

`test_fede_fvg_mitigation.py` moved unchanged into `tests/fede/`. Exact seven-file Linux fixture: 6/6 original tests before and after root discovery, tests-only and canonical invocation; old test name fails intentionally. Production alias identity verified and definitive-2026 invalidation remains unresolved. Combined context, reference and mitigation fixture (12 exact files) passed 28 unique tests. Legacy consumer audit and native Windows regression remain pending. Do not merge.

### Seventh experimental batch — historical bias

Two original historical-bias suites moved intact to `tests/fede/`. Seven exact files in an isolated Linux fixture: 18/18 methods before and after relocation, tests-only discovery and combined canonical invocation; same normalized identities. Legacy root names fail intentionally. Production modules remain at root, no methodology changes. Full caller and Windows regression remain pending. Do not merge.

### Eighth experimental batch — historical production imports

Two historical implementation files moved intact to `src/nasdaq_strategy_lab/fede/historical/` with root compatibility aliases. Combined 17-original-file fixture plus two aliases, Linux Python 3.13.5: root discovery before/after and tests-only discovery each 46/46; identical unique IDs; four independent module identity/import-order checks passed. No new distinct methods counted. Full consumer audit and native Windows regression pending. Do not merge.
