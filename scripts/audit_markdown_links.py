#!/usr/bin/env python3
"""Audit local Markdown/HTML links without executing or fetching them.

The audit is read-only except for its CSV report. It checks relative links,
repository-root links, Markdown reference definitions and HTML href/src
attributes. External URLs and fragments are not fetched or validated.
"""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

EXCLUDED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "node_modules", "build", "dist",
}
MARKDOWN_EXTENSIONS = {".md", ".markdown", ".mdx"}
INLINE_LINK = re.compile(
    r"!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))",
    re.MULTILINE,
)
REFERENCE_DEFINITION = re.compile(
    r"^\s*\[[^\]]+\]:\s*(?:<([^>]+)>|(\S+))",
    re.MULTILINE,
)
HTML_LINK = re.compile(
    r"\b(?:href|src)\s*=\s*[\"']([^\"']+)[\"']",
    re.IGNORECASE,
)


def markdown_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in MARKDOWN_EXTENSIONS:
            continue
        try:
            relative = path.relative_to(root)
        except ValueError:
            continue
        if any(part in EXCLUDED_DIRS for part in relative.parts):
            continue
        yield path


def extract_targets(text: str):
    for pattern in (INLINE_LINK, REFERENCE_DEFINITION):
        for match in pattern.finditer(text):
            target = match.group(1) or match.group(2)
            if target:
                yield match.start(), target, "markdown"
    for match in HTML_LINK.finditer(text):
        yield match.start(), match.group(1), "html"


def resolve_target(source: Path, target: str, root: Path):
    target = target.strip()
    if not target or target.startswith("#"):
        return None, "fragment_only"

    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc:
        return None, "external_or_non_repo"

    raw_path = unquote(parsed.path).replace(chr(92), "/")
    if not raw_path:
        return None, "fragment_only"

    candidate = (
        root / raw_path.lstrip("/")
        if raw_path.startswith("/")
        else source.parent / raw_path
    )
    candidate = candidate.resolve(strict=False)
    root = root.resolve(strict=True)

    try:
        resolved = candidate.relative_to(root).as_posix()
    except ValueError:
        return candidate.as_posix(), "outside_repository"

    return resolved, "ok" if candidate.exists() else "missing"


def audit(root: Path, output: Path):
    root = root.resolve(strict=True)
    rows = []
    files_scanned = 0
    links_checked = 0
    missing = 0
    outside = 0

    for source in markdown_files(root):
        files_scanned += 1
        text = source.read_text(encoding="utf-8-sig", errors="replace")
        for offset, target, kind in extract_targets(text):
            resolved, status = resolve_target(source, target, root)
            if status in {"fragment_only", "external_or_non_repo"}:
                continue
            links_checked += 1
            line = text.count("\n", 0, offset) + 1
            if status == "missing":
                missing += 1
            elif status == "outside_repository":
                outside += 1
            rows.append([
                source.relative_to(root).as_posix(),
                line,
                kind,
                target,
                resolved or "",
                status,
            ])

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow([
            "source_path", "line", "link_kind", "target",
            "resolved_path", "status",
        ])
        writer.writerows(rows)

    return {
        "markdown_files_scanned": files_scanned,
        "internal_links_checked": links_checked,
        "missing_links": missing,
        "outside_repository_links": outside,
        "report": output,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root (defaults to the parent of scripts/).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="CSV output path; defaults to reports/repository_reorganization/markdown_link_audit.csv.",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output.resolve() if args.output else (
        root / "reports" / "repository_reorganization" / "markdown_link_audit.csv"
    )
    result = audit(root, output)
    for key, value in result.items():
        print(f"{key}: {value}")
    return 1 if result["missing_links"] or result["outside_repository_links"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
