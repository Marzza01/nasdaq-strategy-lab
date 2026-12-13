"""Historical Unicorn confluence review using explicit geometry, not a detector."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime
from fede_historical_turtle_soup445 import review as turtle,fixture_requests
from fede_historical_turtle_soup444 import norm,FLAGS,MIN
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_block_geometry_tool import block,selected
from fede_day17_19_execution_review import ticks
from fede_ifvg_version_scope import cues,window
from fede_2026_bound_context_review import digest
from fede_local_journal_store import canonical
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_historical_unicorn_section447_2026-12-12.json"
CAP=ROOT/"reports/_source_caption_temp/o--7Hb4dloA.es-orig.vtt"
SHA="1768db1e3ce87d873761c58fdbc967954836ec697a2ce3a11926879683576e8c"
def documentary():
    raw=CAP.read_bytes()
    if sha256(raw).hexdigest()!=SHA:raise ValueError("Source changed")
    c=cues(raw)
    spans=[(70,100,("inverse de 2 minutos","liquidity de 15 minutos","smt")),
           (165,215,("alinear fair value up","breaker block","inverse")),
           (280,343,("un minuto","no es un breaker block tan relevante","rompio estructura anteriormente")),
           (350,410,("fair value up","breaker block","liquidez externa"))]
    for a,b,terms in spans:
        if not all(t in norm(window(c,a,b)) for t in terms):raise ValueError("Source anchor absent "+str(a))
    return dict(video_id="o--7Hb4dloA",caption_sha256=SHA,spans=[list(x[:2]) for x in spans],
        historical_confluences=["Breaker","FVG","IFVG","bias","external liquidity"],
        narrated_ifvg_minutes=[1,2],narrated_objective_minutes=15,
        overlapping_zone_sufficient=False,exact_overlap_predicate=None,
        inverted_ob_lifecycle_primary_confirmed=False,source_model_certified=False,mandatory_2026_gate=False,**FLAGS)
def review(*,turtle_request,fvg_id):
    q=turtle_request
    if q["poi"]["kind"] not in ("block_geometry","breaker_geometry"):raise ValueError("Explicit block geometry required")
    t=turtle(**q);bars=q["bars"];cut=clock(q["cut"]);side=q["side"]
    inv=inventory(bars=bars,cut=cut);p=inv["payload"]
    z=selected(block(output=inv,bars=bars,pivot_id=q["poi"]["pivot_id"])["zones"],q["poi"]["reference_id"])
    f=selected(p["poi"],fvg_id)
    if f["side"]!=side:raise ValueError("Directional FVG required")
    if q.get("trigger_id")==fvg_id:raise ValueError("Separate POI and trigger required")
    lo=max(ticks(z["lower"]),ticks(f["lower"]));hi=min(ticks(z["upper"]),ticks(f["upper"]))
    available=max(t["poi"]["available_at"],f["available_at"])
    av=datetime.fromisoformat(available)
    rows=[dict(t=clock(b["timestamp"]),**{k:ticks(b[k]) for k in ("open","high","low","close")}) for b in bars if clock(b["timestamp"])>=av]
    def first(rs,fn):return next(((b["t"]+MIN).isoformat() for b in rs if fn(b)),None)
    def contact(l,h):return first(rows,lambda b:b["low"]<=h and b["high"]>=l)
    bcontact=contact(ticks(z["lower"]),ticks(z["upper"]))
    fcontact=contact(ticks(f["lower"]),ticks(f["upper"]))
    joint=contact(lo,hi) if lo<=hi else None
    far=None if lo>hi else lo if side==1 else hi
    invalid=None if far is None else first(rows,lambda b:side*(b["close"]-far)<0)
    # A close back out of the overlap in the favorable direction is a comparator, not source rejection.
    later=[] if joint is None else [b for b in rows if (b["t"]+MIN).isoformat()>=joint]
    reject=None if joint is None else first(later,lambda b:side*(b["close"]-(hi if side==1 else lo))>0)
    def rel(a,b):return "unobserved" if a is None or b is None else "before" if a<b else "after" if a>b else "same_completed_minute"
    tr=t["trigger"];tc=None if tr is None else tr["close"]
    diagnostics=list(t["diagnostics"])
    if lo>=hi:diagnostics.append("no_positive_width_overlap")
    if joint is None:diagnostics.append("joint_contact_unobserved")
    if invalid is not None:diagnostics.append("overlap_far_close_observed")
    if reject is None:diagnostics.append("favorable_close_outside_overlap_unobserved")
    if rel(tc,joint)!="after":diagnostics.append("ifvg_close_not_strictly_after_joint_contact")
    if f["first_minute_close_beyond_at"] is not None:diagnostics.append("directional_fvg_far_close_observed")
    out=dict(format="fede_historical_unicorn_review/v1",cut=cut.isoformat(),prefix_sha256=p["prefix_sha256"],
        turtle_review_sha256=t["review_sha256"],block_geometry_kind=q["poi"]["kind"],block_reference_id=t["poi"]["reference_id"],
        fvg_reference_id=fvg_id,block_timeframe=z["timeframe"],fvg_timeframe=f["timeframe"],
        overlap_kind="positive_width" if lo<hi else "equal_boundary" if lo==hi else "disjoint",
        overlap_width_ticks=max(0,hi-lo),joint_available_at=available,
        block_contact_since_joint_availability=bcontact,fvg_contact_since_joint_availability=fcontact,
        first_intersection_contact=joint,first_overlap_far_close=invalid,first_favorable_close_outside_overlap=reject,
        ifvg_close_vs_joint_contact=rel(tc,joint),ifvg_close_vs_favorable_close=rel(tc,reject),
        original_turtle_diagnostics=t["diagnostics"],diagnostics=diagnostics,diagnostics_not_source_vetoes=True,
        trigger_two_minute_supported=False,source_breaker_selected=None,source_model_certified=False,
        source_bias_selected=None,source_smt_selected=None,intrabar_order_resolved=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def fixture():
    _,q,_=fixture_requests()
    q=dict(q,bars=[dict(b) for b in q["bars"]])
    q["bars"][185]["low"]=92
    q["bars"][186]["low"]=91
    p=inventory(bars=q["bars"],cut=q["cut"])["payload"]
    a=q["bars"][0]["timestamp"]
    g=next(x for x in p["poi"] if x["timeframe"]==1 and x["side"]==1 and x["bar_start"]==(a+185*MIN).isoformat())
    return dict(turtle_request=q,fvg_id=g["reference_id"])
def build():
    return dict(section=447,source=documentary(),synthetic=review(**fixture()),source_example=False,source_model_certified=False,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"));print("UNICORN",r["synthetic"],"SHA",digest(r),flush=True)
