"""Historical AMD geometry: explicit range, sweep, recovery, and optional IFVG.
No automatic phase selection, inferred institutional intent, or 2026 eligibility gate.
"""
from pathlib import Path
from hashlib import sha256
from datetime import datetime,date,timedelta,timezone
import json,unicodedata
from fede_structure_liquidity_poi_tool import clock,inventory
from fede_day17_19_execution_review import ticks
from fede_ifvg_version_scope import cues,window
from fede_2026_bound_context_review import digest
from fede_historical_quarters442 import schedule,compare as quarters
from fede_shared_session_bar_extension440 import SOURCE,SHA as ARCHIVE_SHA
from fede_october_native_data414 import file_hash,coverage
from fede_2026_subminute_coverage import aggregate_complete
from fede_local_journal_backup import write_new

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_historical_amd_section443_2026-12-12.json"
MIN=timedelta(minutes=1)
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
SOURCES=(
 ("XBi6gnThEB0.es.vtt","8326559de62bbed430f562f71c63b4e0973b2f3d9574a08384fe4130ffb054e8",400,465,("tendencia lateral","generando liquidez para ambos lados","acumulacion manipulacion y distribucion","no queremos operar","alguno de los dos lados")),
 ("wlsa-_ef7vI.es-orig.vtt","52d99a7d3b79bcfe2060cf645bfd2494e5dc73e9ff5582f90daf0746664cf165",115,178,("patron de amd","tendencia que es lateral","liquidez externa con liquidez interna")),
 ("gDNUxyVEpdY.es.vtt","f935e4cb78d16771153c5623d07407b541c404f863afb1df8eab097b74fd03d8",795,850,("quiebre estructura","manipulacion y una distribucion","15 minutos","4 horas")),
 ("r9pRDYLd-rY.es.vtt","659754664472d3b84976764a10d6c563608a44874357e4b160348dfe93da8582",1150,1190,("equilibrium","acumulacion","manipulacion y tuvimos un ifg","distribucion")),
)
def norm(s):
    return "".join(x for x in unicodedata.normalize("NFD",s.lower()) if not unicodedata.combining(x))
def documentary():
    anchors=[]
    for n,h,a,b,terms in SOURCES:
        raw=(ROOT/"reports/_source_caption_temp"/n).read_bytes()
        if sha256(raw).hexdigest()!=h:raise ValueError("Source identity mismatch")
        if not all(t in norm(window(cues(raw),a,b)) for t in terms):raise ValueError("Source span mismatch "+n)
        anchors.append(dict(video_id=n.split(".")[0],caption_sha256=h,span=[a,b]))
    return dict(anchors=anchors,range_description="lateral price action with liquidity on both sides",
        sequence=["accumulation","manipulation","distribution"],avoid_accumulation_context=True,
        historical_turtle_soup_relationship="external and internal liquidity",
        historical_example_confluences=["higher timeframe trend","equilibrium","IFVG"],
        exact_range_selector=None,exact_sweep_acceptance=None,exact_distribution_threshold=None,
        required_ifvg_in_every_amd=None,current_2026_rule_certified=False,
        q_and_a_15m_po3_speaker_attribution_unresolved=True,source_model_certified=False,**FLAGS)

def compare(*,bars,cut,range_start,range_end,side,trigger_reference_id=None):
    cut=clock(cut);a=clock(range_start);b=clock(range_end)
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit direction hypothesis required")
    if not 1<=len(bars)<=1440 or not a<b<cut:raise ValueError("Bounded closed range and later cutoff required")
    origin=clock(bars[0]["timestamp"])
    if not origin<=a or origin+len(bars)*MIN!=cut:raise ValueError("Exact completed minute prefix required")
    inv=inventory(bars=bars,cut=cut,timeframes=(1,),widths=(1,))["payload"]
    rows=[]
    for i,r in enumerate(bars):
        t=clock(r["timestamp"])
        if t!=origin+i*MIN:raise ValueError("Continuous minute prefix required")
        v=dict(t=t,**{k:ticks(r[k]) for k in ("open","high","low","close")})
        if not 0<v["low"]<=min(v["open"],v["close"])<=max(v["open"],v["close"])<=v["high"]:raise ValueError("Invalid OHLC")
        rows.append(v)
    rg=[r for r in rows if a<=r["t"]<b];after=[r for r in rows if r["t"]>=b]
    hi=max(r["high"] for r in rg);lo=min(r["low"] for r in rg)
    def at(r):return (r["t"]+MIN).isoformat()
    def first(seq,fn):return next((at(r) for r in seq if fn(r)),None)
    edge=lo if side==1 else hi;opposite=hi if side==1 else lo
    extreme="low" if side==1 else "high";far="high" if side==1 else "low"
    swept=next((r for r in after if side*(r[extreme]-edge)<0),None)
    post=[] if swept is None else [r for r in after if r["t"]>=swept["t"]]
    reclaim=first(post,lambda r:side*(r["close"]-edge)>0)
    later=[] if reclaim is None else [r for r in post if at(r)>reclaim]
    obs=dict(first_strict_sweep=None if swept is None else at(swept),
        first_equal_touch=first(after,lambda r:r[extreme]==edge),
        first_exterior_close=first(after,lambda r:side*(r["close"]-edge)<0),
        first_strict_reclaim=reclaim,
        opposite_wick_after_reclaim=first(later,lambda r:side*(r[far]-opposite)>0),
        opposite_close_after_reclaim=first(later,lambda r:side*(r["close"]-opposite)>0),
        opposite_wick_before_or_at_sweep=first([r for r in after if swept is None or r["t"]<=swept["t"]],lambda r:side*(r[far]-opposite)>0),
        same_completed_minute_sweep_reclaim=swept is not None and reclaim==at(swept),
        distribution_geometry_not_phase_certification=True)
    selected=None
    if trigger_reference_id is not None:
        matches=[z for z in inv["poi"] if z["reference_id"]==trigger_reference_id]
        if len(matches)!=1 or matches[0]["side"]!=-side:raise ValueError("Explicit opposing IFVG reference required")
        z=matches[0];w=z["first_wick_beyond_at"];c=z["first_minute_close_beyond_at"]
        def rel(t,ref):return "unobserved" if t is None or ref is None else "before" if t<ref else "after" if t>ref else "same_completed_minute"
        selected=dict(reference_id=z["reference_id"],available_at=z["available_at"],first_wick=w,first_close=c,
            close_vs_sweep=rel(c,obs["first_strict_sweep"]),close_vs_reclaim=rel(c,reclaim),source_selected=False)
    out=dict(format="fede_historical_amd_context/v1",cut=cut.isoformat(),side_hypothesis=side,
        range=dict(start=a.isoformat(),end=b.isoformat(),count=len(rg),width_ticks=hi-lo,
            net_change_ticks=rg[-1]["close"]-rg[0]["open"],selection="explicit reviewer range; not inferred accumulation"),
        prefix_sha256=inv["prefix_sha256"],observations=obs,selected_ifvg=selected,
        phase_selected=None,source_range_certified=False,intrabar_order_resolved=False,
        source_model_certified=False,provider_authenticated=False,**FLAGS)
    return dict(out,review_sha256=digest(out))

def build():
    import pandas as pd
    d=date(2026,11,10);w=schedule(d)["NY_AM"];a=w[0];b=w[2]+75*MIN
    if file_hash(SOURCE)!=ARCHIVE_SHA:raise ValueError("Market archive changed")
    x=pd.read_parquet(SOURCE);x=x[(x.ts>=a)&(x.ts<b)]
    f,partial=aggregate_complete(x,60)
    if partial or not coverage(f,pd.Timestamp(a),pd.Timestamp(b),60)["complete"]:raise ValueError("Incomplete example")
    rows=[dict(timestamp=t.to_pydatetime(),**{k:float(v[k]) for k in ("open","high","low","close")}) for t,v in f.iterrows()]
    q=quarters(bars=rows,cut=b,day=d)
    # Both directions are assessed against Q1, not selected from future results.
    reviews=[compare(bars=rows,cut=b,range_start=a,range_end=w[1],side=s) for s in (-1,1)]
    return dict(section=443,documentary=documentary(),archive_sha256=ARCHIVE_SHA,quarter_review_sha256=q["review_sha256"],
        example="Q1 explicit engineering range; both side hypotheses; not source trade",
        observations=reviews,minutes=len(rows),prior_archive_exposed=True,raw_prices_published=False,
        source_model_certified=False,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    print("AMD",[(v["side_hypothesis"],v["observations"]) for v in r["observations"]],"SHA",digest(r),flush=True)
