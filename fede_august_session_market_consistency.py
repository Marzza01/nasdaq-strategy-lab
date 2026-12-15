"""Exact shared OHLC comparison of replay-verified session dossiers.

No raw prices or volumes are exported. Coverage outside the overlap, actual provider,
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
            from fede_dossier_volume_evidence import volume,minute_volume
            volumes={stamp(r["start"]).isoformat():volume(r["volume"]) for r in rows}
            from fede_dossier_contract_evidence import contract_id
            contract=contract_id(store.observer.observer.config["contract"],"MNQ")
            if any(r["contract"]!=contract for r in rows):raise ValueError("Observer contract mismatch")
            return {"60":minute_projection(half),"30":half,
                "volume":{"60":minute_volume(volumes),"30":volumes},
                "contract":contract,"contract_origin":"observer_prefix",
                "contract_evidence_sha256":p["prefix_sha256"]}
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
    if "volume_evidence" in row["request"]:
        from fede_dossier_volume_evidence import validate
        values,summary=validate(row["request"],row["request"]["volume_evidence"])
        if summary!=row["result"].get("volume_review"):
            raise ValueError("Volume review replay mismatch")
        result["volume"]=values
    if "contract_evidence" in row["request"]:
        from fede_dossier_contract_evidence import validate
        review=validate(row["request"],row["request"]["contract_evidence"])
        if review!=row["result"].get("contract_review"):raise ValueError("Contract review replay mismatch")
        result.update(contract=review["contract"],contract_origin="declared_dossier",
            contract_evidence_sha256=review["evidence_sha256"])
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


def compare_volume(left,right):
    from fede_dossier_volume_evidence import hash_volume
    if left is None or right is None:
        return dict(status="not_shared",left_available=left is not None,right_available=right is not None,
            compared_bars=0)
    common=sorted(set(left)&set(right))
    differences=[t for t in common if left[t]!=right[t]]
    return dict(status="no_overlap" if not common else "conflict" if differences else "match",
        compared_bars=len(common),matched_bars=len(common)-len(differences),mismatch_bars=len(differences),
        mismatch_bar_starts=differences,left_volume_sha256=hash_volume(left),right_volume_sha256=hash_volume(right))


def reconcile(cases,prefixes):
    pairs=[];blockers=[];volume_compared=False
    if set(prefixes)!={m for m,c in cases.items() if c is not None}:
        raise ValueError("Market prefixes must match selected cases")
    from fede_dossier_contract_evidence import contract_id
    contracts={}
    for m,prefix in sorted(prefixes.items()):
        value=prefix.get("contract")
        if value is None or cases[m]["instrument"] is None:
            contracts[m]=dict(contract=None,status="unresolved",origin=None,evidence_sha256=None)
        else:
            contract_id(value,cases[m]["instrument"])
            contracts[m]=dict(contract=value,status="declared",origin=prefix.get("contract_origin"),
                evidence_sha256=prefix.get("contract_evidence_sha256"))
    for a,b in combinations(sorted(prefixes),2):
        x,y=cases[a],cases[b]
        identity=(x["instrument"],x["feed_id"])
        same=all(identity) and identity==(y["instrument"],y["feed_id"])
        left_contract,right_contract=(contracts[m]["contract"] for m in (a,b))
        contract_status=("not_comparable" if not same else "unresolved" if None in (left_contract,right_contract)
            else "match" if left_contract==right_contract else "conflict")
        if same and contract_status!="match":
            blockers.append("market_contract_"+contract_status+":"+a+":"+b)
        comparisons={};volumes={}
        # Missing identity permits diagnostics, not readiness. Different known
        # contracts cannot be treated as comparable market data.
        if same and contract_status!="conflict":
            for cadence in ("60","30"):
                left=prefixes[a].get(cadence);right=prefixes[b].get(cadence)
                if left is None or right is None:
                    comparisons[cadence]={"status":"not_shared"}
                    continue
                r=compare_overlap(left,right);comparisons[cadence]=r
                if r["status"]!="match":
                    blockers.append("market_ohlc_"+r["status"]+":"+a+":"+b+":"+cadence)
            for cadence in ("60","30"):
                left=prefixes[a].get("volume",{}).get(cadence)
                right=prefixes[b].get("volume",{}).get(cadence)
                vr=compare_volume(left,right);volumes[cadence]=vr
                volume_compared|=vr["compared_bars"]>0
                if vr["status"] in ("conflict","no_overlap"):
                    blockers.append("market_volume_"+vr["status"]+":"+a+":"+b+":"+cadence)
            if comparisons["60"]["status"]=="not_shared":
                blockers.append("market_minute_prefix_unavailable:"+a+":"+b)
        pairs.append(dict(models=[a,b],row_hashes=[x["row_hash"],y["row_hash"]],
            declared_market_identity_matches=bool(same),contract_status=contract_status,
            cadences=comparisons,volume=volumes))
    body=dict(format="fede_session_market_consistency/v3",pairs=pairs,blockers=blockers,contracts=contracts,
        status="conflict_or_unresolved" if blockers else "overlap_matches" if pairs and all(p["declared_market_identity_matches"] for p in pairs) else "not_comparable",
        comparison_scope="shared_completed_ohlc_and_declared_volume_where_available",volume_compared=volume_compared,
        provider_authenticated=False,contract_identity_authenticated=False,atomic_cross_store_snapshot=False,
        execution_authorized=False)
    return dict(body,review_sha256=digest(body))
