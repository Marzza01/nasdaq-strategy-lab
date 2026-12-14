# Report producer/consumer reference audit — 2026-12-14

## Purpose

The repository contains 1,516 tracked report and generated-evidence files. Their paths must remain unchanged until the code and workflows that create, read, display or cite them are understood. The existing migration map proposes target folders based largely on names and model prefixes; it is not proof that a report can be moved safely.

A read-only reference scanner has been added at `scripts/audit_report_references.py`. It is designed to produce review leads before any report relocation. It does not move files, import project modules, execute trading logic, or open report contents as structured data.

## Inputs and output

- Report root: `reports/` by default; all files below it are indexed.
- Source scan: repository source/documentation files, plus source-like assets inside `reports/` (HTML, Markdown, JavaScript, CSS and scripts). Generated JSON/CSV/TSV/SVG/image/XLSX report artifacts are indexed as targets but are not recursively treated as source documents.
- Exclusions: VCS/virtual-environment/cache/build directories, files larger than 5 MiB, generated data/binary assets inside `reports/`, and the self-referential full-report-inventory / report-migration-map CSV catalogs.
- Output: `reports/repository_reorganization/report_reference_audit.csv` by default. The output file is excluded from its own report inventory on subsequent runs.

Run from the repository root:

```powershell
.\.venv\Scripts\python.exe scripts\audit_report_references.py
```

The CSV records source path, line, source type, reference kind, matched text, candidate report path, operation hint, confidence and (for Python) the source expression.

## Reference classes

| Class | Meaning | Confidence |
| --- | --- | --- |
| `exact_path` | A literal repository-relative path matches an indexed report path. | HIGH |
| `basename` | A report filename is mentioned without its directory. | MEDIUM if unique; LOW if duplicated |
| `unresolved_report_path` | A literal `reports/...` path is not present in the current report tree. | LOW |
| `dynamic_path_template` | A source string begins with a dynamic `reports/` path template. | LOW |
| `reports_directory_only` | A source refers to the reports directory without naming a specific file. | LOW |
| `relative_path` | An HTML/Markdown/CSS/JavaScript link resolves from its source document to an indexed report file. | HIGH |
| `unresolved_relative_path` | A relative link resolves inside `reports/`, but its target is missing from the current tree. | LOW |

## Python operation hints

The scanner uses AST call context to classify direct, literal path call sites:

- `read`: recognized readers such as `read_csv`, `read_parquet`, `read_json`, `read_text`, `load`, or `open(..., "r")`.
- `write`: recognized writers such as `to_csv`, `to_parquet`, `to_json`, `write_text`, `savefig`, `touch`, or `open(..., "w")`.
- `ambiguous`: a path constructor, copy/move/rename operation, or read/write mode that cannot be safely classified.
- `unknown`: no recognized direct call context.

Direct HTML, Markdown, CSS and JavaScript asset links are labelled `read` because they point to resources loaded or opened from the source document. Other non-Python textual references remain `unknown`. These labels are hints, not proof of runtime data flow.

## Known limitations

- The scanner does not perform variable/data-flow analysis. A call such as `to_csv(output_path)` cannot be linked to a separate assignment that built `output_path`; the literal path assignment may appear as an independent candidate.
- It cannot resolve paths built from runtime values, environment variables, configuration loaded dynamically, reflection, custom wrappers, subprocesses or plugin registries.
- A basename match can be a citation, example, stale note or unrelated mention. Duplicate basenames intentionally fan out to multiple LOW-confidence candidates.
- An exact path in ordinary Markdown or documentation is not proof that the document is an active runtime consumer. Explicit relative HTML/Markdown/CSS/JavaScript links are recorded separately as document/asset references.
- Relative-link resolution is static and document-relative. It does not evaluate HTML `<base>` elements, `srcset`, JavaScript variables/template strings, runtime DOM changes, or custom loaders. Direct literal `fetch`, `d3.json`, `d3.csv` and `axios.get` calls are recognized only when the URL is a quoted literal.
- Source-like files inside `reports/` are scanned, but generated JSON/CSV/TSV and image/SVG assets are indexed as targets rather than recursively scanned as source documents.
- Operation classification is based on recognized AST call names and literal open modes; aliases, wrappers and application-specific APIs may be missed.
- Python files with syntax errors receive a textual fallback scan, but their operation cannot be inferred from the AST.
- Only supported text/source extensions and files up to 5 MiB are scanned. Binary assets, larger files, and path tokens with spaces or non-ASCII filename characters may be missed.
- The scanner inventories the current working tree, not only Git-tracked files. Review its source paths against the Git inventory before treating a match as part of the tracked project.

## Test coverage

Thirteen focused synthetic regression tests were added in `tests/shared/test_audit_report_references.py`, covering:
1. Python read/write call classification.
2. Markdown exact-path and basename references.
3. Python docstring basename matches and source line numbers.
4. Duplicate basenames and low-confidence fan-out.
5. Dynamic report-directory and path-template references.
6. Textual fallback for Python syntax-error files.
7. Excluding the generated audit CSV from its own report inventory.
8. Excluding generated report data and report inventory catalogs from the source scan.
9. Resolving HTML links to nested report assets and sibling dashboards.
10. Resolving Markdown links relative to the document directory.
11. Recording missing relative report assets as LOW-confidence candidates.
12. Ignoring external URLs, data URLs and fragment-only links.
13. Resolving direct JavaScript fetch and CSS `url(...)` references.

Manual inspection of the 31 tracked HTML files under `reports/` confirmed concrete local dependencies, including CSV/SVG/Markdown assets in `fede_b2026_manual_review_6_unique/index.html`, CSV/JSON/SVG assets and a sibling HTML page in `fede_liquidity_cycle_review_queue/index.html`, and twelve sibling HTML links in `fede_daily_bias_chart_pair/index.html`.

The tests have not been executed. The scanner itself has not been run against the full repository. Validation remains gated on the canonical workstation `DESKTOP-VA9BGV3`; the connected non-canonical device must not be substituted.

## Migration decision

No report has been moved or renamed. After the scanner is run on the canonical workstation, review exact paths, basename candidates, dynamic references and all unresolved cases manually. Trace producers and consumers together, preserve historical outputs and timestamps, then migrate only a bounded set whose path dependencies and regression behavior are verified.
