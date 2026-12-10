"""On-demand cutoff-only observed review packet, not a source decision or holdout."""
from collections import defaultdict
from datetime import datetime,timedelta,date
import json
import argparse
from fede_historical_geometry import ROOT,MANIFEST,TAPES,restore,events
from fede_historical_tapes import KIND,hashfile,prefix
from fede_historical_context import PUBLIC as CONTEXT,PRIVATE as CACHE,liquidity,zones,snapshot
from fede_historical_bound_review import PUBLIC as BOUND,diagnose
from fede_2026_bound_context_review import digest
from fede_2026_opportunity_ledger_review import clock
from fede_b2026_bracket_replay import ticks

PUBLIC=ROOT/"reports/fede_historical_cutoff_review_section238_2026-12-10.json"
LOCAL=ROOT/"local_replay_runs"

def load_windows():
    m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    c=json.loads(CONTEXT.read_text(encoding="utf-8"))
    b=json.loads(BOUND.read_text(encoding="utf-8"))
    tapes=json.loads(TAPES.read_text(encoding="utf-8"))
    cache=json.loads(CACHE.read_text(encoding="utf-8"))
    if m["kind"]!=KIND or digest(m["rows"])!=m["manifest_sha256"] or b["kind"]!=KIND or not b["all_abstain"] or b["parent_context_sha256"]!=hashfile(CONTEXT):
        raise ValueError("Parent identity")
    if any(r["source_assertions_added"] or r["source_selected_opportunities"] or r["execution_authorized"] or r["untouched_holdout"] for r in (b,c)):
        raise ValueError("Parent scope")
    def index(rows,cadence):
        d={(r["day"],r["session"],r["seconds"]) if cadence else (r["day"],r["session"]):r for r in rows}
        if len(d)!=len(rows) or len(d)!=(172 if cadence else 86):raise ValueError("Window identities")
        return d
    mi=index(m["rows"],False); ci=index(c["rows"],True);xi=index(cache,True);bi=index(b["rows"],True)
    ti=index([r["manifest"] for r in tapes],False)
    tr={(r["manifest"]["day"],r["manifest"]["session"]):r for r in tapes}
    if mi!=ti or set(ci)!=set(xi) or set(ci)!=set(bi) or set(ci)!={(*k,s) for k in mi for s in (30,60)}:
        raise ValueError("Cohort mismatch")
    for k,row in sorted(mi.items()):
        t=restore(tr[k],row); packets=[]
        for sec in (30,60):
            key=(*k,sec);w=xi[key];q=w["packets"]; batch=[]
            if digest(q)!=ci[key]["packet_sha256"]:raise ValueError("Packet hash")
            for p in q:
                i=p["identity"]
                if (i["day"],i["session"],i["seconds"])!=key:raise ValueError("Packet window")
                x=w["contexts"][p["context_key"]]
                for r in diagnose(p,x):batch.append([p["record_id"],r])
                packets.append((p,x))
            if digest(batch)!=bi[key]["diagnostic_sha256"]:raise ValueError("Bound diagnostic hash")
        if len({p["record_id"] for p,x in packets})!=len(packets):raise ValueError("Duplicate record")
        yield t,packets

def visible_from_events(t,sec,ev):
    """Reconstruct the complete visible comparator inventory from completed bars."""
    groups=defaultdict(list)
    for e in ev:
        if e["kind"] not in ("ifvg_first_wick","ifvg_first_strict_close"):
            continue
        if not t.start.isoformat()<=e["available_at"]<t.end.isoformat():
            continue
        groups[(e["available_at"],e["reference_index"],e["side"])].append(e["kind"])
    out=[]
    for (at,ref,side),policies in groups.items():
        i=dict(day=t.day.isoformat(),session=t.session,seconds=sec,cut=at,gap_index=ref,side=side)
        out.append(dict(record_id=digest(i),identity=i,comparators=sorted(policies),
            candidate_models=["M1","M2"] if sec==60 else ["M3"]))
    return out


def review_at(t,packets,cut):
    cut=clock(cut)
    if not t.start<=cut<t.end or (cut-t.start)%timedelta(seconds=30):raise ValueError("In-window 30s cutoff required")
    visible=[]; current=[]
    for p,x in packets:
        i=p["identity"]; at=clock(datetime.fromisoformat(i["cut"]))
        if at>cut:continue
        if i["day"]!=t.day.isoformat() or i["session"]!=t.session:raise ValueError("Window mismatch")
        visible.append(dict(record_id=p["record_id"],identity=i,comparators=p["comparators"],candidate_models=p["candidate_models"]))
        if at==cut:current.append((p,x))
    if not current:raise ValueError("No geometry at this cutoff")
    # No future total or full-window hash in reviewer-facing packet.
    visible.sort(key=lambda r:(r["identity"]["cut"],r["identity"]["seconds"],r["record_id"]))
    cadences={}; verified=[]; reconstructed=[]
    for sec in (30,60):
        step=timedelta(seconds=sec)
        last=t.start+((cut-t.start)//step)*step
        v=prefix(t,last,sec);bars=v["bars"]
        cadences[str(sec)]=dict(completed_through=last.isoformat(),prefix_sha256=v["prefix_sha256"],
            bars=[[b.start.isoformat(),*[ticks(getattr(b,k)) for k in ("open","high","low","close")],vol] for b,vol in zip(bars,v["volume"])])
        relevant=[(p,x) for p,x in current if p["identity"]["seconds"]==sec]
        ev=events(bars,sec)
        reconstructed.extend(visible_from_events(t,sec,ev))
        if not relevant:continue
        liq=liquidity(bars,ev);poi=zones(bars,sec);n=len(bars)-1
        for p,x in relevant:
            i=p["identity"]
            if last!=cut or digest(snapshot(bars,n,i["side"],liq,poi))!=digest(x):raise ValueError("Independent cutoff context mismatch")
            policies=sorted(e["kind"] for e in ev if e["index"]==n and e["reference_index"]==i["gap_index"] and e["side"]==i["side"] and e["kind"] in ("ifvg_first_wick","ifvg_first_strict_close"))
            gaps=[e for e in ev if e["kind"]=="fvg_formed" and e["reference_index"]==i["gap_index"]]
            if policies!=p["comparators"] or gaps!=[p["gap"]]:raise ValueError("Independent cutoff geometry mismatch")
            diagnostics=diagnose(p,x)
            verified.append(dict(record=p,context=x,diagnostics=diagnostics,
                reviewer_conditions={m:{f:None for f in fields} for m,fields in p["unresolved_conditions"].items()},
                reviewer_source_evidence=None,reviewer_opportunity_decision=None))
    reconstructed.sort(key=lambda r:(r["identity"]["cut"],r["identity"]["seconds"],r["record_id"]))
    if reconstructed!=visible:raise ValueError("Incomplete or altered visible geometry inventory")
    if len(verified)!=len(current):raise ValueError("Current record loss")
    payload=dict(kind=KIND,day=t.day.isoformat(),session=t.session,cut=cut.isoformat(),
        price_unit="quarter_point_ticks",bar_columns=["start_utc","open","high","low","close","volume"],
        cadences=cadences,visible_geometry=visible,current_records=sorted(verified,key=lambda r:r["record"]["record_id"]),
        source_assertions_added=0,source_fidelity_certified=False,execution_authorized=False,untouched_holdout=False,
        session_coverage_assertion=None,account_budget_assertion=None,day_suitability_assertion=None,
        prior_execution_assertion=None,scope="Observed geometry only; absence of a record is not absence of a source opportunity.")
    return dict(payload=payload,payload_sha256=digest(payload))

def build():
    rows=[];seen=set();total=0;checks=0;odd=0
    for t,packets in load_windows():
        groups=defaultdict(list)
        for p,x in packets:
            if p["record_id"] in seen:raise ValueError("Duplicate global record")
            seen.add(p["record_id"]);groups[p["identity"]["cut"]].append(p["record_id"])
        cuts=sorted(groups);samples={}
        for k in sorted(set(cuts[:1]+cuts[-1:])):
            out=review_at(t,packets,datetime.fromisoformat(k));p=out["payload"]
            if sorted(r["record"]["record_id"] for r in p["current_records"])!=sorted(groups[k]):raise ValueError("Cutoff group mismatch")
            samples[k]=out["payload_sha256"];checks+=1
        odd+=sum(datetime.fromisoformat(k).second==30 for k in cuts)
        total+=len(cuts)
        rows.append(dict(day=t.day.isoformat(),session=t.session,geometry_records=len(packets),distinct_cuts=len(cuts),sample_hashes=samples))
    if len(rows)!=86 or len(seen)!=6351:raise ValueError("Cohort count")
    return dict(kind=KIND,parent_bound_sha256=hashfile(BOUND),parent_context_sha256=hashfile(CONTEXT),
        windows=len(rows),geometry_records=len(seen),distinct_review_cuts=total,half_minute_only_clock_cuts=odd,
        independently_reconstructed_cut_samples=checks,rows=rows,source_assertions_added=0,
        source_selected_opportunities=0,execution_authorized=False,untouched_holdout=False,backtest_trades=0)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--day");p.add_argument("--session",choices=["NY_AM","ASIA_PM"]);p.add_argument("--cut")
    a=p.parse_args()
    if not any((a.day,a.session,a.cut)):
        PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8");return
    if not all((a.day,a.session,a.cut)):p.error("All three cutoff arguments required")
    day=date.fromisoformat(a.day);cut=clock(datetime.fromisoformat(a.cut))
    for t,packets in load_windows():
        if (t.day,t.session)==(day,a.session):
            r=review_at(t,packets,cut)
            LOCAL.mkdir(exist_ok=True)
            path=LOCAL/("fede_review_"+r["payload_sha256"]+".json")
            path.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
            print(path.name);return
    raise ValueError("Unknown observed window")

if __name__=="__main__":main()
