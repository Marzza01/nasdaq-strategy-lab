"""Read-only M3 path attachment; completed-minute formation and native 30s observation.
Engineering geometry only. No selected source rule or execution.
"""
from datetime import datetime,timedelta
from fede_m3_dossier420 import M3Store,replay
from fede_m3_sequence419 import decode_request,half_clock,STEP
from fede_2026_m3_destination_poi_review import inventory,TFS
from fede_2026_ifvg import detect_fvgs
from fede_reference_geometry import scan_reference
from fede_day17_19_execution_review import ticks
from fede_local_journal_store import digest,canonical
from fede_2026_bound_context_review import digest as source_digest
from fede_2026_opportunity_ledger_review import ident

def review(*,request,economic_binding_sha256,request_sha256):
    if digest(request)!=request_sha256:raise ValueError("M3 request binding mismatch")
    base=replay(request)
    e=base.get("economic")
    if e is None:raise ValueError("Declared M3 economics required")
    if economic_binding_sha256!=e["economic_sha256"] or digest({k:v for k,v in e.items() if k!="economic_sha256"})!=economic_binding_sha256:
        raise ValueError("M3 economic binding mismatch")
    s=base["sequence"];q=decode_request(request["review"]);side=q["side"]
    cut=half_clock(q["cut"]);v2=request.get("review_version")==2
    basecut=cut-STEP if v2 else cut
    origin=half_clock(q["bars"][0]["timestamp"])
    if e["sequence_sha256"]!=s["review_sha256"] or cut.isoformat()!=s["cut"]:
        raise ValueError("M3 sequence or cutoff mismatch")
    if v2 and s["completed_minute_cut"]!=basecut.isoformat():raise ValueError("Completed minute cutoff mismatch")
    _,zones=inventory(bars=q["bars"],decision=basecut,direction=side)
    tape=q["tape"];seconds=30 if tape is not None else 60
    step=timedelta(seconds=seconds);rows=tape["bars"] if tape is not None else q["bars"]
    raw=[{k:ticks(b[k]) for k in ("open","high","low","close")} for b in rows]
    if origin+len(rows)*step!=cut or any(half_clock(b["timestamp"])!=origin+i*step for i,b in enumerate(rows)):
        raise ValueError("M3 observation prefix mismatch")
    if tape is not None:
        h=source_digest(dict(origin=origin.isoformat(),cut=cut.isoformat(),bars=raw))
        if h!=s["trigger"]["prefix_sha256"]:raise ValueError("M3 native prefix hash mismatch")
    else:h=None
    d=e["destination"];byid={z["id"]:z for z in zones}
    z=byid[d["id"]]
    if (ticks(z["lower"]),ticks(z["upper"]),z["formed_at"])!=(d["lower_ticks"],d["upper_ticks"],d["formed_at"]):
        raise ValueError("M3 destination identity mismatch")
    if s["reaction"]["id"]==d["id"]:raise ValueError("M3 roles must differ")
    def observe(lo,hi,direction,formed):
        start=(half_clock(formed)-origin)//step
        scan=scan_reference(raw,start=start,lower=lo,upper=hi,direction=direction)
        def at(k):
            return None if scan[k] is None else (origin+scan[k]*step).isoformat()
        return dict(first_range_contact_at=at("overlap"),first_near_threshold_at=at("near"),
                    first_far_threshold_at=at("far"),first_strict_close_beyond_at=at("close"))
    pools={str(tf*60):[] for tf in TFS}
    def add(key,zone_id,direction,lo,hi,formed):
        role="destination" if zone_id==d["id"] else "reaction" if zone_id==s["reaction"]["id"] else None
        pools[key].append(dict(zone_id=zone_id,side=direction,lower_ticks=lo,upper_ticks=hi,
            formed_at=formed,declared_role=role,**observe(lo,hi,-direction,formed)))
    for z in zones:
        add(str(z["tf"]*60),z["id"],z["direction"],ticks(z["lower"]),ticks(z["upper"]),z["formed_at"])
    if tape is not None:
        pools["30"]=[]
        for g in detect_fvgs(raw):
            formed=(origin+(g.created_index+1)*step).isoformat()
            add("30",f"30s:{formed}:{g.direction}",g.direction,int(g.lower),int(g.upper),formed)
    complete={str(tf*60):len(q["bars"])//tf for tf in TFS}
    if tape is not None:complete["30"]=len(raw)
    def describe(anchor,target):
        distance=side*(target-anchor)
        if distance<=0:return dict(anchor_ticks=anchor,target_ticks=target,distance_ticks=distance,status="not_forward_from_anchor",timeframes=None)
        lo,hi=sorted((anchor,target));views={}
        for key in sorted(pools,key=int):
            n=complete[key]
            if n<3:
                views[key]=dict(complete_bars=n,inventory_available=False,zones=None,counts=None,non_destination_counts=None)
                continue
            hits=[dict(z,path_overlap_ticks=min(hi,z["upper_ticks"])-max(lo,z["lower_ticks"]))
                  for z in pools[key] if min(hi,z["upper_ticks"])>max(lo,z["lower_ticks"])]
            hits.sort(key=lambda x:(side*(x["lower_ticks"] if side==1 else x["upper_ticks"]),x["zone_id"]))
            def counts(xs):
                return dict(intersecting=len(xs),untouched=sum(x["first_range_contact_at"] is None for x in xs),
                    far_threshold_not_reached=sum(x["first_far_threshold_at"] is None for x in xs))
            views[key]=dict(complete_bars=n,inventory_available=True,zones=hits,counts=counts(hits),
                            non_destination_counts=counts([x for x in hits if x["declared_role"]!="destination"]))
        return dict(anchor_ticks=anchor,target_ticks=target,distance_ticks=distance,status="geometry_only",timeframes=views)
    close=raw[-1]["close"];entry=e["entry_ticks"];near=d["near_ticks"];far=d["far_ticks"];tp=d["take_profit_ticks"]
    body=dict(format="fede_m3_objective_path_attachment/v1",request_sha256=request_sha256,
        economic_sha256=economic_binding_sha256,sequence_sha256=s["review_sha256"],plan_sha256=e["plan_sha256"],
        instrument=base["instrument"],feed_id=base["feed_id"],minute_prefix_sha256=s["prefix_sha256"],native_prefix_sha256=h,
        origin=origin.isoformat(),cut=cut.isoformat(),completed_minute_cut=basecut.isoformat(),
        observation_cadence_seconds=seconds,native_30s_available=tape is not None,
        native_provenance=None if tape is None else tape["provenance"],trailing_half_used=v2,
        trailing_half_independently_reconciled=False if v2 else None,partial_minute_used_for_formation=False,
        direction=side,reaction_id=s["reaction"]["id"],destination_id=d["id"],
        destination_approach=observe(d["lower_ticks"],d["upper_ticks"],side,d["formed_at"]),
        paths=dict(close_to_destination_near=describe(close,near),entry_to_destination_near=describe(entry,near),
                   entry_to_destination_far=describe(entry,far),entry_to_declared_tp=describe(entry,tp)),
        contract_review_sha256=base.get("contract_review",{}).get("review_sha256"),
        volume_review_sha256=base.get("volume_review",{}).get("review_sha256"),
        existing_manual_blockers=s["manual_review"]["blockers"],existing_geometry_blockers=s["geometry_review"]["blockers"],
        existing_economic_blockers=e["blockers"],planned_entry_is_fill=False,
        prior_external_fvg_inventory_included=False,source_path_selector=None,source_target_rule_confirmed=False,
        source_single_gap_rule_confirmed=False,source_obstacle_rule_confirmed=False,source_eligibility=None,
        provider_authenticated=False,intrabar_order_resolved=False,execution_authorized=False,
        trade_signal=False,backtest_trade=False,live_order=False)
    return dict(body,attachment_sha256=digest(body))

def from_store(*,store,row_hash):
    ident(row_hash)
    if not isinstance(store,M3Store):raise ValueError("Verified M3 store required")
    with store.transaction():
        found=[r for r in store._rows() if r["row_hash"]==row_hash]
        if len(found)!=1:raise ValueError("M3 dossier revision absent")
        row=found[0];e=row["result"].get("economic")
        if e is None:raise ValueError("Persisted M3 economics required")
        out=review(request=row["request"],economic_binding_sha256=e["economic_sha256"],request_sha256=digest(row["request"]))
        body={k:v for k,v in out.items() if k!="attachment_sha256"}
        body.update(dossier_id=row["dossier_id"],dossier_revision=row["revision"],evidence_row_hash=row_hash,persisted_record_verified=True)
        return dict(body,attachment_sha256=digest(body))

def export(*,store,row_hash,destination):
    from pathlib import Path
    from fede_local_journal_backup import write_new
    out=from_store(store=store,row_hash=row_hash)
    write_new(Path(destination),canonical(out).encode("utf-8"))
    return out
