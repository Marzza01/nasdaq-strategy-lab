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
