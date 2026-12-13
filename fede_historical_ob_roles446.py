"""Historical OB quality review: explicit extreme/decisional role hypotheses.
Reuse existing block geometry; never certify a structure shift, mitigation or Breaker.
"""
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
import unicodedata
from fede_ifvg_version_scope import cues,window
from fede_structure_liquidity_poi_tool import inventory,clock,MIN
from fede_block_geometry_tool import block,selected
from fede_2026_bound_context_review import digest
from fede_local_journal_store import canonical
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_historical_ob_roles_section446_2026-12-12.json"
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
SOURCES=(
 ("cxOu2bcgDjo.es.vtt","28231b6a342005fb89ee3848461927df1516cb32f02643138566d49113db97c5",195,235,("ultima vela alcista previo","mitigado","no vuelve a tener otro uso")),
 ("cxOu2bcgDjo.es.vtt","28231b6a342005fb89ee3848461927df1516cb32f02643138566d49113db97c5",270,315,("quiebre de estructura bajista","ultima vela exacta")),
 ("cxOu2bcgDjo.es.vtt","28231b6a342005fb89ee3848461927df1516cb32f02643138566d49113db97c5",385,475,("fair value gap","bos que genere","market structure shift","previo a haber creado","previo a llegar a tocar","no haber sido mitigados")),
 ("cxOu2bcgDjo.es.vtt","28231b6a342005fb89ee3848461927df1516cb32f02643138566d49113db97c5",475,540,("decisional y el extremo","liquidez previa","ultima vela contraria","previo al bos")),
 ("o--7Hb4dloA.es-orig.vtt","1768db1e3ce87d873761c58fdbc967954836ec697a2ce3a11926879683576e8c",280,375,("no es un breaker block tan relevante","rompio estructura anteriormente","rechazar")),
 ("Zpa2xO_reMI.es-orig.vtt","6f3d5e311e66b9962d5a0953bd096d49e86a2047f54f7af44b764ea75d7f5421",430,478,("rompio estructura a la baja","breaker block","precio rechaza")),
)
def norm(s):return "".join(c for c in unicodedata.normalize("NFD",s.lower()) if not unicodedata.combining(c))
def documentary():
    anchors=[]
    for n,h,a,b,terms in SOURCES:
        raw=(ROOT/"reports/_source_caption_temp"/n).read_bytes()
        if sha256(raw).hexdigest()!=h or not all(t in norm(window(cues(raw),a,b)) for t in terms):raise ValueError("Source anchor mismatch "+n+" "+str(a))
        anchors.append(dict(video=n.split(".")[0],sha256=h,span=[a,b]))
    return dict(anchors=anchors,ob_quality_historical=["FVG inefficiency","BOS producing MSS","liquidity before block creation","liquidity before contact","not previously used"],
        extreme_role="last opposite candle before broader trend change",
        decisional_role="last opposite candle before BOS",
        exact_candle_boundary=None,exact_mitigation_predicate=None,exact_inducement_selector=None,
        breaker_primary="prior structure break area and rejection",
        inverted_ob_lifecycle_primary_confirmed=False,overlap_alone_sufficient=False,
        mandatory_2026_gate=False,source_model_certified=False,**FLAGS)
def review(*,bars,cut,side,extreme,decisional):
    cut=clock(cut)
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit direction required")
    inv=inventory(bars=bars,cut=cut);p=inv["payload"]
    def role(q):
        if not isinstance(q,dict) or set(q)!={"pivot_id","zone_id","fvg_id","prior_liquidity_id","approach_liquidity_id"}:
            raise ValueError("Explicit role references required")
        r=block(output=inv,bars=bars,pivot_id=q["pivot_id"])
        z=selected(r["zones"],q["zone_id"])
        if z["side"]!=side:raise ValueError("Role side mismatch")
        def optional(rows,rid):return None if rid is None else selected(rows,rid)
        g=optional(p["poi"],q["fvg_id"])
        l=optional(p["liquidity"],q["prior_liquidity_id"])
        a=optional(p["liquidity"],q["approach_liquidity_id"])
        if g is not None and (g["side"]!=side or g["timeframe"]!=z["timeframe"]):raise ValueError("Directional same-timeframe FVG required")
        if any(v is not None and v["side"]!=-side for v in (l,a)):raise ValueError("Opposing liquidity reference required")
        def rel(x,y):return "unobserved" if x is None or y is None else "before" if x<y else "after" if x>y else "same_completed_minute"
        f=None if g is None else dict(reference_id=g["reference_id"],available_at=g["available_at"],
            formation_vs_block_candle=rel(g["bar_start"],z["candle_start"]),availability_vs_break=rel(g["available_at"],z["available_at"]),
            availability_vs_contact=rel(g["available_at"],z["first_overlap_at"]),same_timeframe=True)
        def liq(v,anchor):
            return None if v is None else dict(reference_id=v["reference_id"],available_at=v["available_at"],
                first_strict_wick=v["first_wick_breach_at"],wick_vs_anchor=rel(v["first_wick_breach_at"],anchor))
        return dict(pivot_id=q["pivot_id"],zone_id=z["reference_id"],timeframe=z["timeframe"],variant=z["variant"],
            candle_start=z["candle_start"],available_at=z["available_at"],first_contact=z["first_overlap_at"],
            first_minute_close_beyond=z["first_minute_close_beyond_at"],first_native_close_beyond=z["first_native_close_beyond_at"],
            fvg=f,prior_liquidity=liq(l,z["candle_start"]),approach_liquidity=liq(a,z["first_overlap_at"]),
            prior_use_certified=None,mitigation_certified=None,mss_certified=None,source_role_certified=False)
    e=role(extreme);d=role(decisional)
    if e["timeframe"]!=d["timeframe"] or e["pivot_id"]==d["pivot_id"] or e["available_at"]>=d["available_at"] or e["candle_start"]>=d["candle_start"]:
        raise ValueError("Distinct chronological same-timeframe roles required")
    out=dict(format="fede_historical_ob_roles/v1",cut=cut.isoformat(),side=side,prefix_sha256=p["prefix_sha256"],
        extreme=e,decisional=d,role_order_geometry=True,role_assignment="explicit reviewer hypothesis; not inferred CHoCH/BOS",
        source_breaker_selected=None,source_model_certified=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def fixture():
    a=datetime(2026,1,6,tzinfo=timezone.utc)
    prices=[(100,101,99,100),(101,105,100,104),(104,104,101,102),(102,104,100,101),
        (101,107,101,106),(108,110,108,109),(109,109,106,107),(107,109,105,106),
        (106,112,106,111),(113,114,113,114),(114,114,104,105),(105,110,104,109)]
    bars=[dict(timestamp=a+i*MIN,**dict(zip(("open","high","low","close"),v))) for i,v in enumerate(prices)]
    cut=a+len(bars)*MIN;inv=inventory(bars=bars,cut=cut);p=inv["payload"]
    def selection(i,j):
        pivot=next(r for r in p["liquidity"] if r["timeframe"]==1 and r["width"]==1 and r["side"]==1 and r["bar_start"]==(a+i*MIN).isoformat())
        z=block(output=inv,bars=bars,pivot_id=pivot["reference_id"])["zones"][0]
        g=next(r for r in p["poi"] if r["timeframe"]==1 and r["side"]==1 and r["bar_start"]==(a+j*MIN).isoformat())
        return dict(pivot_id=pivot["reference_id"],zone_id=z["reference_id"],fvg_id=g["reference_id"],prior_liquidity_id=None,approach_liquidity_id=None)
    return dict(bars=bars,cut=cut,side=1,extreme=selection(1,5),decisional=selection(5,9))
def build():
    return dict(section=446,source=documentary(),synthetic=review(**fixture()),source_example=False,source_model_certified=False,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("ROLES",r["synthetic"],"SHA",digest(r),flush=True)

# Section 449: version-separated context, using the same inventory and block tool.
INDUCEMENT_SOURCES=(
 ("cxOu2bcgDjo.es.vtt","28231b6a342005fb89ee3848461927df1516cb32f02643138566d49113db97c5",642,750,("liquidez que se va generando en la estructura media","oferta no mitigada","reaccionamos el fair value gap","liquida estos minimos")),
 ("66XrQphkgbE.es.vtt","6fd3c781056d66beacb9fcd59348d991959645e91eafc1004c0babbbb6dae217",1065,1120,("liquidez que se va","swing low","punto de interes")),
 ("8S2r0eqPt4g.es-orig.vtt","f3372dc6eeab011696a4ddbb53e3b55033bc22867dc7e5a344c6457f8b906aaf",855,895,("inducement","liquidez interna","liquidez externa")),
 ("Fn3ag4ZCtv8.es-orig.vtt","bde008dc3533c2265f5d9596eae67158dfdc7cf534dddd61aa56a41825bdeaba",1160,1230,("reject block","cuando hablamos de la mecha","vuelve y lo respeta")),
)
def approach_documentary():
    anchors=[]
    for n,h,a,b,terms in INDUCEMENT_SOURCES:
        raw=(ROOT/"reports/_source_caption_temp"/n).read_bytes()
        if sha256(raw).hexdigest()!=h or not all(t in norm(window(cues(raw),a,b)) for t in terms):raise ValueError("Source anchor mismatch "+n)
        anchors.append(dict(video=n.split(".")[0],sha256=h,span=[a,b]))
    return dict(anchors=anchors,inducement_context="intermediate liquidity generated toward a POI or relevant swing",
        historical_example="FVG reaction before reaching an unused demand/supply zone",
        mandatory_inducement=False,exact_selector=None,source_mitigation_predicate=None,
        reject_block="wick-oriented OB description; distinct from Breaker",
        exact_reject_wick_boundary=None,mandatory_2026_gate=False,source_model_certified=False,**FLAGS)

def approach_review(*,bars,cut,side,pivot_id,zone_id,fvg_id,liquidity_ids):
    from fede_day17_19_execution_review import ticks
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit direction required")
    if not isinstance(liquidity_ids,list) or not 1<=len(liquidity_ids)<=32 or len(set(liquidity_ids))!=len(liquidity_ids):raise ValueError("Unique explicit liquidity references required")
    cut=clock(cut);inv=inventory(bars=bars,cut=cut);p=inv["payload"]
    z=selected(block(output=inv,bars=bars,pivot_id=pivot_id)["zones"],zone_id)
    g=selected(p["poi"],fvg_id)
    if z["side"]!=side or g["side"]!=side:raise ValueError("Directional block and FVG required")
    for b in bars:
        for k in ("open","high","low","close"):ticks(b[k])
    bc=z["first_overlap_at"];fc=g["first_overlap_at"]
    def rel(a,b):return "unobserved" if a is None or b is None else "before" if a<b else "after" if a>b else "same_completed_minute"
    # Compare the actual selected POI's first contact, not a later contact chosen with hindsight.
    refs=[]
    for rid in liquidity_ids:
        v=selected(p["liquidity"],rid)
        if v["side"]!=-side:raise ValueError("Approach liquidity must oppose direction")
        price=ticks(v["price"]);near=ticks(z["upper"] if side==1 else z["lower"])
        wick=v["first_wick_breach_at"]
        refs.append(dict(reference_id=rid,timeframe=v["timeframe"],available_at=v["available_at"],
            pivot_vs_block_availability=rel(v["bar_start"],z["available_at"]),
            availability_vs_fvg_contact=rel(v["available_at"],fc),
            availability_vs_block_contact=rel(v["available_at"],bc),
            first_strict_sweep=wick,sweep_vs_block_contact=rel(wick,bc),
            price_on_approach_side=side*(price-near)>0,first_minute_close_breach=v["first_minute_close_breach_at"],
            first_native_close_breach=v["first_native_close_breach_at"]))
    notes=[]
    if rel(fc,bc)!="before":notes.append("fvg_contact_not_strictly_before_first_block_contact")
    if any(v["availability_vs_block_contact"]!="before" for v in refs):notes.append("liquidity_not_known_strictly_before_block_contact")
    if any(v["sweep_vs_block_contact"]!="before" for v in refs):notes.append("liquidity_sweep_not_strictly_before_block_contact")
    if any(not v["price_on_approach_side"] for v in refs):notes.append("liquidity_not_on_declared_approach_side")
    out=dict(format="fede_historical_ob_approach/v1",cut=cut.isoformat(),prefix_sha256=p["prefix_sha256"],
        side=side,block_reference_id=zone_id,block_available_at=z["available_at"],first_block_contact=bc,
        fvg_reference_id=fvg_id,fvg_available_at=g["available_at"],first_fvg_contact=fc,
        fvg_contact_vs_block_contact=rel(fc,bc),
        fvg_far_close=g["first_minute_close_beyond_at"],block_far_close=z["first_minute_close_beyond_at"],
        liquidity=refs,diagnostics=notes,diagnostics_not_source_vetoes=True,
        source_inducement_selected=None,source_mitigation_certified=None,intrabar_order_resolved=False,
        source_model_certified=False,**FLAGS)
    return dict(out,review_sha256=digest(out))

def reject_wick_review(*,bars,cut,side,candle_start,timeframe):
    from fede_day17_19_execution_review import ticks
    from fede_2026_asia_pm_candidates import aggregate
    from fede_block_geometry_tool import lifecycle
    cut=clock(cut);start=clock(candle_start)
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit side required")
    inv=inventory(bars=bars,cut=cut,timeframes=(timeframe,),widths=(1,))
    origin=clock(bars[0]["timestamp"]);i=(start-origin)//MIN
    if i<0 or (start-origin)%(timeframe*MIN) or i+timeframe>len(bars):raise ValueError("Exact completed native candle required")
    data=[dict(timestamp=clock(b["timestamp"]),**{k:float(b[k]) for k in ("open","high","low","close")}) for b in bars]
    for b in data:
        for k in ("open","high","low","close"):ticks(b[k])
    c=aggregate(data[i:i+timeframe],timeframe)[0]
    lo,hi=(c["low"],min(c["open"],c["close"])) if side==1 else (max(c["open"],c["close"]),c["high"])
    if lo>=hi:raise ValueError("Selected wick has no positive width")
    life=lifecycle(data,origin,i+timeframe,timeframe,side,lo,hi)
    ident=dict(candle_start=start.isoformat(),timeframe=timeframe,side=side,available_at=(start+timeframe*MIN).isoformat(),lower_ticks=ticks(lo),upper_ticks=ticks(hi))
    out=dict(format="fede_historical_reject_wick_geometry/v1",cut=cut.isoformat(),prefix_sha256=inv["payload"]["prefix_sha256"],
        zone=dict(ident,reference_id=digest(ident)),lifecycle=life,
        wick_boundary="engineering comparator: extreme to nearer body edge",
        source_reject_block_selected=None,source_mitigation_certified=None,
        distinct_from_breaker=True,source_model_certified=False,**FLAGS)
    return dict(out,review_sha256=digest(out))

def approach_fixture():
    q=fixture();p=inventory(bars=q["bars"],cut=q["cut"])["payload"];a=q["bars"][0]["timestamp"]
    ref=next(v for v in p["liquidity"] if v["timeframe"]==1 and v["width"]==1 and v["side"]==-1 and v["bar_start"]==(a+7*MIN).isoformat())
    e=q["extreme"]
    return dict(bars=q["bars"],cut=q["cut"],side=1,pivot_id=e["pivot_id"],zone_id=e["zone_id"],fvg_id=e["fvg_id"],liquidity_ids=[ref["reference_id"]])

def build_approach():
    q=approach_fixture();a=q["bars"][0]["timestamp"]
    return dict(section=449,source=approach_documentary(),synthetic_approach=approach_review(**q),
        synthetic_reject_wick=reject_wick_review(bars=q["bars"],cut=q["cut"],side=1,candle_start=a+7*MIN,timeframe=1),
        source_example=False,source_model_certified=False,**FLAGS)
