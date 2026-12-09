"""Build/verify/restore a private local-only asset pack; never uploads data."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import zipfile

MANIFEST = "docs/LOCAL_ASSET_INTEGRITY_MANIFEST_2026-12-08.csv"
CHUNK = 1024 * 1024

def asset_path(root, relative):
    path = PurePosixPath(relative)
    parts = path.parts
    if path.is_absolute() or not parts or any(":" in x or chr(92) in x for x in parts):
        raise ValueError(f"Invalid relative path: {relative}")
    if parts[0] == "..":
        if len(parts) != 2 or parts[1] in (".", ".."):
            raise ValueError(f"Invalid parent archive: {relative}")
        base = root.resolve().parent
        dest = (base / parts[1]).resolve()
        if dest.parent != base:
            raise ValueError(f"Parent path escapes: {relative}")
    else:
        if ".." in parts:
            raise ValueError(f"Invalid traversal: {relative}")
        base = root.resolve()
        dest = (base / relative).resolve()
        if not dest.is_relative_to(base):
            raise ValueError(f"Path escapes: {relative}")
    return dest

def transfer(src, dst=None):
    digest = hashlib.sha256()
    size = 0
    while block := src.read(CHUNK):
        digest.update(block)
        size += len(block)
        if dst is not None:
            dst.write(block)
    return size, digest.hexdigest()

def expected(row):
    return int(row["bytes"]), row["sha256"]

def validate_rows(rows):
    if len({r["relative_path"] for r in rows}) != len(rows):
        raise ValueError("Duplicate paths")
    sizes = {}
    for row in rows:
        h = row["sha256"]
        n = int(row["bytes"])
        if not re.fullmatch("[0-9a-f]{64}", h) or n < 0 or row["exact_repo_copy"]:
            raise ValueError("Invalid local-only row")
        if h in sizes and sizes[h] != n:
            raise ValueError("Inconsistent size for same hash")
        sizes[h] = n
    return sizes

def read_rows(root):
    with (root / MANIFEST).open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if not r["exact_repo_copy"]]
    validate_rows(rows)
    return rows

def verify(archive, root=None):
    with zipfile.ZipFile(archive) as z:
        meta = json.loads(z.read("manifest.json"))
        if meta["format"] != "nasdaq-local-assets-v1":
            raise ValueError("Unknown pack format")
        rows = meta["rows"]
        sizes = validate_rows(rows)
        names = z.namelist()
        expected_names = {"manifest.json", *("payload/" + h for h in sizes)}
        if len(names) != len(expected_names) or set(names) != expected_names:
            raise ValueError("Unexpected or duplicate ZIP entries")
        if root is not None:
            manifest_rows = read_rows(root)
            if rows != manifest_rows:
                raise ValueError("Pack does not match repository manifest")
        for h, size in sizes.items():
            with z.open("payload/" + h) as f:
                if transfer(f) != (size, h):
                    raise ValueError(f"Invalid payload: {h}")
    return {"paths":len(rows), "unique_payloads":len(sizes), "payload_bytes":sum(sizes.values())}

def build(root, archive):
    rows = read_rows(root)
    archive = archive.resolve()
    if archive.is_relative_to(root.resolve()):
        raise ValueError("Keep private asset packs outside the repository")
    if archive.exists():
        raise FileExistsError(archive)
    archive.parent.mkdir(parents=True, exist_ok=True)
    temp = archive.with_suffix(archive.suffix + ".partial")
    seen = set()
    with zipfile.ZipFile(temp, "x", compression=zipfile.ZIP_STORED, allowZip64=True) as z:
        z.writestr("manifest.json", json.dumps({"format":"nasdaq-local-assets-v1","rows":rows}, indent=2))
        for i, row in enumerate(rows, 1):
            path = asset_path(root, row["relative_path"])
            h = row["sha256"]
            with path.open("rb") as src:
                if h not in seen:
                    with z.open("payload/" + h, "w", force_zip64=True) as dst:
                        actual = transfer(src, dst)
                    seen.add(h)
                else:
                    actual = transfer(src)
            if actual != expected(row):
                raise ValueError(f"Source changed: {path}")
            if i % 50 == 0:
                print(f"Pack: {i}/{len(rows)} paths checked", flush=True)
    result = verify(temp, root)
    temp.rename(archive)
    return result

def restore(root, archive):
    result = verify(archive, root)
    rows = read_rows(root)
    existing = restored = 0
    with zipfile.ZipFile(archive) as z:
        for row in rows:
            dest = asset_path(root, row["relative_path"])
            if dest.exists():
                with dest.open("rb") as f:
                    if transfer(f) != expected(row):
                        raise ValueError(f"Conflict, not overwritten: {dest}")
                existing += 1
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            temp = dest.with_name(dest.name + ".restore-partial")
            with z.open("payload/" + row["sha256"]) as src, temp.open("xb") as dst:
                if transfer(src, dst) != expected(row):
                    raise ValueError(f"Restore checksum mismatch: {dest}")
            if dest.exists():
                raise FileExistsError(dest)
            temp.rename(dest)
            restored += 1
            if restored % 50 == 0:
                print(f"Restore: {restored} paths", flush=True)
    return {**result, "restored":restored, "already_present":existing}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["build","verify","restore"])
    parser.add_argument("archive", type=Path)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    if args.operation == "build":
        result = build(args.root,args.archive)
    elif args.operation == "verify":
        result = verify(args.archive,args.root)
    else:
        result = restore(args.root,args.archive)
    print(json.dumps(result),flush=True)

if __name__ == "__main__":
    main()
