"""Versioned review-manifest checks: retain history and verify current inputs."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
MANIFEST = "reports/fede_review_manifest_integrity_section537_2026-12-14.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lf(data):
    # Only reviewed UTF-8 text paths are covered. Preserve BOM, spaces, and
    # every other byte; this policy is not used for binary/source media.
    data.decode("utf-8")
    return data.replace(b"\r\n", b"\n")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def historical_bytes(data, mode):
    if mode == "raw":
        return data
    if mode == "CRLF":
        return lf(data).replace(b"\n", b"\r\n")
    raise ValueError("Unknown historical byte mode")


def load_manifest(root):
    return json.loads((root / MANIFEST).read_text(encoding="utf-8"))


def verify_current(build, public, *, root=ROOT):
    """Check historical report identity, builder output, and pinned current inputs.

    The builder still calculates raw file SHA-256; every one is checked.
    Canonical hashes additionally detect content drift across LF/CRLF checkouts.
    No historical report is rewritten and no non-hash result is disregarded.
    """
    root = Path(root).resolve()
    public = Path(public).resolve()
    name = public.relative_to(root).as_posix()
    rec = load_manifest(root)["reports"][name]
    historical = public.read_bytes()
    require(sha(lf(historical)) == rec["historical_lf_sha256"],
            "Historical report content changed: " + name)
    old = json.loads(historical)
    actual = build()
    fields = set(rec["hashes"])
    require(fields == (set(old) & {"input_hashes", "tool_hashes"}),
            "Historical hash-map coverage changed: " + name)
    require({k:v for k,v in actual.items() if k not in fields} ==
            {k:v for k,v in old.items() if k not in fields},
            "Review result changed: " + name)
    for field, entries in rec["hashes"].items():
        require(set(old[field]) == set(actual[field]) == set(entries),
                "Hash-map keys changed: " + name + ":" + field)
        for key, item in entries.items():
            require(old[field][key] == item["historical_sha256"],
                    "Historical hash changed: " + key)
            data = (root / item["path"]).read_bytes()
            require(actual[field][key] == sha(data),
                    "Builder did not hash actual bytes: " + key)
            require(sha(lf(data)) == item["current_lf_sha256"],
                    "Current input content changed: " + key)
    return actual


def git_blob(root, commit, path):
    require(re.fullmatch(r"[0-9a-f]{40}", commit) is not None,
            "Full pinned Git commit required")
    # Verification does not explicitly fetch or modify a checkout. Missing
    # history fails; use a repository with the pinned commits available.
    return subprocess.check_output(["git", "show", commit + ":" + path], cwd=root)


def verify_archive(*, root=ROOT):
    """Reconstruct all historical hashes from pinned commits, without a report rewrite."""
    root = Path(root).resolve()
    manifest = load_manifest(root)
    current_ref = manifest["current_reference_commit"]
    count = 0
    for name, rec in manifest["reports"].items():
        ref = rec["origin_commit"]
        data = git_blob(root, ref, name)
        require(sha(data) == rec["historical_raw_sha256"], "Archive report bytes changed: " + name)
        require(sha(lf(data)) == rec["historical_lf_sha256"], "Archive report digest mismatch: " + name)
        require(git_blob(root, current_ref, name) == data, "Reference report differs from archive: " + name)
        require(sha(lf((root / name).read_bytes())) == rec["historical_lf_sha256"],
                "Working report differs from archive: " + name)
        old = json.loads(data)
        require(set(rec["hashes"]) == (set(old) & {"input_hashes", "tool_hashes"}),
                "Archive hash-map coverage mismatch: " + name)
        for field, entries in rec["hashes"].items():
            require(set(old[field]) == set(entries), "Archive keys mismatch: " + name)
            for key, item in entries.items():
                b = git_blob(root, ref, item["path"])
                require(sha(historical_bytes(b, item["historical_mode"])) ==
                        old[field][key] == item["historical_sha256"],
                        "Archive input hash mismatch: " + key)
                current = git_blob(root, current_ref, item["path"])
                require(sha(lf(current)) == item["current_lf_sha256"],
                        "Reference input mismatch: " + key)
                count += 1
    return {"reports_verified": len(manifest["reports"]), "hashes_verified": count}


if __name__ == "__main__":
    print(json.dumps(verify_archive(), indent=2))
