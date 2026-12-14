#!/usr/bin/env python3
"""Inventory references to tracked report outputs without executing project code.

Exact paths and unique basenames are useful leads. A reference is not proof that
a file is read, written, or still used; unresolved and dynamic references remain
explicitly classified for manual review.
"""
from __future__ import annotations

import argparse
import ast
import csv
import re
from collections import defaultdict
from pathlib import Path
from typing import Iterable
from urllib.parse import unquote, urlsplit

EXCLUDED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "node_modules", "site-packages",
    "build", "dist",
}
SOURCE_EXTENSIONS = {
    ".py", ".pyw", ".md", ".markdown", ".mdx", ".rst", ".txt",
    ".html", ".htm", ".js", ".jsx", ".ts", ".tsx", ".css", ".json",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".ps1", ".cmd",
    ".bat", ".sh", ".sql", ".csv", ".tsv", ".xml", ".ipynb",
}
REPORT_SOURCE_EXTENSIONS = {
    ".py", ".pyw", ".md", ".markdown", ".mdx", ".rst", ".txt",
    ".html", ".htm", ".js", ".jsx", ".ts", ".tsx", ".css",
    ".ps1", ".cmd", ".bat", ".sh", ".sql", ".xml",
}
HTML_LINK = re.compile(
    r"""(?:href|src|data|poster|action)\s*=\s*["']([^"']+)["']""",
    re.IGNORECASE,
)
MARKDOWN_LINK = re.compile(r"""\]\(\s*<?([^\s)>]+)""")
CSS_URL = re.compile(r"""url\(\s*["']?([^)"']+)""", re.IGNORECASE)
SCRIPT_LOAD = re.compile(
    r"""(?:fetch|d3\.json|d3\.csv|axios\.get)\s*\(\s*["']([^"']+)["']""",
    re.IGNORECASE,
)
MAX_SOURCE_BYTES = 5 * 1024 * 1024
REPORT_PATH = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:\./)?reports(?:[/\\][A-Za-z0-9_.-]+)+"
)
FILENAME_TOKEN = re.compile(
    r"(?<![A-Za-z0-9_./\\-])[A-Za-z0-9_.-]+\.[A-Za-z0-9]{1,10}"
)
REPORTS_DIR_TOKEN = re.compile(
    r"(?<![A-Za-z0-9_.-])reports(?:[/\\]|(?=$))"
)
CALL_WRITERS = {
    "to_csv", "to_parquet", "to_json", "to_excel", "to_pickle",
    "to_feather", "to_hdf", "write_text", "write_bytes", "savefig",
    "touch",
}
CALL_READERS = {
    "read_csv", "read_parquet", "read_json", "read_excel",
    "read_pickle", "read_feather", "read_hdf", "read_text",
    "read_bytes", "load",
}
CALL_MUTATORS = {"copy", "copy2", "move", "replace", "rename"}
CATALOG_NAME = re.compile(
    r"^(?:REPORT_FULL_INVENTORY|REPORT_MIGRATION_MAP)(?:_.*)?\.csv$",
    re.IGNORECASE,
)


def normalize_path(value: str) -> str:
    value = value.replace(chr(96), "").strip().strip("'\"<> \t\r\n")
    value = value.replace("\\", "/")
    while value.startswith("./"):
        value = value[2:]
    return value.rstrip(".,;:!?)]}")


def report_files(report_root: Path, root: Path, output: Path) -> list[str]:
    found = []
    output = output.resolve()
    for path in report_root.rglob("*"):
        if not path.is_file() or path.resolve() == output:
            continue
        try:
            relative = path.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            continue
        found.append(relative)
    return sorted(found)


def source_files(root: Path, report_root: Path, output: Path) -> Iterable[Path]:
    root = root.resolve()
    report_root = report_root.resolve()
    output = output.resolve()
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in SOURCE_EXTENSIONS:
            continue
        try:
            relative = path.resolve().relative_to(root)
        except ValueError:
            continue
        if any(part in EXCLUDED_DIRS for part in relative.parts):
            continue
        try:
            path.resolve().relative_to(report_root)
            in_report_tree = True
        except ValueError:
            in_report_tree = False
        if in_report_tree and path.suffix.lower() not in REPORT_SOURCE_EXTENSIONS:
            continue
        if path.resolve() == output:
            continue
        if CATALOG_NAME.match(path.name):
            continue
        try:
            if path.stat().st_size > MAX_SOURCE_BYTES:
                continue
        except OSError:
            continue
        yield path


def call_operation(call: ast.Call) -> str:
    name = dotted_name(call.func)
    leaf = name.rsplit(".", 1)[-1]
    if leaf in CALL_WRITERS:
        return "write"
    if leaf in CALL_READERS:
        return "read"
    if leaf in CALL_MUTATORS:
        return "ambiguous"
    if leaf == "open":
        mode = "r"
        if len(call.args) > 1 and isinstance(call.args[1], ast.Constant):
            mode = str(call.args[1].value)
        for item in call.keywords:
            if item.arg == "mode" and isinstance(item.value, ast.Constant):
                mode = str(item.value.value)
        if "+" in mode:
            return "ambiguous"
        if any(flag in mode for flag in ("w", "a", "x")):
            return "write"
        if "r" in mode or mode == "":
            return "read"
        return "ambiguous"
    if leaf in {"Path", "PurePath", "PosixPath", "WindowsPath"}:
        return "ambiguous"
    return "unknown"


def dotted_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = dotted_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def operation_for(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> str:
    current = node
    saw_ambiguous_call = False
    while current in parents:
        current = parents[current]
        if isinstance(current, ast.Call):
            operation = call_operation(current)
            if operation in {"read", "write"}:
                return operation
            if operation == "ambiguous":
                saw_ambiguous_call = True
    return "ambiguous" if saw_ambiguous_call else "unknown"


def add_reference(
    rows: list[list[object]],
    seen: set[tuple[object, ...]],
    source_path: str,
    line: int,
    source_type: str,
    reference_kind: str,
    matched_text: str,
    report_path: str,
    operation: str,
    confidence: str,
    expression: str = "",
) -> None:
    row = (
        source_path, line, source_type, reference_kind, matched_text,
        report_path, operation, confidence, expression,
    )
    if row not in seen:
        seen.add(row)
        rows.append(list(row))


def python_references(
    relative: str,
    content: str,
    report_set: set[str],
    basename_map: dict[str, list[str]],
    rows: list[list[object]],
    seen: set[tuple[object, ...]],
) -> bool:
    try:
        tree = ast.parse(content, filename=relative)
    except SyntaxError:
        return False

    parents: dict[ast.AST, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent

    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
            continue
        value = node.value
        operation = operation_for(node, parents)
        line = getattr(node, "lineno", 1)
        matched_any = False

        exact_spans: list[tuple[int, int]] = []
        expression = ast.get_source_segment(content, node) or ""

        def line_for_offset(offset: int) -> int:
            return line + value.count("\n", 0, offset)

        for match in REPORT_PATH.finditer(value):
            token = normalize_path(match.group(0))
            exact_spans.append(match.span())
            if token in report_set:
                add_reference(
                    rows, seen, relative, line_for_offset(match.start()),
                    "python", "exact_path", match.group(0), token,
                    operation, "high", expression,
                )
            else:
                add_reference(
                    rows, seen, relative, line_for_offset(match.start()),
                    "python", "unresolved_report_path", match.group(0), "",
                    operation, "low", expression,
                )
            matched_any = True

        for match in FILENAME_TOKEN.finditer(value):
            if any(
                match.start() >= start and match.end() <= end
                for start, end in exact_spans
            ):
                continue
            basename = match.group(0)
            if basename not in basename_map:
                continue
            candidates = basename_map[basename]
            for candidate in candidates:
                add_reference(
                    rows, seen, relative, line_for_offset(match.start()),
                    "python", "basename", basename, candidate, operation,
                    "medium" if len(candidates) == 1 else "low", expression,
                )
            matched_any = True

        if not matched_any:
            for match in REPORTS_DIR_TOKEN.finditer(value):
                reference_kind = (
                    "dynamic_path_template"
                    if match.group(0).endswith(("/", "\\"))
                    else "reports_directory_only"
                )
                add_reference(
                    rows, seen, relative, line_for_offset(match.start()),
                    "python", reference_kind, match.group(0), "",
                    operation, "low", expression,
                )

    return True


def resolve_report_reference(
    raw_reference: str,
    source_relative: str,
    root: Path,
    report_root: Path,
    report_set: set[str],
) -> tuple[str, str, str] | None:
    raw_reference = raw_reference.strip().strip("<>")
    if not raw_reference or raw_reference.startswith("#"):
        return None

    try:
        parsed = urlsplit(raw_reference)
    except ValueError:
        return None
    if parsed.scheme or parsed.netloc:
        return None
    reference_path = unquote(parsed.path).replace("\\", "/")
    if not reference_path or reference_path.endswith("/"):
        return None
    if reference_path.startswith("/"):
        candidate = root / reference_path.lstrip("/")
    elif reference_path.startswith("reports/"):
        candidate = root / reference_path
    else:
        candidate = (root / source_relative).parent / reference_path

    try:
        resolved = candidate.resolve(strict=False)
        resolved.relative_to(report_root)
        root_relative = resolved.relative_to(root).as_posix()
    except ValueError:
        return None

    if not resolved.suffix:
        return None
    if root_relative in report_set:
        return "relative_path", root_relative, "high"
    return "unresolved_relative_path", root_relative, "low"


def text_references(
    relative: str,
    content: str,
    report_set: set[str],
    basename_map: dict[str, list[str]],
    rows: list[list[object]],
    seen: set[tuple[object, ...]],
    root: Path,
    report_root: Path,
) -> None:
    suffix = Path(relative).suffix.lower()
    source_type = (
        "html" if suffix in {".html", ".htm"}
        else "markdown" if suffix in {".md", ".markdown", ".mdx", ".rst"}
        else "css" if suffix == ".css"
        else "javascript" if suffix in {".js", ".jsx", ".ts", ".tsx"}
        else "text"
    )
    link_patterns = []
    if suffix in {".html", ".htm"}:
        link_patterns.extend([HTML_LINK, SCRIPT_LOAD])
    elif suffix in {".md", ".markdown", ".mdx", ".rst"}:
        link_patterns.append(MARKDOWN_LINK)
    elif suffix == ".css":
        link_patterns.append(CSS_URL)
    elif suffix in {".js", ".jsx", ".ts", ".tsx"}:
        link_patterns.append(SCRIPT_LOAD)

    for line_number, line in enumerate(content.splitlines(), 1):
        exact_spans: list[tuple[int, int]] = []
        for pattern in link_patterns:
            for match in pattern.finditer(line):
                raw_reference = match.group(1)
                resolved = resolve_report_reference(
                    raw_reference, relative, root, report_root, report_set
                )
                if resolved is None:
                    continue
                reference_kind, report_path, confidence = resolved
                exact_spans.append(match.span(1))
                add_reference(
                    rows, seen, relative, line_number, source_type,
                    reference_kind, raw_reference, report_path, "read",
                    confidence, match.group(0),
                )

        for match in REPORT_PATH.finditer(line):
            if any(
                match.start() < end and match.end() > start
                for start, end in exact_spans
            ):
                continue
            token = normalize_path(match.group(0))
            exact_spans.append(match.span())
            if token in report_set:
                add_reference(
                    rows, seen, relative, line_number, "text", "exact_path",
                    match.group(0), token, "unknown", "high",
                )
            else:
                add_reference(
                    rows, seen, relative, line_number, "text",
                    "unresolved_report_path", match.group(0), "",
                    "unknown", "low",
                )

        for match in FILENAME_TOKEN.finditer(line):
            if any(match.start() >= start and match.end() <= end for start, end in exact_spans):
                continue
            token = match.group(0)
            if token not in basename_map:
                continue
            candidates = basename_map[token]
            for candidate in candidates:
                add_reference(
                    rows, seen, relative, line_number, "text", "basename",
                    token, candidate, "unknown",
                    "medium" if len(candidates) == 1 else "low",
                )

        if not exact_spans:
            for match in REPORTS_DIR_TOKEN.finditer(line):
                reference_kind = (
                    "dynamic_path_template"
                    if match.group(0).endswith(("/", "\\"))
                    else "reports_directory_only"
                )
                add_reference(
                    rows, seen, relative, line_number, "text",
                    reference_kind, match.group(0), "", "unknown", "low",
                )


def audit(root: Path, output: Path, report_root: Path | None = None) -> dict[str, int | Path]:
    root = root.resolve(strict=True)
    report_root = (report_root or (root / "reports")).resolve(strict=True)
    try:
        report_root.relative_to(root)
    except ValueError as error:
        raise ValueError("Report root must be inside the repository") from error

    reports = report_files(report_root, root, output)
    report_set = set(reports)
    basename_map: dict[str, list[str]] = defaultdict(list)
    for report in reports:
        basename_map[Path(report).name].append(report)

    rows: list[list[object]] = []
    seen: set[tuple[object, ...]] = set()
    scanned = 0
    parsed_python = 0
    python_parse_errors = 0
    report_source_files_scanned = 0

    for path in source_files(root, report_root, output):
        scanned += 1
        relative = path.relative_to(root).as_posix()
        try:
            path.resolve().relative_to(report_root)
            report_source_files_scanned += 1
        except ValueError:
            pass
        try:
            content = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue

        if path.suffix.lower() in {".py", ".pyw"}:
            if python_references(
                relative, content, report_set, basename_map, rows, seen
            ):
                parsed_python += 1
            else:
                python_parse_errors += 1
                text_references(
                    relative, content, report_set, basename_map, rows, seen,
                    root, report_root,
                )
        else:
            text_references(
                relative, content, report_set, basename_map, rows, seen,
                root, report_root,
            )

    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    rows.sort(key=lambda row: (str(row[0]), int(row[1]), str(row[3]), str(row[5])))
    with output.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow([
            "source_path", "line", "source_type", "reference_kind",
            "matched_text", "report_path", "operation", "confidence",
            "source_expression",
        ])
        writer.writerows(rows)

    counts: dict[str, int | Path] = {
        "report_files_indexed": len(reports),
        "source_files_scanned": scanned,
        "report_source_files_scanned": report_source_files_scanned,
        "python_files_parsed": parsed_python,
        "python_parse_errors": python_parse_errors,
        "references_found": len(rows),
        "exact_path_references": sum(row[3] == "exact_path" for row in rows),
        "basename_references": sum(row[3] == "basename" for row in rows),
        "unresolved_report_paths": sum(
            row[3] == "unresolved_report_path" for row in rows
        ),
        "reports_directory_only_references": sum(
            row[3] == "reports_directory_only" for row in rows
        ),
        "dynamic_path_templates": sum(
            row[3] == "dynamic_path_template" for row in rows
        ),
        "relative_path_references": sum(
            row[3] == "relative_path" for row in rows
        ),
        "unresolved_relative_paths": sum(
            row[3] == "unresolved_relative_path" for row in rows
        ),
        "output": output,
    }
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[1],
        help="Repository root (defaults to the parent of scripts/).",
    )
    parser.add_argument(
        "--report-root", type=Path, default=None,
        help="Report directory (defaults to reports/ under the repository root).",
    )
    parser.add_argument(
        "--output", type=Path, default=None,
        help="CSV output path; defaults to reports/repository_reorganization/report_reference_audit.csv.",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    output = (
        args.output.resolve()
        if args.output
        else root / "reports" / "repository_reorganization" / "report_reference_audit.csv"
    )
    result = audit(root, output, args.report_root)
    for key, value in result.items():
        print(f"{key}: {value}")
    return 0 if result["python_parse_errors"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
