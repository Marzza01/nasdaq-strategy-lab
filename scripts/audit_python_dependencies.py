#!/usr/bin/env python3
"""Static inventory of Python imports, dynamic loaders and path assumptions.

This tool parses source with ast; it does not import project modules or execute
trading code. Its results are review leads, not proof that a relocation is safe.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
from pathlib import Path
from typing import Iterable

EXCLUDED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "site-packages", "build", "dist",
}
PATH_CALL_LEAVES = {
    "Path", "PurePath", "PosixPath", "WindowsPath",
    "resolve", "absolute", "relative_to", "cwd", "home",
    "abspath", "realpath", "relpath", "dirname", "basename",
    "join", "joinpath", "getcwd", "chdir", "expanduser", "glob", "rglob",
    "open", "read_text", "read_bytes", "write_text", "write_bytes",
    "read_csv", "read_parquet", "read_json", "read_excel",
    "read_pickle", "read_feather", "read_hdf",
    "to_csv", "to_parquet", "to_json", "to_excel",
    "to_pickle", "to_feather", "to_hdf",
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


def dotted_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = dotted_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def source_expression(node: ast.AST, source: str) -> str:
    return ast.get_source_segment(source, node) or ast.dump(
        node, include_attributes=False
    )


def literal_string(node: ast.AST | None) -> str:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return ""


def positional_or_keyword(
    call: ast.Call, position: int, keyword: str | None = None
) -> ast.AST | None:
    if len(call.args) > position:
        return call.args[position]
    fallbacks = {
        0: ("name", "module", "mod_name", "path_name", "path",
            "filepath_or_buffer", "path_or_buf"),
        1: ("location", "path", "filename"),
    }
    candidates = ([keyword] if keyword else []) + list(fallbacks.get(position, ()))
    for candidate in candidates:
        for item in call.keywords:
            if item.arg == candidate:
                return item.value
    return None


def path_arguments(call: ast.Call, operation: str) -> list[ast.AST]:
    """Return all explicit positional components for path-composition calls.

    Later arguments to join/path constructors are dependencies too, e.g.
    join(ROOT, "data", "file.csv"). Other calls keep their primary path arg.
    """
    if operation in {
        "Path", "PurePath", "PosixPath", "WindowsPath",
        "join", "joinpath", "relative_to",
    }:
        return list(call.args)
    argument = positional_or_keyword(call, 0, "path")
    return [argument] if argument is not None else []


def is_path_expression(
    node: ast.AST, aliases: dict[str, str], path_names: set[str]
) -> bool:
    """Heuristically identify pathlib-style expressions used in path joins."""
    if isinstance(node, ast.Name):
        return node.id == "__file__" or node.id in path_names
    if isinstance(node, ast.Call):
        leaf = dotted_name(node.func).rsplit(".", 1)[-1]
        canonical = aliases.get(leaf, leaf)
        return canonical in {
            "Path", "PurePath", "PosixPath", "WindowsPath",
            "resolve", "absolute", "relative_to", "join", "joinpath",
            "cwd", "home", "abspath", "realpath", "relpath",
            "dirname", "expanduser",
        }
    if isinstance(node, ast.Attribute) and node.attr in {"parent", "parents"}:
        return is_path_expression(node.value, aliases, path_names)
    if (
        isinstance(node, ast.Subscript)
        and isinstance(node.value, ast.Attribute)
        and node.value.attr == "parents"
    ):
        return is_path_expression(node.value.value, aliases, path_names)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        return (
            is_path_expression(node.left, aliases, path_names)
            or is_path_expression(node.right, aliases, path_names)
        )
    return False


def assigned_target_names(target: ast.AST) -> set[str]:
    if isinstance(target, ast.Name):
        return {target.id}
    if isinstance(target, (ast.Tuple, ast.List)):
        names: set[str] = set()
        for element in target.elts:
            names.update(assigned_target_names(element))
        return names
    return set()


def path_variable_names(tree: ast.AST, aliases: dict[str, str]) -> set[str]:
    """Collect simple local names assigned from recognizable path expressions.

    This is a syntactic hint, not scope-aware data-flow analysis. A name assigned
    a path in any scope may be over-approximated if it is reused elsewhere.
    """
    path_names: set[str] = set()
    assignments = sorted(
        (
            node for node in ast.walk(tree)
            if isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr))
        ),
        key=lambda node: getattr(node, "lineno", 0),
    )
    for node in assignments:
        value = node.value
        if not is_path_expression(value, aliases, path_names):
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        for target in targets:
            path_names.update(assigned_target_names(target))
    return path_names


def import_aliases(
    tree: ast.AST,
) -> tuple[dict[str, str], dict[str, str], set[str], set[str]]:
    dynamic: dict[str, str] = {}
    path_calls: dict[str, str] = {}
    sys_aliases = {"sys"}
    sys_path_aliases: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "sys":
                    sys_aliases.add(alias.asname or "sys")
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                bound_name = alias.asname or alias.name
                if node.module == "importlib" and alias.name == "import_module":
                    dynamic[bound_name] = "import_module"
                elif node.module == "importlib.util" and alias.name in {
                    "find_spec", "spec_from_file_location"
                }:
                    dynamic[bound_name] = alias.name
                elif node.module == "runpy" and alias.name in {
                    "run_module", "run_path"
                }:
                    dynamic[bound_name] = alias.name
                elif node.module == "importlib.machinery" and alias.name in {
                    "SourceFileLoader", "SourcelessFileLoader"
                }:
                    dynamic[bound_name] = alias.name

                if node.module == "pathlib" and alias.name in {
                    "Path", "PurePath", "PosixPath", "WindowsPath"
                }:
                    path_calls[bound_name] = alias.name
                elif node.module == "os" and alias.name in {"chdir", "getcwd"}:
                    path_calls[bound_name] = alias.name
                elif node.module == "os.path" and alias.name in PATH_CALL_LEAVES:
                    path_calls[bound_name] = alias.name
                elif node.module == "sys" and alias.name == "path":
                    sys_path_aliases.add(bound_name)

    return dynamic, path_calls, sys_aliases, sys_path_aliases


def dynamic_call_info(
    call: ast.Call, aliases: dict[str, str]
) -> tuple[str, int | None, int | None, str] | None:
    name = dotted_name(call.func)
    leaf = name.rsplit(".", 1)[-1]
    leaf = aliases.get(leaf, leaf)

    if leaf in {"__import__", "import_module", "find_spec"}:
        return leaf, 0, None, "import"
    if leaf == "spec_from_file_location":
        return leaf, 0, 1, "import"
    if leaf in {"SourceFileLoader", "SourcelessFileLoader"}:
        return leaf, 0, 1, "import"
    if leaf == "run_module":
        return leaf, 0, None, "import"
    if leaf == "run_path":
        return leaf, None, 0, "import"
    if leaf == "exec_module":
        return leaf, None, None, "import"
    if isinstance(call.func, ast.Name) and call.func.id in {"exec", "eval"}:
        return call.func.id, None, 0, "dynamic_code"
    return None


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
    local_top_levels = set(root_modules)
    local_top_levels.update(
        path.relative_to(root).parts[0]
        for path in files
        if len(path.relative_to(root).parts) > 1
    )

    inventory_rows: list[list[object]] = []
    import_rows: list[list[object]] = []
    path_rows: list[list[object]] = []
    dynamic_rows: list[list[object]] = []
    error_rows: list[list[object]] = []
    dynamic_count = 0
    dynamic_code_count = 0
    file_ref_count = 0
    path_ref_count = 0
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
                relative, module_name(path, root),
                "test" if path.name.startswith("test_") else "source",
                len(lines), digest, 0, 0, 0, 0, 0, 0, "syntax_error",
            ])
            continue

        dynamic_alias_map, path_call_aliases, sys_aliases, sys_path_aliases = (
            import_aliases(tree)
        )
        path_names = path_variable_names(tree, path_call_aliases)
        imports: list[tuple[int, str, str]] = []
        file_refs = 0
        path_refs = 0
        dynamic_imports = 0
        dynamic_code_calls = 0
        has_main = False
        function_count = 0
        class_count = 0

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append((node.lineno, alias.name, "static"))
            elif isinstance(node, ast.ImportFrom):
                imported = ("." * node.level) + (node.module or "")
                imports.append((node.lineno, imported, "static"))
                for alias in node.names:
                    if alias.name != "*":
                        member_candidate = (
                            imported + alias.name
                            if node.module is None
                            else imported + "." + alias.name
                        )
                        imports.append((
                            node.lineno, member_candidate, "static_member_candidate"
                        ))
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                function_count += 1
            elif isinstance(node, ast.ClassDef):
                class_count += 1
            elif isinstance(node, ast.If) and main_guard(node):
                has_main = True

            if isinstance(node, ast.Name) and node.id == "__file__":
                file_refs += 1
                path_refs += 1
                path_rows.append([
                    relative, node.lineno, "__file__",
                    source_expression(node, source), "",
                ])

            if isinstance(node, ast.Attribute):
                is_sys_path = (
                    node.attr == "path"
                    and isinstance(node.value, ast.Name)
                    and node.value.id in sys_aliases
                )
                if is_sys_path:
                    path_refs += 1
                    path_rows.append([
                        relative, node.lineno, "sys.path",
                        source_expression(node, source), "",
                    ])

            if isinstance(node, ast.Name) and node.id in sys_path_aliases:
                path_refs += 1
                path_rows.append([
                    relative, node.lineno, "sys.path",
                    source_expression(node, source), "",
                ])

            if (
                isinstance(node, ast.BinOp)
                and isinstance(node.op, ast.Div)
                and (
                    is_path_expression(node.left, path_call_aliases, path_names)
                    or is_path_expression(node.right, path_call_aliases, path_names)
                )
            ):
                for component in (node.left, node.right):
                    path_refs += 1
                    path_rows.append([
                        relative, node.lineno, "path_division",
                        source_expression(node, source),
                        source_expression(component, source),
                    ])

            if not isinstance(node, ast.Call):
                continue

            call_name = dotted_name(node.func)
            call_leaf = call_name.rsplit(".", 1)[-1]
            canonical_path_call = path_call_aliases.get(call_leaf, call_leaf)
            if canonical_path_call in PATH_CALL_LEAVES:
                for path_argument in path_arguments(node, canonical_path_call):
                    path_refs += 1
                    path_rows.append([
                        relative, node.lineno, canonical_path_call,
                        source_expression(node, source),
                        source_expression(path_argument, source),
                    ])

            dynamic = dynamic_call_info(node, dynamic_alias_map)
            if dynamic is None:
                continue
            loader, module_position, location_position, classification = dynamic
            module_node = (
                positional_or_keyword(node, module_position)
                if module_position is not None else None
            )
            location_node = (
                positional_or_keyword(node, location_position, "path")
                if location_position is not None else None
            )
            module_expr = (
                source_expression(module_node, source) if module_node else ""
            )
            location_expr = (
                source_expression(location_node, source) if location_node else ""
            )
            dynamic_rows.append([
                relative, node.lineno, loader, module_expr, location_expr,
                classification,
            ])
            if classification == "import":
                dynamic_imports += 1
                module_literal = literal_string(module_node)
                if module_literal:
                    imports.append((node.lineno, module_literal, "dynamic"))
            else:
                dynamic_code_calls += 1

        for line, imported, kind in imports:
            top_level = imported.lstrip(".").split(".", 1)[0]
            if imported.startswith(".") or top_level in local_top_levels:
                import_rows.append([relative, line, imported, kind])

        dynamic_count += dynamic_imports
        dynamic_code_count += dynamic_code_calls
        file_ref_count += file_refs
        path_ref_count += path_refs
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
            len(imports), dynamic_imports, file_refs, int(has_main),
            function_count, class_count, "ok",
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
        ["path", "line", "pattern", "source_expression", "path_expression"],
        path_rows,
    )
    write_csv(
        output_dir / "python_dynamic_loading.csv",
        ["path", "line", "loader", "module_expression",
         "location_expression", "classification"],
        dynamic_rows,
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
        "dynamic_code_calls": dynamic_code_count,
        "file_references": file_ref_count,
        "path_sensitive_references": path_ref_count,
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
