"""One actual tick sample, all three August model geometry reviews, no source trade selection."""
from datetime import date,datetime,timedelta
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from fede_october_native_data414 import TICKS,SAMPLE_SHA,TICK_COLUMNS,buckets,coverage,file_hash,compare
from fede_live_observer import Observer
from fede_live_observer_store import ObserverStore,canonical
from fede_m1_evidence_store import M1EvidenceStore
from fede_m1_review_workflow import save_review
from fede_m2_sequence416 import review as m2_review
from fede_m2_dossier417 import M2Store
from fede_m3_dossier420 import M3Store
from fede_2026_m3_destination_poi_review import inventory as dest_inventory
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_2026_ifvg import detect_fvgs
from fede_local_journal_store import encode,digest
from fede_local_journal_backup import write_new
from fede_day17_19_execution_review import ticks

DAY=date(2026,11,9);FEED="HFD_MNQZ6_Nov9"
STEP=timedelta(seconds=30);MIN=2*STEP
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def unknown():
    return dict(opportunities=dict(M1=None,M2=None,M3=None),trade_taken=None,day_suitable=None,conditions={},coverage=None,same_clock_selection=None)
def market():
    import pandas as pd
    if file_hash(TICKS)!=SAMPLE_SHA:raise ValueError("Sample identity mismatch")
    a=pd.Timestamp("2026-11-09T12:00:00Z");b=pd.Timestamp("2026-11-09T16:00:00Z")
    x=pd.read_parquet(TICKS,columns=list(TICK_COLUMNS),filters=[("ts",">=",a),("ts","<",b)])
    f=buckets(x,30,a,b);m=buckets(x,60,a,b)
    if not coverage(f,a,b,30)["complete"] or not coverage(m,a,b,60)["complete"]:raise ValueError("Incomplete shared market prefix")
    def rows(f):
        return [dict(timestamp=t.to_pydatetime(),**{k:float(v[k]) for k in ("open","high","low","close")}) for t,v in f.iterrows()]
    half,minute=rows(f),rows(m)
    for i,v in enumerate(minute):
        u,w=half[2*i:2*i+2]
        if (u["open"],max(u["high"],w["high"]),min(u["low"],w["low"]),w["close"])!=tuple(v[k] for k in ("open","high","low","close")):raise ValueError("OHLC reconciliation failed")
        if int(f.iloc[2*i:2*i+2].volume.sum())!=int(m.iloc[i].volume):raise ValueError("Volume reconciliation failed")
    return half,minute,[int(v) for v in f.volume]
def ts(v):return clock(datetime.fromisoformat(v)) if isinstance(v,str) else clock(v)
def m2_candidate(minute,cut):
    p=inventory(bars=minute,cut=cut,timeframes=(1,5),widths=(1,))["payload"]
    origin=minute[0]["timestamp"];opening=origin+150*MIN
    by=lambda t:(ts(t)-origin)//MIN
    # Earliest qualifying strict close; all role choices are engineering hypotheses.
    for g in p["poi"]:
        if g["timeframe"]!=1 or g["first_minute_close_beyond_at"]!=cut.isoformat():continue
        side=-g["side"];gi=by(g["bar_start"])
        for z in p["poi"]:
            if z["timeframe"]!=5 or z["side"]!=side or z["first_overlap_at"] is None:continue
            contact=ts(z["first_overlap_at"]);zi=by(z["bar_start"])
            if not opening<contact<cut or z["first_wick_beyond_at"] is not None:continue
            a=150;b=by(contact)-2
            if b<=a or b>=gi:continue
            field="high" if side==1 else "low"
            b=max(range(a+1,b+1),key=lambda j:side*minute[j][field])
            if side*(minute[b][field]-minute[a]["open"])<=0:continue
            last=minute[-1]["close"]
            fs=[v for v in p["liquidity"] if v["timeframe"]==5 and v["side"]==side and side*(v["price"]-last)>0]
            ms=[v for v in p["liquidity"] if v["timeframe"]==1 and v["side"]==side and by(v["bar_start"])<=b and side*(v["price"]-last)>0]
            pair=next(((f,m) for f in fs for m in ms if side*(f["price"]-m["price"])>0),None)
            if pair is None:continue
            f,m=pair
            sel=dict(expansion_start=origin+a*MIN,expansion_end=origin+b*MIN,poi_bar=origin+zi*MIN,trigger_bar=origin+gi*MIN,
                final_bar=ts(f["bar_start"]),intermediate_bar=ts(m["bar_start"]),pivot_width=1)
            return dict(bars=minute,cut=cut,side=side,selection=sel,context=unknown())
    return None
def m3_candidate(half,minute,cut,*,feed_id=FEED):
    if cut.second!=30:return None
    origin=minute[0]["timestamp"];base=cut-STEP
    for g in detect_fvgs(half):
        side=-g.direction;edge=g.upper if side==1 else g.lower
        if g.created_index>=len(half)-1 or side*(half[-1]["close"]-edge)<=0 or any(side*(r["close"]-edge)>0 for r in half[g.created_index+1:-1]):continue
        _,zs=dest_inventory(bars=minute,decision=base,direction=side)
        inv=inventory(bars=minute,cut=base,timeframes=(1,5),widths=(1,))["payload"]
        react=next((z for z in zs if z["direction"]==side and z["native_return_geometry"]["first_overlap"]),None)
        dest=next((z for z in zs if z["direction"]==-side and z["unreached_ahead"]),None)
        liq=next((p for p in inv["liquidity"] if p["timeframe"]==1 and p["side"]==-side and p["reclaim_at"]),None)
        if not all((react,dest,liq)):continue
        return dict(bars=minute,cut=cut,side=side,selection=dict(liquidity_bar=ts(liq["bar_start"]),width=1,
            reaction_id=react["id"],destination_id=dest["id"],trigger_formation=half[g.created_index]["timestamp"]),context=unknown(),
            tape=dict(feed_id=feed_id,provenance="declared_observed_30s",bars=half))
    return None
def workflow(root):
    root=Path(root);root.mkdir(exist_ok=False)
    half,minute,vol=market();cfg=dict(day=DAY,session="NY_AM",feed_id=FEED,contract="MNQZ2026",input_kind="offline_replay")
    # Observer requires 07:30 NY; M2/M3 use hour-aligned 07:00 NY.
    start=30*2;chosen={};counts=Counter()
    with ObserverStore(root/"observer.db",**cfg) as o,M1EvidenceStore(root/"m1.db",o) as e,M2Store(root/"m2.db",create=True) as m2,M3Store(root/"m3.db",create=True) as m3:
        write_new(root/"config.json",canonical(o.observer.config).encode("utf-8"))
        for i,b in enumerate(half[start:],start):
            cut=b["timestamp"]+STEP
            receipt=o.ingest(dict(start=b["timestamp"],received_at=cut,feed_id=FEED,contract=cfg["contract"],
                **{k+"_ticks":ticks(b[k]) for k in ("open","high","low","close")},volume=vol[i]))
            if cut<o.observer.start or cut>=o.observer.end:continue
            candidates=[c for x in receipt["output"]["payload"]["observations"] if x["cadence"]==60 for c in x["candidate_geometry"] if "ifvg_first_strict_close" in c["comparators"]]
            counts["m1_strict_close_observations"]+=len(candidates)
            if candidates and "M1" not in chosen:
                c=candidates[0];a=save_review(e,dict(observer_seq=o.count,observer_row_hash=o.head,expected_head=None,review_inputs=dict(record_id=c["record_id"])))
                chosen["M1"]=dict(cut=cut.isoformat(),row_hash=a["row_hash"],review_sha256=a["result"]["review_sha256"],dossier_id=c["record_id"])
                print("M1",cut,flush=True)
            mins=minute[:(i+1)//2]
            if cut.second==0 and "M2" not in chosen:
                q=m2_candidate(mins,cut)
                if q:
                    a=m2.save(dict(dossier_id="engineering_m2",expected_head=None,request=encode(dict(instrument="MNQ",feed_id=FEED,review=q))))
                    chosen["M2"]=dict(cut=cut.isoformat(),row_hash=a["row_hash"],review_sha256=a["result"]["sequence"]["review_sha256"],dossier_id=a["dossier_id"],geometry_blockers=a["result"]["sequence"]["geometry_review"]["blockers"])
                    print("M2",cut,flush=True)
            if cut.second==30 and "M3" not in chosen:
                q=m3_candidate(half[:i+1],mins,cut)
                if q:
                    a=m3.save(dict(dossier_id="engineering_m3",expected_head=None,request=encode(dict(instrument="MNQ",feed_id=FEED,review_version=2,review=q))))
                    chosen["M3"]=dict(cut=cut.isoformat(),row_hash=a["row_hash"],review_sha256=a["result"]["sequence"]["review_sha256"],dossier_id=a["dossier_id"],geometry_blockers=a["result"]["sequence"]["geometry_review"]["blockers"])
                    print("M3",cut,flush=True)
        counts["observer_bars"]=o.count
    with ObserverStore(root/"observer.db",**cfg) as o,M1EvidenceStore(root/"m1.db",o) as e,M2Store(root/"m2.db") as m2,M3Store(root/"m3.db") as m3:
        for m,s in (("M1",e),("M2",m2),("M3",m3)):
            rows=s.history()
            if [r["row_hash"] for r in rows]!=([chosen[m]["row_hash"]] if m in chosen else []):raise ValueError("Saved dossier replay mismatch")
    # Join the actual saved cases without inventing opportunity or execution coverage.
    from fede_august_session_timeline436 import review_timeline
    snapshots=[]
    for t in sorted({v["cut"] for v in chosen.values()}):
        refs=dict.fromkeys(("M1","M2","M3"))
        for m,c in chosen.items():
            if c["cut"]!=t:continue
            refs[m]=(dict(observer="observer.db",evidence="m1.db",config="config.json",row_hash=c["row_hash"])
                     if m=="M1" else dict(database=m.lower()+".db",row_hash=c["row_hash"]))
        snapshots.append(dict(cut=t,dossiers=refs))
    timeline=review_timeline(dict(ledger=dict(day=DAY.isoformat(),session="NY_AM",events=[],coverage=[]),snapshots=snapshots),base_dir=root)
    if any(f["available_models"] or f["applicable_budget_status"]!="unresolved" or f["comparison_ready"] for f in timeline["snapshots"]):
        raise ValueError("Undeclared source coverage promoted")
    write_new(root/"timeline.json",canonical(timeline).encode("utf-8"))
    r=dict(format="fede_shared_session_candidate_production/v1",day=DAY.isoformat(),feed_id=FEED,
        tick_sha256=SAMPLE_SHA,minute_bars=len(minute),half_bars=len(half),counts=dict(counts),cases=chosen,timeline_sha256=timeline["timeline_sha256"],
        timeline_cutoffs=timeline["reviewed_cutoffs"],timeline_blockers=timeline["timeline_blockers"],
        source_opportunity_coverage_declared=False,
        selection_scope="first engineering fixture for each model, not source selector",same_session=True,
        source_conditions_inferred=False,missing_model_not_no_entry=True,source_model_certified=False,
        revalidated_after_reopen=True,independent_holdout=False,**FLAGS)
    r=dict(r,workflow_sha256=digest(r));write_new(root/"workflow.json",canonical(r).encode("utf-8"));return r
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--destination",required=True);a=p.parse_args()
    print(workflow(a.destination),flush=True)
