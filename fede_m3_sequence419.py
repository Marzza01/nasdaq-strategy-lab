"""August M3 manual review: context and native 30s evidence kept separate."""
from datetime import datetime,timedelta,timezone
from hashlib import sha256
from pathlib import Path
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,MIN,load,contiguous
from fede_2026_source_schedule import NY
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_2026_m3_destination_poi_review import inventory as destinations
from fede_m1_liquidity_source_boundary import observe
from fede_2026_ifvg import detect_fvgs
from fede_2026_model_review_contract import review as model_review
from fede_2026_bound_context_review import digest
from fede_day17_19_execution_review import ticks
from fede_ifvg_version_scope import cues,window
from fede_local_journal_backup import write_new
from fede_local_journal_ui import strict_json

PUBLIC=ROOT/"reports/fede_m3_sequence_section419_2026-12-12.json"
CAPTION_SHA="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"
REPORTS={
"poi":"b4097c59b25121e847460acfef137bb5593467de7f768b56c6eef4fc6c73572c",
"destination":"74906f9e0099b3504364139004d1530c4bb3370b509e0535e51fc7bced938b61",
"visual":"cd1248ec290b44bc96dc1debc7edf5206c3673b8c9505f31460cb402f3847da7",
"intake":"daac01340567eb66b3ef27a7d9ac7400739fd97e9db3fa7575baac5fa3bc3f60"}
NAMES={"poi":"fede_2026_m3_poi_target_crosscheck_2026-12-08.json","destination":"fede_2026_m3_destination_poi_review_2026-12-09.json",
"visual":"fede_2026_m3_destination_visual_reconciliation_2026-12-09.json","intake":"fede_2026_m3_subminute_intake_2026-12-10.json"}
STEP=timedelta(seconds=30)

def catalog():
    for k,h in REPORTS.items():
        if digest(json.loads((ROOT/"reports"/NAMES[k]).read_text(encoding="utf-8-sig")))!=h:raise ValueError("Source report changed")
    return dict(REPORTS)

def half_clock(t):
    if isinstance(t,str):t=datetime.fromisoformat(t)
    if not isinstance(t,datetime) or t.utcoffset() is None:raise ValueError("Aware timestamp required")
    t=t.astimezone(timezone.utc)
    if t.microsecond or t.second not in (0,30):raise ValueError("30s alignment required")
    return t

def half_review(minute,cut,side,tape,formation):
    if set(tape)!={"feed_id","provenance","bars"} or tape["provenance"] not in ("declared_observed_30s","synthetic_test"):
        raise ValueError("Explicit 30s provenance required")
    if not isinstance(tape["feed_id"],str) or not tape["feed_id"].strip():raise ValueError("Feed identity required")
    cut=clock(cut)
    if not minute:raise ValueError("Nonempty minute baseline required")
    start=clock(minute[0]["timestamp"]);rows=tape["bars"]
    if start+len(minute)*MIN!=cut or any(clock(b["timestamp"])!=start+i*MIN for i,b in enumerate(minute)):raise ValueError("Exact completed minute baseline required")
    if len(rows)!=2*len(minute):raise ValueError("Complete 30s prefix required")
    data=[]
    for i,b in enumerate(rows):
        if set(b)!={"timestamp","open","high","low","close"} or half_clock(b["timestamp"])!=start+i*STEP:raise ValueError("30s gap or schema")
        o,h,l,c=(ticks(b[k]) for k in ("open","high","low","close"))
        if not l<=min(o,c)<=max(o,c)<=h:raise ValueError("Invalid half-minute OHLC")
        data.append(dict(open=o,high=h,low=l,close=c))
    for i,b in enumerate(minute):
        a,z=data[2*i:2*i+2]
        if (a["open"],max(a["high"],z["high"]),min(a["low"],z["low"]),z["close"])!=tuple(ticks(b[k]) for k in ("open","high","low","close")):
            raise ValueError("30s OHLC does not reconcile to minute prefix")
    at=lambda i:(start+i*STEP).isoformat()
    gs=detect_fvgs(data)
    selected=half_clock(formation);g=next((g for g in gs if start+g.created_index*STEP==selected and g.direction==-side),None)
    if g is None:raise ValueError("Selected 30s gap absent")
    i=g.created_index
    first=lambda fn:next((at(j+1) for j in range(i+1,len(data)) if fn(data[j])),None)
    edge=g.upper if side==1 else g.lower
    wick=first(lambda b:side*(b["high" if side==1 else "low"]-edge)>0)
    close=first(lambda b:side*(b["close"]-edge)>0)
    return dict(formation_bar=selected.isoformat(),available_at=at(i+1),wick=wick,close=close,
        prefix_sha256=digest(dict(origin=start.isoformat(),cut=cut.isoformat(),bars=data)),feed_id=tape["feed_id"],provenance=tape["provenance"],minute_ohlc_reconciled=True,
        volume_reconciled=False,provider_authenticated=False,source_selected=None)

def review(*,bars,cut,side,selection,context,tape=None):
    cut=clock(cut)
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit side required")
    if set(selection)!={"liquidity_bar","width","reaction_id","destination_id","trigger_formation"}:raise ValueError("Exact selections required")
    w=selection["width"]
    inv=inventory(bars=bars,cut=cut,timeframes=(1,5),widths=(w,))["payload"]
    origin=clock(bars[0]["timestamp"]);level=clock(selection["liquidity_bar"])
    if not origin<=level<cut:raise ValueError("Reference outside prefix")
    def iso(i):return (origin+i*MIN).isoformat() if i is not None else None
    observations={}
    for tf in (1,5):
        anchor=origin+((level-origin)//(tf*MIN))*tf*MIN
        p=next((v for v in inv["liquidity"] if v["timeframe"]==tf and v["side"]==-side and v["bar_start"]==anchor.isoformat() and v["width"]==w),None)
        if p is None:observations[str(tf)]=None;continue
        a=(datetime.fromisoformat(p["available_at"])-origin)//MIN
        o=observe(bars,price=p["price"],side=-side,available=a,tf=tf)
        first=o["first_penetration"]
        observations[str(tf)]=dict(reference_id=p["reference_id"],available_at=p["available_at"],
           first_penetration=iso(first["end"]) if first else None,first_close_state=o["comparison_state"],
           later_recovery=iso(o["later_strict_inside_close_end"]),source_classification=None)
    _,zones=destinations(bars=bars,decision=cut,direction=side)
    byid={z["id"]:z for z in zones}
    if selection["reaction_id"]==selection["destination_id"]:raise ValueError("Distinct reaction and destination required")
    reaction=byid.get(selection["reaction_id"]);destination=byid.get(selection["destination_id"])
    if reaction is None or destination is None:raise ValueError("Selected zone absent")
    if reaction["direction"]!=side or destination["direction"]!=-side:raise ValueError("Selected zone direction mismatch")
    def zone(z):
        return {k:v for k,v in z.items() if k not in ("lower","upper")}
    if tape is None:
        if selection["trigger_formation"] is not None:raise ValueError("No 30s trigger without tape")
        trigger=None
    else:
        if selection["trigger_formation"] is None:raise ValueError("Explicit trigger formation required")
        trigger=half_review(bars,cut,side,tape,selection["trigger_formation"])
    gate=model_review(decision=cut,trigger_seconds=30,**context)
    blockers=[]
    if not any(o and o["first_penetration"] and (o["first_close_state"] in ("strict_inside_close","equal_close") or o["later_recovery"]) for o in observations.values()):blockers.append("liquidity_recovery_unobserved")
    contact=reaction["native_return_geometry"]["first_overlap"]
    if contact is None:blockers.append("reaction_contact_unobserved")
    if not destination["unreached_ahead"]:blockers.append("destination_not_unreached_ahead")
    if trigger is None:blockers.append("native_30s_prefix_unavailable")
    elif trigger["close"] is None:blockers.append("strict_close_comparator_unobserved")
    elif not contact or trigger["close"]<=contact:blockers.append("strict_close_not_later_than_reaction_contact")
    if trigger and trigger["close"]!=cut.isoformat():blockers.append("strict_close_not_at_snapshot_cut")
    if trigger and trigger["provenance"]=="synthetic_test":blockers.append("synthetic_data_only")
    if trigger and trigger["close"]:
        recovered=[o["later_recovery"] or (o["first_penetration"] if o["first_close_state"] in ("strict_inside_close","equal_close") else None) for o in observations.values() if o]
        if not any(t and t<=trigger["close"] for t in recovered):
            blockers.append("liquidity_recovery_not_observed_by_trigger")
    if gate["candidate_for_review"]!="M3":blockers.append("m3_not_selected_for_manual_review")
    result=dict(format="fede_august_m3_sequence/v1",source_reports=catalog(),prefix_sha256=inv["prefix_sha256"],cut=cut.isoformat(),side=side,
        liquidity=observations,reaction=zone(reaction),destination=zone(destination),trigger=trigger,
        unreached_destination_count=sum(z["unreached_ahead"] for z in zones),
        manual_review=gate,geometry_review=dict(blockers=blockers,comparison_ready=not blockers and not gate["blockers"],engineering_only=True),
        source_reaction_selected=None,source_destination_selected=None,source_tp_selected=None,
        source_model_certified=False,provider_authenticated=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(result,review_sha256=digest(result))

def case(sym):
    origin=datetime(2026,8,20,8,tzinfo=NY);cut=origin+115*MIN
    bars=contiguous(load(DATA.with_name(sym+"_1m_sample.csv")),origin,115)
    if bars is None:raise ValueError("Missing minute context")
    _,zones=destinations(bars=bars,decision=cut,direction=1)
    def z(tf,t,side):
        return next(x["id"] for x in zones if x["tf"]==tf and x["direction"]==side and datetime.fromisoformat(x["formed_at"]).astimezone(NY).strftime("%H:%M")==t)
    return dict(bars=bars,cut=cut,side=1,selection=dict(liquidity_bar=origin+80*MIN,width=1,reaction_id=z(5,"08:55",1),
        destination_id=z(3,"09:51",-1),trigger_formation=None),
        context=dict(opportunities=dict(M1=None,M2=None,M3=None),trade_taken=None,day_suitable=None,conditions={},coverage=None,same_clock_selection=None),tape=None)

def build():
    raw=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    if sha256(raw).hexdigest()!=CAPTION_SHA:raise ValueError("Caption mismatch")
    c=cues(raw)
    for a,b,terms in ((710,785,("variable tres","retroceso","malas condiciones")),(830,875,("falla en el","desplazamiento","reacci")),(895,940,("puntos de inter","no alcanz","bajista"))):
        if not all(t in window(c,a,b) for t in terms):raise ValueError("Source anchor missing")
    return dict(section=419,source_video_id="IzV6U0RjU7k",caption_sha256=CAPTION_SHA,source_reports=catalog(),
        source_spans=[[710,785],[830,875],[895,940]],cases={s:review(**case(s)) for s in ("NQ","MNQ")},
        raw_prices_published=False,source_assertions_added=0,official_results_changed=False,execution_authorized=False)

def decode_request(q):
    from copy import deepcopy
    q=deepcopy(q)
    if not isinstance(q,dict) or set(q)!={"bars","cut","side","selection","context","tape"}:raise ValueError("Exact request required")
    q["cut"]=datetime.fromisoformat(q["cut"])
    for b in q["bars"]:b["timestamp"]=datetime.fromisoformat(b["timestamp"])
    q["selection"]["liquidity_bar"]=datetime.fromisoformat(q["selection"]["liquidity_bar"])
    c=q["context"]
    for item in [*c["opportunities"].values(),c["trade_taken"],c["day_suitable"],c["coverage"],c["same_clock_selection"],*(i for cond in c["conditions"].values() for i in cond.values())]:
        if item is not None:item["available_at"]=datetime.fromisoformat(item["available_at"])
    return q

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--request");p.add_argument("--output");a=p.parse_args()
    if a.request and a.output:
        with Path(a.request).open("rb") as f:raw=f.read(4*1024*1024+1)
        if len(raw)>4*1024*1024:raise ValueError("Request too large")
        r=review(**decode_request(strict_json(raw.decode("utf-8-sig"))))
        write_new(a.output,json.dumps(r,indent=2).encode("utf-8"));print(r["review_sha256"]);raise SystemExit(0)
    if a.request or a.output:p.error("Both request and output required")
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    print(json.dumps({s:{k:x[k] for k in ("liquidity","reaction","destination","geometry_review","unreached_destination_count")} for s,x in r["cases"].items()},indent=2))
