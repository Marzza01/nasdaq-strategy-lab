# Operational and audit scripts

- `audit_python_dependencies.py` performs a read-only AST inventory of Python modules, static/dynamic imports, `__file__` references, main guards and syntax errors. It writes CSV results to `reports/repository_reorganization/` and does not import or execute project code.

Run from the repository root with the project's existing Python environment:

```powershell
.\.venv\Scripts\python.exe scripts\audit_python_dependencies.py
```

Do not use the generated inventory as permission to move a module automatically. Review each import and path dependency before migration.
