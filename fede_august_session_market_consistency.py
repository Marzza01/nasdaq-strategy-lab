"""Exact shared OHLC comparison of replay-verified session dossiers.

No raw prices are exported. Coverage outside the overlap, volume, actual provider,
contract identity and intrabar trade order are not certified.
"""
from datetime import datetime,timedelta
from itertools import combinations
from fede_2026_opportunity_ledger_review import clock
from fede_day17_19_execution_review import ticks
from fede_local_journal_store import digest

FIELDS=("open","high","low","close")
MIN=timedelta(minutes=1)
HALF=timedelta(seconds=30)


def stamp(t):
    return clock(datetime.fromisoformat(t) if isinstance(t,str) else t)


def normalize(rows,cut,step,*,observer=False):
    cut=stamp(cut)
    if not rows:raise ValueError("Nonempty market prefix required")
    start=stamp(rows[0]["start" if observer else "timestamp"])
    if (start-datetime(1970,1,1,tzinfo=start.tzinfo))%step or start+len(rows)*step!=cut:
        raise ValueError("Market prefix alignment or cutoff mismatch")
    out={}
    for i,b in enumerate(rows):
        t=stamp(b["start" if observer else "timestamp"])
        if t!=start+i*step:raise ValueError("Noncontiguous market prefix")
        v=tuple(b[k+"_ticks"] if observer else ticks(b[k]) for k in FIELDS)
        o,h,l,c=v
        if any(type(x) is not int or x<=0 for x in v) or not l<=min(o,c)<=max(o,c)<=h:
            raise ValueError("Invalid market OHLC ticks")
        out[t.isoformat()]=v
    return out


def minute_projection(half):
    items=list(half.items())
    out={}
    for i in range(0,len(items)-1,2):
        t,a=items[i];_,b=items[i+1]
        if stamp(t).second!=0:raise ValueError("Half-minute origin not minute aligned")
        out[t]=(a[0],max(a[1],b[1]),min(a[2],b[2]),b[3])
    return out


def extract(model,store,row):
    if model=="M1":
        from fede_live_observer_store import strict_json
        from fede_2026_model_review_contract import bound_minute_prefix
        raw=row["input"];seq=raw["observer_seq"];ident=row["result"]["identity"]
        with store.transaction():
            anchor=store.observer.db.execute("SELECT output,row_hash FROM observer_events WHERE seq=?",(seq,)).fetchone()
            if anchor is None or anchor[1]!=raw["observer_row_hash"]:raise ValueError("Observer anchor mismatch")
            output=strict_json(anchor[0]);p=output["payload"]
            if output["payload_sha256"]!=ident["observer_payload_sha256"] or p["cut"]!=ident["cut"]:
                raise ValueError("Observer market identity mismatch")
            matches=[o for o in p["observations"] if o["cadence"]==60 and
                any(c["record_id"]==ident["record_id"] for c in o["candidate_geometry"])]
            if len(matches)!=1:raise ValueError("Observer candidate mismatch")
            rows=store.observer.observer.rows[:seq]
            # Validate normalized observer prefix and receipt chronology through original contract.
            bound_minute_prefix(p,rows,matches[0]["completed_bars"])
            half=normalize(rows,p["cut"],HALF,observer=True)
            return {"60":minute_projection(half),"30":half}
    if model not in ("M2","M3"):raise ValueError("Unsupported market model")
    raw=row["request"]["review"];seq=row["result"]["sequence"]
    cut=seq["cut"];basecut=seq.get("completed_minute_cut",cut)
    minute=normalize(raw["bars"],basecut,MIN)
    result={"60":minute}
    tape=raw.get("tape")
    if model=="M3" and tape is not None:
        half=normalize(tape["bars"],cut,HALF)
        if minute_projection(half)!=minute:raise ValueError("Native half-minute reconciliation mismatch")
        result["30"]=half
    return result


def compare_overlap(a,b):
    common=sorted(set(a)&set(b))
    differences=[dict(bar_start=t,fields=[k for k,x,y in zip(FIELDS,a[t],b[t]) if x!=y])
        for t in common if a[t]!=b[t]]
    def hash_rows(rows):return digest([[t,list(rows[t])] for t in sorted(rows)])
    return dict(status="no_overlap" if not common else "conflict" if differences else "match",
        compared_bars=len(common),matched_bars=len(common)-len(differences),
        mismatch_bars=len(differences),first_overlap_bar=common[0] if common else None,
        last_overlap_bar=common[-1] if common else None,
        left_only_bars=len(a)-len(common),right_only_bars=len(b)-len(common),
        left_prefix_sha256=hash_rows(a),right_prefix_sha256=hash_rows(b),
        differences=differences)


def reconcile(cases,prefixes):
    pairs=[];blockers=[]
    if set(prefixes)!={m for m,c in cases.items() if c is not None}:
        raise ValueError("Market prefixes must match selected cases")
    for a,b in combinations(sorted(prefixes),2):
        x,y=cases[a],cases[b]
        identity=(x["instrument"],x["feed_id"])
        same=all(identity) and identity==(y["instrument"],y["feed_id"])
        comparisons={}
        if same:
            for cadence in ("60","30"):
                left=prefixes[a].get(cadence);right=prefixes[b].get(cadence)
                if left is None or right is None:
                    comparisons[cadence]={"status":"not_shared"}
                    continue
                r=compare_overlap(left,right);comparisons[cadence]=r
                if r["status"]!="match":
                    blockers.append("market_ohlc_"+r["status"]+":"+a+":"+b+":"+cadence)
            if comparisons["60"]["status"]=="not_shared":
                blockers.append("market_minute_prefix_unavailable:"+a+":"+b)
        pairs.append(dict(models=[a,b],row_hashes=[x["row_hash"],y["row_hash"]],
            declared_market_identity_matches=bool(same),cadences=comparisons))
    body=dict(format="fede_session_market_consistency/v1",pairs=pairs,blockers=blockers,
        status="conflict_or_unresolved" if blockers else "overlap_matches" if pairs and all(p["declared_market_identity_matches"] for p in pairs) else "not_comparable",
        comparison_scope="shared_completed_ohlc_only",volume_compared=False,
        provider_authenticated=False,contract_identity_authenticated=False,atomic_cross_store_snapshot=False,
        execution_authorized=False)
    return dict(body,review_sha256=digest(body))
