# Python migration map

This CSV maps all 1081 root-level Python files to provisional destinations. Classification is based on filename patterns only; it is not an assertion that a file is production code, verified methodology or a stable API.

Before moving any row, run `scripts/audit_python_dependencies.py` on the canonical workstation and review static/dynamic imports, `__file__` references, CLI entry points, relative paths, test imports, fixtures and report/data consumers. All rows are currently gated. No Python source or test files are moved by this map.

The definitive 2026 Fede model, historical 2024/2025 variants, Fede research diagnostics, Fabio and Hybrid are deliberately separated. Fabio and Hybrid remain paused.