# Static dependency auditor coverage review — 2026-12-14

## Why this review was required

A source-level review of the first AST auditor version found several blind spots that could make its dependency report incomplete:

- Relative imports were parsed but then discarded from the emitted import-edge report.
- `from package import member` did not record a possible submodule edge.
- Dynamic loading only recognized literal `__import__` and calls whose final attribute was `import_module`.
- File-based loaders, `runpy`, `find_spec`, imported aliases and non-literal module expressions were not represented consistently.
- Path analysis only counted `__file__`; it did not record `sys.path`, common working-directory calls, pathlib operations or common file/data I/O calls.

The previous report therefore could not be treated as a complete dependency inventory.

## Changes made

The read-only AST auditor at `scripts/audit_python_dependencies.py` now emits:

1. `python_file_inventory.csv`: per-file module name, category, line count, source digest, import counts, dynamic loader count, `__file__` references, main guard, function/class counts and parse status.
2. `python_import_edges.csv`: local absolute imports, relative imports, dynamic imports with literal names, and separately labelled `static_member_candidate` edges for `from package import member`.
3. `python_path_references.csv`: `__file__`, `sys.path` including common aliases, pathlib constructors and path operations, working-directory calls, `open`, common pathlib reads/writes and common pandas file I/O calls.
4. `python_dynamic_loading.csv`: `__import__`, `import_module`, `find_spec`, `spec_from_file_location`, `SourceFileLoader`, `SourcelessFileLoader`, `run_module`, `run_path`, `exec_module`, plus `exec`/`eval` separately classified as dynamic code execution.
5. `python_parse_errors.csv`: parse errors with source path, line, column, message and SHA-256.

Common aliases imported from `importlib`, `importlib.util`, `importlib.machinery`, `runpy`, `pathlib`, `os.path` and `sys` are recognized. Keyword-form path arguments are also considered. Path composition calls (`os.path.join`, `Path` constructors, `joinpath` and `relative_to`) now emit every explicit positional component, not only the first. This makes literal directory/file fragments visible when the base is a variable. The path assignment tracer also recognizes `Path(...).parents[index]` as a path result; this matters for the nested Fede Bootcamp builder, which derives `ROOT` with `Path(__file__).resolve().parents[3]` before composing repository-relative and parent-relative archive paths.

Nine focused synthetic regression tests are present in `tests/shared/test_audit_python_dependencies.py` for syntax-error CSV shape, relative/local import edges, dynamic loaders, path assumptions, all explicit components of `os.path.join`/`Path.joinpath` calls, pathlib `/` composition, simple path-valued assignment chains, `Path.cwd()`/`Path.home()` origins and `Path(...).parents[index]` root derivation.

## Interpretation rules

- A `static_member_candidate` is a candidate dependency, not proof that the imported member is a submodule. It must be reviewed against the source and package layout.
- Dynamic-loader rows are call sites, not unique imported modules. A non-literal expression is recorded as an expression and cannot be resolved statically.
- Path-call matching is heuristic. Generic method names such as `join`, `joinpath`, `resolve` or `read_text` can produce false positives. Simple path-valued assignment chains, `Path.cwd()`/`Path.home()` origins and `Path(...).parents[index]` results are followed syntactically, but the analysis is not scope-aware; computed values, environment/configuration paths and non-literal path fragments still require manual review.
- The auditor does not execute modules, import project code, follow runtime values or inspect arbitrary custom loader wrappers.
- This audit does not replace a test-discovery baseline, runtime smoke tests, CLI checks, report producer/consumer analysis or Windows launcher validation.

## Remaining blind spots

Static AST analysis cannot reliably resolve imports or paths assembled from runtime strings, reflection, monkey-patching, plugin registries, environment variables, configuration files, subprocess command construction, native extensions or application-specific wrappers. Those need targeted manual review and runtime evidence.

## Validation status

The auditor and its nine focused tests have been committed to the reorganization branch, but neither the tests nor the full repository scan has been executed. The canonical workstation `DESKTOP-VA9BGV3` is not available through the current connection; the connected device is not a substitute.

No production Python module, test or report was moved as part of this review.
