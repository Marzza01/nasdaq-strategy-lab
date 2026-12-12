"""Reusable August M2 sequence review; explicit references, no inferred eligibility."""
from datetime import datetime,timedelta
from pathlib import Path
import json
from hashlib import sha256
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,MIN
from fede_2026_source_schedule import NY
from fede_2026_model_review_contract import review as model_review,SHARED,SPECIFIC
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_local_journal_backup import write_new
from fede_local_journal_ui import strict_json

REPORTS={
"poi_target":("fede_2026_m2_poi_target_crosscheck_2026-12-08.json","c60ee33153bb80b38b3005c4d47e759c6d230d265dc5674425487a6cc5656ddb"),
"annotation":("fede_2026_m2_ifvg_annotation_sequence_2026-12-09.json","5c5ffa3b23a1456af613479c9159907181f7e66b55da9d455c97a75936b8c5d0"),
"replay":("fede_2026_m2_replay_step_section205_2026-12-10.json","fdc62bf5075c125660d82a7a9b30de7b9ac97469449de8099cf0066a2e0e418c")}
CAPTION_SHA="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"
PUBLIC=ROOT/"reports/fede_m2_sequence_section416_2026-12-12.json"

def catalog():
    out={}
    for k,(n,h) in REPORTS.items():
        if digest(json.loads((ROOT/"reports"/n).read_text(encoding="utf-8-sig")))!=h:raise ValueError("Source report mismatch")
        out[k]=h
    return out

def review(*,bars,cut,side,selection,context):
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit side required")
    cut=clock(cut)
    if set(selection)!={"expansion_start","expansion_end","poi_bar","trigger_bar","final_bar","intermediate_bar","pivot_width"}:raise ValueError("Exact selection required")
    w=selection["pivot_width"]
    if type(w) is not int or w not in (1,2):raise ValueError("Unsupported pivot width")
    inv=inventory(bars=bars,cut=cut,timeframes=(1,5),widths=(w,))["payload"]
    origin=clock(bars[0]["timestamp"]);n=len(bars)
    def idx(k):
        t=clock(selection[k]);i=(t-origin)//MIN
        if not 0<=i<n:raise ValueError("Selected bar outside prefix")
        return i
    a,b,p,g,f,m=(idx(k) for k in ("expansion_start","expansion_end","poi_bar","trigger_bar","final_bar","intermediate_bar"))
    if not a<b<g or p%5 or f%5 or m>b:raise ValueError("Invalid selected chronology or alignment")
    def ts(i):return (origin+i*MIN).isoformat()
    def zone(i,tf,d):
        z=[x for x in inv["poi"] if x["bar_start"]==ts(i) and x["timeframe"]==tf and x["side"]==d]
        if len(z)!=1:raise ValueError("Selected gap missing")
        return z[0]
    poi=zone(p,5,side);trigger=zone(g,1,-side)
    def level(i,tf):
        x=[z for z in inv["liquidity"] if z["bar_start"]==ts(i) and z["timeframe"]==tf and z["width"]==w and z["side"]==side]
        if len(x)!=1:raise ValueError("Selected target pivot not confirmed")
        return x[0]
    final,middle=level(f,5),level(m,1)
    start_price=bars[a]["open"];extreme=bars[b]["high" if side==1 else "low"]
    displacement=side*(extreme-start_price)
    if displacement<=0:raise ValueError("Selected expansion direction mismatch")
    retrace=max(0,max(side*(extreme-bars[j]["low" if side==1 else "high"]) for j in range(b+1,n)))
    contact=poi["first_overlap_at"];wick=trigger["first_wick_beyond_at"];close=trigger["first_minute_close_beyond_at"]
    def relation(x,y):
        if x is None or y is None:return "unobserved"
        return "before" if x<y else "after" if x>y else "same_completed_bar"
    if set(context)!={"opportunities","trade_taken","day_suitable","conditions","coverage","same_clock_selection"}:raise ValueError("Explicit review context required")
    gate=model_review(decision=cut,trigger_seconds=60,**context)
    states=gate["condition_states"]["M2"]
    if set(states)!=set(SHARED+SPECIFIC["M2"]):raise ValueError("M2 contract changed")
    last=bars[-1]["close"]
    strict_order=0<side*(middle["price"]-last)<side*(final["price"]-last)
    # Diagnostics are explicit comparison conventions, not source entry rules.
    geometry_blockers=[]
    if any(side*(bars[j]["high" if side==1 else "low"]-extreme)>0 for j in range(a,b)):
        geometry_blockers.append("selected_expansion_end_not_extreme")
    if contact is None:geometry_blockers.append("poi_contact_unobserved")
    elif contact<=ts(b+1):geometry_blockers.append("poi_contact_not_later_than_expansion")
    if close is None:geometry_blockers.append("strict_close_comparator_unobserved")
    elif contact is None or close<=contact:geometry_blockers.append("strict_close_not_later_than_poi_contact")
    if poi["first_wick_beyond_at"] is not None:geometry_blockers.append("poi_far_wick_observed")
    if side*(last-(poi["upper"] if side==1 else poi["lower"]))<=0:
        geometry_blockers.append("latest_close_not_beyond_poi_near_edge")
    if not strict_order:geometry_blockers.append("objective_order_incompatible")
    def objective_reach(z,i,tf):
        px=z["price"];start=i+tf
        j=next((j for j in range(start,n) if side*(bars[j]["high" if side==1 else "low"]-px)>=0),None)
        return ts(j+1) if j is not None else None
    final_reach=objective_reach(final,f,5);middle_reach=objective_reach(middle,m,1)
    if final_reach is not None:geometry_blockers.append("final_reference_already_reached")
    if middle_reach is not None:geometry_blockers.append("intermediate_reference_already_reached")
    if gate["candidate_for_review"]!="M2":geometry_blockers.append("m2_not_selected_for_manual_review")
    # Enumerate path membership by two explicit anchors, without claiming source selection.
    paths={}
    for name,start in (("after_expansion",b+1),("after_poi_available",(clock(datetime.fromisoformat(poi["available_at"]))-origin)//MIN)):
        members=[z for z in inv["poi"] if z["timeframe"]==1 and z["side"]==-side
                 and ts(start)<=z["bar_start"]<=trigger["bar_start"]]
        paths[name]=dict(formation_bar_membership_count=len(members),
                         selected_trigger_included=any(z["reference_id"]==trigger["reference_id"] for z in members),
                         active_at_trigger_availability_count=sum(z["first_wick_beyond_at"] is None or z["first_wick_beyond_at"]>trigger["available_at"] for z in members))

    result=dict(format="fede_august_m2_sequence/v1",source_reports=catalog(),prefix_sha256=inv["prefix_sha256"],cut=cut.isoformat(),
       side=side,expansion=dict(start=ts(a),end_bar=ts(b),available_at=ts(b+1),distance_ticks=round(displacement*4,6),
        retracement_ticks=round(retrace*4,6),retracement_fraction=round(retrace/displacement,6),source_anchor_confirmed=False),
       poi_reference_id=poi["reference_id"],trigger_reference_id=trigger["reference_id"],
       chronology=dict(poi_available=poi["available_at"],contact=contact,trigger_available=trigger["available_at"],wick=wick,close=close,
        contact_vs_wick=relation(contact,wick),contact_vs_close=relation(contact,close),expansion_end_vs_contact=relation(ts(b+1),contact),
        poi_far_wick=poi["first_wick_beyond_at"],poi_far_close=poi["first_minute_close_beyond_at"]),
       objectives=dict(final_reference_id=final["reference_id"],intermediate_reference_id=middle["reference_id"],
        final_available=final["available_at"],intermediate_available=middle["available_at"],
        strict_order=strict_order,final_first_reach=final_reach,intermediate_first_reach=middle_reach,
        final_penetration=final["first_wick_breach_at"],intermediate_penetration=middle["first_wick_breach_at"]),
       manual_review=gate,source_condition_states_not_inferred=True,
       geometry_review=dict(blockers=geometry_blockers,comparison_ready=not geometry_blockers and not gate["blockers"],
        path_comparisons=paths,source_path_selector=None,engineering_conventions_only=True),
       timing=dict(typical_ny="10:00-10:30",possible_end_ny="11:00",fixed_start_veto=False),
       source_selectors_certified=False,provider_authenticated=False,intrabar_order_resolved=False,
       execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(result,review_sha256=digest(result))

def case(sym,n=167):
    origin=datetime(2026,8,19,7,tzinfo=NY)
    bars=contiguous(load(DATA.with_name(sym+"_1m_sample.csv")),origin,n)
    if bars is None:raise ValueError("Missing case data")
    t=lambda i:origin+i*MIN
    selection=dict(expansion_start=t(150),expansion_end=t(162),poi_bar=t(160),trigger_bar=t(164),final_bar=t(45),intermediate_bar=t(162),pivot_width=1)
    context=dict(opportunities=dict(M1=None,M2=None,M3=None),trade_taken=None,day_suitable=None,conditions={},coverage=None,same_clock_selection=None)
    return dict(bars=bars,cut=t(n),side=-1,selection=selection,context=context)

def build():
    raw=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    if sha256(raw).hexdigest()!=CAPTION_SHA:raise ValueError("Caption mismatch")
    c=cues(raw)
    for a,b,terms in ((640,686,("8:00","8:15","10:30","11:00")),(678,713,("retroceso","continuaci","expansi")),(1020,1075,("variable n","fair value gap de 5 minutos","ifvg de un minuto","nico fair value gap"))):
        if not all(t in window(c,a,b) for t in terms):raise ValueError("Source anchor missing")
    return dict(section=416,source_video_id="IzV6U0RjU7k",caption_sha256=CAPTION_SHA,
       source_spans=[[640,713],[1020,1120]],source_reports=catalog(),
       source_scope="August framework; illustrative 5m POI and 1m IFVG; expansion/pullback thresholds and M1 absence not certified",
       cases={sym:{str(n):review(**case(sym,n)) for n in (166,167)} for sym in ("NQ","MNQ")},
       raw_prices_published=False,source_assertions_added=0,official_results_changed=False,execution_authorized=False)

def load_request(path):
    with Path(path).open("rb") as f:raw=f.read(4*1024*1024+1)
    if len(raw)>4*1024*1024:raise ValueError("Request too large")
    return decode_request(strict_json(raw.decode("utf-8-sig")))

def decode_request(raw):
    from copy import deepcopy
    q=deepcopy(raw)
    if not isinstance(q,dict) or set(q)!={"bars","cut","side","selection","context"}:raise ValueError("Exact request required")
    q["cut"]=datetime.fromisoformat(q["cut"])
    for b in q["bars"]:b["timestamp"]=datetime.fromisoformat(b["timestamp"])
    q["selection"]={k:datetime.fromisoformat(v) if k!="pivot_width" else v for k,v in q["selection"].items()}
    c=q["context"]
    for item in [*c["opportunities"].values(),c["trade_taken"],c["day_suitable"],c["coverage"],c["same_clock_selection"],*(i for cond in c["conditions"].values() for i in cond.values())]:
        if item is not None:item["available_at"]=datetime.fromisoformat(item["available_at"])
    return q

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--request");p.add_argument("--output");a=p.parse_args()
    if a.request and a.output:
        r=review(**load_request(a.request));write_new(a.output,json.dumps(r,indent=2).encode("utf-8"));print(r["review_sha256"]);raise SystemExit(0)
    if a.request or a.output:p.error("Both request and output required")
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    print(json.dumps({sym:{n:{"chronology":v["chronology"],"expansion":v["expansion"],"strict_target_order":v["objectives"]["strict_order"],"blockers":v["manual_review"]["blockers"]} for n,v in x.items()} for sym,x in r["cases"].items()},indent=2))
