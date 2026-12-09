"""Restore manifest-listed, byte-verified repository equivalents; no downloads."""
from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
import zipfile

MANIFEST = "docs/LOCAL_ASSET_INTEGRITY_MANIFEST_2026-12-08.csv"

def under(root: Path, relative: str) -> Path:
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"Path outside repository: {relative}")
    return path

def matches(raw: bytes, row: dict) -> bool:
    return len(raw) == int(row["bytes"]) and hashlib.sha256(raw).hexdigest() == row["sha256"]

def recover_bytes(root: Path, row: dict) -> bytes:
    path, sep, member = row["exact_repo_copy"].partition("::")
    p = under(root, path)
    if sep:
        with zipfile.ZipFile(p) as z:
            raw = z.read(member)
    else:
        raw = p.read_bytes()
    if matches(raw, row):
        return raw
    if not sep:
        normalized = raw.replace(b"\r\n", b"\n")
        for candidate in (normalized, normalized.replace(b"\n", b"\r\n")):
            if matches(candidate, row):
                return candidate
    raise ValueError(f"Checksum mismatch: {row['exact_repo_copy']}")

def restore(root: Path, apply: bool = False) -> dict:
    root = root.resolve()
    with (root / MANIFEST).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    counts = dict(existing=0, recoverable=0, restored=0, local_only=0, outside_root=0, conflicts=0)
    for row in rows:
        relative = row["relative_path"]
        if not row["exact_repo_copy"]:
            counts["local_only"] += 1
            continue
        try:
            dest = under(root, relative)
        except ValueError:
            counts["outside_root"] += 1
            continue
        raw = recover_bytes(root, row)
        if dest.exists():
            if dest.is_file() and matches(dest.read_bytes(), row):
                counts["existing"] += 1
            else:
                print(f"CONFLICT (not overwritten): {relative}")
                counts["conflicts"] += 1
            continue
        counts["recoverable"] += 1
        if apply:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(raw)
            if not matches(dest.read_bytes(), row):
                raise ValueError(f"Post-write checksum mismatch: {relative}")
            counts["restored"] += 1
    return counts

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--apply", action="store_true", help="Write missing verified copies; default dry-run.")
    args = parser.parse_args()
    result = restore(args.root, args.apply)
    print(result)
    return 1 if result["conflicts"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
