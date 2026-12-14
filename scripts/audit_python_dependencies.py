#!/usr/bin/env python3
"""Static inventory of Python imports, dynamic imports and path assumptions.

This script does not import project modules or execute trading code. It reads
Python source, emits CSV audit files, and is intended to run before any module
or test relocation.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import sys
from pathlib import Path
from typing import Iterable

EXCLUDED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "site-packages", "build", "dist",
}


def python_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*.py"):
        try:
            relative = path.relative_to(root)
        except ValueError:
            continue
        if any(part in EXCLUDED_DIRS for part in relative.parts):
            continue
        yield path


def module_name(path: Path, root: Path) -> str:
    relative = path.relative_to(root).with_suffix("")
    parts = list(relative.parts)
    if parts and parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def main_guard(node: ast.If) -> bool:
    test = node.test
    if not isinstance(test, ast.Compare) or len(test.ops) != 1:
        return False
    if not isinstance(test.ops[0], ast.Eq) or len(test.comparators) != 1:
        return False
    left, right = test.left, test.comparators[0]
    return (
        isinstance(left, ast.Name)
        and left.id == "__name__"
        and isinstance(right, ast.Constant)
        and right.value == "__main__"
    ) or (
        isinstance(right, ast.Name)
        and right.id == "__name__"
        and isinstance(left, ast.Constant)
        and left.value == "__main__"
    )


def write_csv(path: Path, headers: list[str], rows: list[list[object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(headers)
        writer.writerows(rows)


def audit(root: Path, output_dir: Path) -> dict[str, int]:
    root = root.resolve()
    output_dir = output_dir.resolve()
    files = sorted(python_files(root))
    root_modules = {
        path.stem for path in root.glob("*.py") if path.is_file()
    }

    inventory_rows: list[list[object]] = []
    import_rows: list[list[object]] = []
    path_rows: list[list[object]] = []
    error_rows: list[list[object]] = []
    dynamic_count = 0
    file_ref_count = 0
    entrypoint_count = 0

    for path in files:
        relative = path.relative_to(root).as_posix()
        source_bytes = path.read_bytes()
        source = source_bytes.decode("utf-8-sig", errors="replace")
        digest = hashlib.sha256(source_bytes).hexdigest()
        lines = source.splitlines()
        try:
            tree = ast.parse(source, filename=relative)
        except SyntaxError as error:
            error_rows.append([
                relative, error.lineno or "", error.offset or "",
                error.msg, digest,
            ])
            inventory_rows.append([
                relative, module_name(path, root), "test" if path.name.startswith("test_") else "source",
                len(lines), digest, 0, 0, 0, 0, 0, 0, "syntax_error",
            ])
            continue

        imports: list[tuple[int, str, str]] = []
        dynamic_imports = 0
        file_refs = 0
        has_main = False
        function_count = 0
        class_count = 0

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported = alias.name
                    imports.append((node.lineno, imported, "static"))
            elif isinstance(node, ast.ImportFrom):
                imported = ("." * node.level) + (node.module or "")
                imports.append((node.lineno, imported, "static"))
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                function_count += 1
            elif isinstance(node, ast.ClassDef):
                class_count += 1
            elif isinstance(node, ast.If) and main_guard(node):
                has_main = True
            elif isinstance(node, ast.Name) and node.id == "__file__":
                file_refs += 1
                segment = ast.get_source_segment(source, node) or "__file__"
                path_rows.append([relative, node.lineno, segment])
            elif isinstance(node, ast.Call):
                target = ""
                if isinstance(node.func, ast.Name) and node.func.id == "__import__":
                    target = "__import__"
                elif (
                    isinstance(node.func, ast.Attribute)
                    and node.func.attr == "import_module"
                ):
                    target = "import_module"
                if target and node.args and isinstance(node.args[0], ast.Constant):
                    if isinstance(node.args[0].value, str):
                        dynamic_imports += 1
                        imports.append((node.lineno, node.args[0].value, "dynamic"))

        for line, imported, kind in imports:
            top_level = imported.lstrip(".").split(".", 1)[0]
            if top_level in root_modules or kind == "dynamic":
                import_rows.append([relative, line, imported, kind])

        dynamic_count += dynamic_imports
        file_ref_count += file_refs
        entrypoint_count += int(has_main)
        category = (
            "smoke" if path.name.startswith("smoke_")
            else "test" if path.name.startswith("test_")
            else "fede" if path.name.startswith("fede_")
            else "fabio" if path.name.startswith("fabio_")
            else "hybrid" if path.name.startswith("hybrid_")
            else "shared"
        )
        inventory_rows.append([
            relative, module_name(path, root), category, len(lines), digest,
            len(imports), sum(1 for _, _, kind in imports if kind == "dynamic"),
            file_refs, int(has_main), function_count, class_count, "ok",
        ])

    write_csv(
        output_dir / "python_file_inventory.csv",
        ["path", "module_name", "category", "lines", "sha256", "import_count",
         "dynamic_import_count", "file_reference_count", "has_main_guard",
         "function_count", "class_count", "parse_status"],
        inventory_rows,
    )
    write_csv(
        output_dir / "python_import_edges.csv",
        ["importer", "line", "imported_module", "kind"],
        import_rows,
    )
    write_csv(
        output_dir / "python_path_references.csv",
        ["path", "line", "source_expression"],
        path_rows,
    )
    write_csv(
        output_dir / "python_parse_errors.csv",
        ["path", "line", "column", "error", "sha256"],
        error_rows,
    )

    return {
        "python_files": len(files),
        "import_edges": len(import_rows),
        "dynamic_imports": dynamic_count,
        "file_references": file_ref_count,
        "main_guards": entrypoint_count,
        "syntax_errors": len(error_rows),
    }


def cli() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Defaults to reports/repository_reorganization under the repository root.",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    output_dir = (
        args.output_dir.resolve()
        if args.output_dir
        else root / "reports" / "repository_reorganization"
    )
    summary = audit(root, output_dir)
    for key, value in summary.items():
        print(f"{key}: {value}")
    print(f"output_dir: {output_dir}")
    return 1 if summary["syntax_errors"] else 0


if __name__ == "__main__":
    raise SystemExit(cli())
