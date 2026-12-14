#!/usr/bin/env python3
"""Read-only shortlist for Python relocation; never moves or imports project code."""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

MAP = "docs/architecture/PYTHON_MIGRATION_MAP_2026-12-13.csv"
PACKAGE = "src/nasdaq_strategy_lab/"
TEXT_SUFFIXES = {".py", ".md", ".txt", ".cmd", ".bat", ".ps1", ".sh", ".toml", ".ini", ".cfg", ".yaml", ".yml", ".json", ".html", ".htm", ".js", ".css"}
PURE_IMPORTS = {"__future__", "math", "statistics", "decimal", "fractions", "datetime", "zoneinfo", "collections", "dataclasses", "typing", "enum", "functools", "itertools", "operator", "re", "bisect", "numbers", "random"}
SENSITIVE = {"__file__", "__name__", "__import__", "exec", "eval", "open", "Path", "PurePath", "import_module", "run_module", "run_path", "spec_from_file_location", "SourceFileLoader", "chdir", "getcwd", "read_text", "read_bytes", "write_text", "write_bytes", "read_csv", "read_parquet", "to_csv", "to_parquet"}


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE)


def clean_head(root: Path) -> str:
    if git(root, "status", "--porcelain", "-z", "--untracked-files=no"):
        raise ValueError("Tracked checkout must be clean; commit or stash changes first")
    return git(root, "rev-parse", "HEAD").decode("ascii").strip()


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def source_risks(data: bytes) -> list[str]:
    try:
        tree = ast.parse(data.decode("utf-8-sig"))
    except (UnicodeError, SyntaxError):
        return ["unparseable_source"]
    risks = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(a.name.split(".")[0] not in PURE_IMPORTS for a in node.names):
                risks.add("non_allowlisted_import")
        elif isinstance(node, ast.ImportFrom):
            if node.level or (node.module or "").split(".")[0] not in PURE_IMPORTS:
                risks.add("non_allowlisted_import")
        elif isinstance(node, ast.Name) and node.id in SENSITIVE:
            risks.add("path_cli_or_dynamic_reference")
        elif isinstance(node, ast.Attribute) and node.attr in SENSITIVE:
            risks.add("path_cli_or_dynamic_reference")
    return sorted(risks)


def plan(root: Path, limit: int = 20) -> dict:
    root = root.resolve()
    if limit < 1:
        raise ValueError("limit must be positive")
    head = clean_head(root)
    tracked = set(git(root, "ls-files", "-z").decode("utf-8").rstrip("\0").split("\0"))
    if MAP not in tracked:
        raise ValueError("Migration map is not tracked")
    with (root / MAP).open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    names = [r["current_path"] for r in rows]
    roots = {p for p in tracked if "/" not in p and p.endswith(".py")}
    if len(names) != len(set(names)) or set(names) != roots:
        raise ValueError("Migration map does not match tracked root Python files")
    candidates = [r for r in rows if not r["current_path"].startswith("test_") and r["proposed_destination"].startswith(PACKAGE)]
    by_stem = {PurePosixPath(r["current_path"]).stem: r for r in candidates}
    pattern = re.compile(r"(?<![A-Za-z0-9_])(?:" + "|".join(re.escape(s) for s in sorted(by_stem, key=lambda s: (-len(s), s))) + r")(?![A-Za-z0-9_])") if by_stem else None
    refs = {s: set() for s in by_stem}
    unreadable = []
    scanned = 0
    for path in sorted(tracked):
        if PurePosixPath(path).suffix.lower() not in TEXT_SUFFIXES:
            continue
        file = root / path
        try:
            if file.is_symlink():
                raise ValueError("symlink")
            text = file.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError, ValueError):
            unreadable.append(path)
            continue
        scanned += 1
        if pattern:
            for match in pattern.finditer(text):
                if path != match.group() + ".py":
                    refs[match.group()].add(path)
    results = []
    destinations = [r["proposed_destination"].casefold() for r in candidates]
    tracked_casefold = {p.casefold() for p in tracked}
    for stem, row in sorted(by_stem.items()):
        path, dest = row["current_path"], row["proposed_destination"]
        target = PurePosixPath(dest)
        if "\\" in dest or ":" in dest or target.is_absolute() or ".." in target.parts or target.name != path:
            raise ValueError(f"Unsafe destination: {dest}")
        source = root / path
        if source.is_symlink():
            raise ValueError(f"Symlink source: {path}")
        data = source.read_bytes()
        reasons = source_risks(data)
        if blob_sha(data) != row["blob_sha"]:
            reasons.append("source_blob_mismatch")
        parent_conflict = any(str(parent).casefold() in tracked_casefold or (root / parent).is_symlink() or ((root / parent).exists() and not (root / parent).is_dir()) for parent in target.parents if str(parent) != ".")
        if destinations.count(dest.casefold()) != 1 or dest.casefold() in tracked_casefold or (root / dest).exists() or (root / dest).is_symlink() or parent_conflict:
            reasons.append("destination_conflict")
        references = sorted(refs[stem])
        results.append({"source": path, "destination": dest, "domain": row["domain"], "review_only_candidate": not reasons and not unreadable, "blockers": sorted(set(reasons)), "reference_files": references, "python_reference_files": sum(p.endswith(".py") for p in references)})
    if clean_head(root) != head:
        raise ValueError("Checkout changed during scan")
    eligible = sorted((r for r in results if r["review_only_candidate"]), key=lambda r: (r["python_reference_files"], len(r["reference_files"]), r["source"]))
    return {"head": head, "tracked_root_python": len(roots), "scanned_text_files": scanned, "unreadable_text_files": unreadable, "package_candidates": len(results), "review_only_candidates": len(eligible), "shortlist": eligible[:limit], "all_candidates": results, "migration_authorized": False, "limitations": "Literal identifier references and conservative AST hints only; dynamic callers, module initialization, external consumers, imports, test discovery and full runtime regression require review."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    print(json.dumps(plan(args.root, args.limit), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
