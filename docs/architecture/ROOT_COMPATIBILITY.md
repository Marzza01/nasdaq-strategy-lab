# Root compatibility policy

The repository root is being reduced to governance, configuration and compatibility entry points. Some root files remain intentionally until all callers have been identified.

## Files intentionally retained at root

- `README.md`, `AGENTS.md`, `CONTINUITY.md`: repository overview and operating rules.
- `.gitignore`, `.gitattributes`: Git behavior.
- `requirements-lock-observed.txt`: historical record of an observed Windows environment; not a verified install lock.
- `test_*.py`: the original tests remain at root until the dependency audit confirms cross-test imports, fixtures, `__file__` assumptions and discovery behavior.
- Root Python modules: compatibility/import and CLI paths remain unchanged until the source package migration is tested.
- Root Markdown reference stubs: point to the full documents under `docs/reference/`.
- Root CMD/PS1 forwarders: preserve existing launcher names while the canonical scripts live under `scripts/windows/`.

## Removal rule

Do not delete a root compatibility file merely because a canonical destination exists. First search all source, tests, documentation, issue references and operator commands; then run focused and full regression tests. The root entry point can be removed only when no supported caller depends on it.
