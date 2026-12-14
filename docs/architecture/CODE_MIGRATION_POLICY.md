# Python code and test migration policy

## Why root modules cannot be moved by filename alone

The current code uses top-level imports between root modules. A sample inspection found dependencies such as `fede_m1_evidence_store -> fede_live_observer_store / fede_local_journal_ui / fede_2026_*` and `hybrid_replay -> fast_replay / profile_replay / amt_migration / smt_replay / backtest`. Several modules derive data and report paths from `Path(__file__).resolve().parent`.

Tests also import other test modules by their root module names, and some derive the repository root from `Path(__file__)`. Moving them without a compatibility design would break imports or direct report/data paths.

## Required sequence

1. Run `scripts/audit_python_dependencies.py` in the canonical local environment.
2. Review static and dynamic import edges, `__file__` references, path literals and main guards.
3. Record each module's role: production component, reusable library, research diagnostic, CLI, smoke test or historical artifact.
4. Establish current test discovery and direct-test invocation baseline.
5. Choose one bounded module group and update all imports/entry points together.
6. Preserve root import/CLI compatibility only where a real test or documented command requires it.
7. Run focused tests, then the full suite; compare generated outputs and file hashes.
8. Remove compatibility shims only after repository-wide search and runtime tests show no callers.

## No-go conditions

- Do not move a module with unresolved import or path consumers.
- Do not change report/data paths until every producer and consumer is updated.
- Do not relocate tests until cross-test imports, fixtures, `__file__` assumptions and unittest discovery are preserved.
- Do not create `pyproject.toml` or a dependency lock from the observed environment alone. The existing observed package list is not proof of a reproducible install.
- Do not mark the package migration complete until the full suite passes on the canonical workstation.
