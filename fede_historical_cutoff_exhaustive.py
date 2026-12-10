"""Resumable exhaustive observed-cutoff audit; geometry, not source or performance validation."""
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import argparse
import json
import subprocess
import sys
import os
from fede_historical_cutoff_review import (
    ROOT, LOCAL, MANIFEST, TAPES, CONTEXT, CACHE, BOUND, PUBLIC as SAMPLE,
    load_windows, review_at,
)
from fede_historical_tapes import KIND, hashfile
from fede_2026_bound_context_review import digest

def audit_window(t, packets):
    groups = defaultdict(list)
    ids = set()
    for p,x in packets:
        rid = p["record_id"]
        if rid in ids:
            raise ValueError("Duplicate geometry record")
        ids.add(rid)
        groups[p["identity"]["cut"]].append(rid)
    if not groups:
        raise ValueError("Empty review window")
    visited = set()
    witnesses = []
    for cut, expected in sorted(groups.items()):
        out = review_at(t, packets, datetime.fromisoformat(cut))
        p = out["payload"]
        actual = sorted(r["record"]["record_id"] for r in p["current_records"])
        visible = [r["record_id"] for r in p["visible_geometry"]]
        if (p["cut"] != cut or p["day"] != t.day.isoformat() or p["session"] != t.session
            or p["kind"] != KIND or out["payload_sha256"] != digest(p)
            or actual != sorted(expected) or visited.intersection(actual)):
            raise ValueError("Cutoff identity or record reconciliation")
        visited.update(actual)
        if len(visible) != len(visited) or set(visible) != visited:
            raise ValueError("Visible history reconciliation")
        if (p["source_assertions_added"] != 0 or p["source_fidelity_certified"] is not False
            or p["execution_authorized"] is not False or p["untouched_holdout"] is not False):
            raise ValueError("Unexpected promotion")
        witnesses.append([cut,out["payload_sha256"]])
    if visited != ids:
        raise ValueError("Incomplete window audit")
    return dict(day=t.day.isoformat(),session=t.session,records=len(ids),
        cuts=len(groups),cut_witness_sha256=digest(witnesses))

def identity():
    # Include all tracked Python sources plus this module and its tests before
    # they are first committed. Documentation-only commits do not invalidate.
    files=subprocess.check_output(["git","ls-files","-z","--","*.py"],cwd=ROOT).decode("utf-8").split(chr(0))
    files=sorted(set(filter(None,files)) | {"fede_historical_cutoff_exhaustive.py","test_fede_historical_cutoff_exhaustive.py"})
    import pandas
    return dict(python=sys.version,pandas=pandas.__version__,
        python_sources_sha256=digest([[f,hashfile(ROOT/f)] for f in files]),
        inputs={str(p.relative_to(ROOT)).replace(chr(92),"/"):hashfile(p)
            for p in (MANIFEST,TAPES,CONTEXT,CACHE,BOUND,SAMPLE)})

def totals(rows):
    return dict(windows=len(rows),records=sum(r["records"] for r in rows),
        cuts=sum(r["cuts"] for r in rows))

def validate_checkpoint(state, fingerprint, expected):
    if (state.get("identity") != fingerprint or state.get("rows_sha256") != digest(state.get("rows"))
        or state.get("kind") != KIND):
        raise ValueError("Checkpoint identity or digest mismatch")
    rows=state["rows"]
    if len(rows)>len(expected):
        raise ValueError("Checkpoint exceeds cohort")
    for row, ref in zip(rows,expected):
        if ((row["day"],row["session"],row["records"],row["cuts"]) !=
            (ref["day"],ref["session"],ref["geometry_records"],ref["distinct_cuts"])):
            raise ValueError("Checkpoint window order or count")
    return rows

def run(limit):
    if type(limit) is not int or limit<=0:
        raise ValueError("Positive window limit required")
    fp=identity()
    ref=json.loads(SAMPLE.read_text(encoding="utf-8"))
    expected=sorted(ref["rows"],key=lambda r:(r["day"],r["session"]))
    if len(expected)!=86 or sum(r["distinct_cuts"] for r in expected)!=4661:
        raise ValueError("Unexpected expected cohort")
    LOCAL.mkdir(exist_ok=True)
    path=LOCAL/("fede_exhaustive_cutoff_240_"+digest(fp)[:16]+".json")
    lock=path.with_suffix(".lock")
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    try:
        os.write(fd,str(os.getpid()).encode())
        os.close(fd)
        state=json.loads(path.read_text(encoding="utf-8")) if path.exists() else dict(
            kind=KIND,identity=fp,rows=[],rows_sha256=digest([]))
        rows=validate_checkpoint(state,fp,expected)
        done=len(rows)
        for i,(t,packets) in enumerate(load_windows()):
            if i<done:
                continue
            if len(rows)-done>=limit:
                break
            print("START",i,t.day,t.session,flush=True)
            row=audit_window(t,packets)
            refrow=expected[i]
            if (row["day"],row["session"],row["records"],row["cuts"])!=(refrow["day"],refrow["session"],refrow["geometry_records"],refrow["distinct_cuts"]):
                raise ValueError("Window differs from section 238 inventory")
            if identity()!=fp:
                raise ValueError("Inputs changed during window")
            rows.append(row)
            state["rows_sha256"]=digest(rows)
            tmp=path.with_suffix(".tmp")
            tmp.write_text(json.dumps(state,indent=2)+chr(10),encoding="utf-8")
            tmp.replace(path)
            print("SAVED",json.dumps(totals(rows)),flush=True)
        validate_checkpoint(state,fp,expected)
        result=dict(**totals(rows),total_windows=86,total_records=6351,total_cuts=4661,
            complete=len(rows)==86,identity_sha256=digest(fp),rows_sha256=digest(rows),
            source_assertions_added=0,execution_authorized=False,untouched_holdout=False,backtest_trades=0,
            checkpoint=path.name)
        print(json.dumps(result),flush=True)
        return result
    finally:
        lock.unlink()

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--windows",type=int,required=True)
    run(parser.parse_args().windows)
