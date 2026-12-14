# Python package layout

The canonical package namespace is `nasdaq_strategy_lab`. Package directories are scaffolded, but no root module is moved into them yet.

- `core/`: shared primitives with stable interfaces.
- `market_data/`: market-data intake, validation and normalization.
- `fede/definitive_2026/`: current Fede 2026 methodology components only after source/evidence gates.
- `fede/historical/`: version-scoped 2024/2025 methodology; never merge into 2026 implicitly.
- `fede/operations/`: journals, review consoles and operational interfaces.
- `fede/research/`: non-production experiments and audits.
- `fabio/`: Fabio components, preserved but paused.
- `hybrid/`: validated-only hybrid components, currently paused.
- `integrations/`: platform adapters.

A module can move only after the static dependency audit identifies its importers, dynamic imports, path assumptions, CLI entry points and tests. Compatibility wrappers are added only when required by an observed caller.
