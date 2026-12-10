"""Individual historical comparator review queue, without source model classification."""
from datetime import datetime,time
from hashlib import sha256
from collections import Counter
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,MIN,load,contiguous,aggregate,first_reclaim
from fede_2026_asia_pm_structure_context import pivots,htf_state
from fede_2026_ifvg import detect_fvgs,detect_ifvg_events
from fede_2026_model_review_contract import SHARED,SPECIFIC
from fede_2026_m1_m2_joint_geometry import CASES
from fede_2026_source_schedule import NY
from fede_2026_precedence_context_reconciliation import PUBLIC as PARENT,CUTS

PUBLIC=ROOT/"reports/fede_2026_individual_adjudication_queue_2026-12-10.json"

def inspect(bars,formation,observed,direction,opening):
    if not bars or bars[-1]["timestamp"]+MIN!=observed or any(b["timestamp"]!=bars[0]["timestamp"]+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Exact completed prefix required")
    origin=bars[0]["timestamp"]; n=len(bars)
    if not origin<=opening<observed or direction not in (-1,1):raise ValueError("Invalid session or direction")
    idx=int((formation-origin)/MIN)
    if origin+idx*MIN!=formation:raise ValueError("Invalid formation clock")
    events=[e for e in detect_ifvg_events(bars,1) if e.created_index==idx and e.inverted_index==n-1 and e.signal_direction==direction]
    if len(events)!=1:raise ValueError("Comparator identity mismatch")
    e=events[0]; field="high" if direction==1 else "low"; edge=e.upper if direction==1 else e.lower
    first_wick=next(i for i in range(idx+1,n) if direction*(bars[i][field]-edge)>0)
    start=int((opening-origin)/MIN)
    def at(i):return (origin+i*MIN).astimezone(NY).isoformat()
    refs=pivots(bars,1,1,origin)
    sweeps=[]; targets=set()
    for r in refs:
        if r["available"]>n:continue
        px=r["price"]; i=r["pivot"]
        if r["side"]==-direction:
            hit=first_reclaim(bars,px,r["side"],max(start,r["available"]))
            if hit["reclaim"] is not None:sweeps.append((i,hit["reclaim"]))
        elif direction*(px-bars[-1]["close"])>0 and not any(direction*(b[field]-px)>=0 for b in bars[i+1:]):
            targets.add(px)
    poi={}
    for tf in (5,15,30):
        count=0; touched=0; far=0
        prefix=bars[:n//tf*tf]
        for g in detect_fvgs(aggregate(prefix,tf),tf) if prefix else []:
            if g.direction!=direction:continue
            ready=(g.created_index+1)*tf
            seg=bars[max(ready,start):]
            if not seg:continue
            count+=1
            touched+=any(b["high"]>=g.lower and b["low"]<=g.upper for b in seg)
            far+=any(b["low"]<=g.lower if direction==1 else b["high"]>=g.upper for b in seg)
        poi[str(tf)]={"same_direction_zones_with_session_observation":count,"range_overlap_count":touched,"far_threshold_count":far}
    htf={str(tf):htf_state(pivots(bars,tf,1,origin),n) for tf in (15,60,240)}
    return {"first_wick_observed":at(first_wick+1),"strict_close_observed":at(n),
        "wick_lead_seconds":(n-first_wick-1)*60,
        "session_first_reclaim_proxy_count":len(sweeps),
        "reclaim_on_comparator_bar_count":sum(j==n-1 for i,j in sweeps),
        "poi_session_observations":poi,"unreached_ahead_1m_width1_distinct_pivot_prices":len(targets),
        "bounded_htf_pivot_state":htf,"intrabar_order_resolved":False}

def build():
    raw=PARENT.read_bytes(); parent=json.loads(raw.decode("utf-8-sig"))
    if parent["source_id"]!="IzV6U0RjU7k" or parent["source_assertions_added"] or parent["execution_authorized"]:raise ValueError("Expected unresolved parent")
    cutraw=(ROOT/"reports"/CUTS).read_bytes()
    if sha256(cutraw).hexdigest()!=parent["report_hashes"][CUTS]:raise ValueError("Cutoff report mismatch")
    cuts=json.loads(cutraw.decode("utf-8-sig")); records=[]
    for sym,models in parent["symbols"].items():
        path=DATA.with_name(sym+"_1m_sample.csv"); h=sha256(path.read_bytes()).hexdigest()
        if h!=cuts["input_hashes"][sym]:raise ValueError("Input identity mismatch")
        data=load(path)
        for example,rows in models.items():
            last=rows[-1]; end=datetime.fromisoformat(last["cut_ny"])
            origin=CASES[example][0] if example!="M3" else datetime(2026,8,19,18,tzinfo=NY)
            opening=datetime.combine(end.date(),time(9,30),NY)
            for ev in last["market"]["events"]:
                formed=datetime.fromisoformat(ev["formation"]); observed=datetime.fromisoformat(ev["observed_at"])
                side={"bullish":1,"bearish":-1}[ev["direction"]]
                prefix=contiguous(data,origin,int((observed-origin)/MIN))
                desc=inspect(prefix,formed,observed,side,opening)
                key=[sym,h,formed.isoformat(),observed.isoformat(),side]
                records.append({"id":sha256(json.dumps(key,separators=(",",":")).encode()).hexdigest(),
                    "instrument":sym,"illustrated_case_not_model_assignment":example,"formation":ev["formation"],"observed_at":ev["observed_at"],
                    "direction":ev["direction"],"strictly_before_final_context_cut":observed<end,
                    "local_descriptors":desc,"source_review":{m:{k:None for k in SHARED+SPECIFIC[m]} for m in SPECIFIC},
                    "selected_source_model":None,"source_opportunity_state":None,"source_rejection_reason":None,
                    "source_evidence_ref":None,"source_decision_time":None,"source_contextual_dol":None,
                    "source_coverage_certified":False,"execution_authorized":False})
    if len({r["id"] for r in records})!=len(records):raise ValueError("Duplicate event")
    return {"source_id":"IzV6U0RjU7k","parent_sha256":sha256(raw).hexdigest(),"input_hashes":cuts["input_hashes"],
        "records":records,"counts":dict(Counter(r["instrument"] for r in records)),
        "prior_records":sum(r["strictly_before_final_context_cut"] for r in records),
        "source_assertions_added":0,"native_m3_trigger_available":False,"execution_authorized":False,"signals":0,"backtest_trades":0,
        "scope":"Local bounded minute descriptors only; POI counts are session overlap and threshold proxies, not source reactions; HTF width1 structural state not source bias; first reclaim post-session/confirmation not source sweep."}
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
