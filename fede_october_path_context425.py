"""October context: declared range and path geometry, not a source selector."""
from datetime import datetime,timedelta
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json,unicodedata
from collections import Counter
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_day17_19_execution_review import ticks
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_october_native_data414 import MONTHS,PUBLIC as COVERAGE,file_hash
from fede_2026_subminute_coverage import aggregate_complete
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_october_path_context_section425_2026-12-12.json"
CAP=ROOT/"reports/_source_caption_temp/section409/f95Gt3-iIvo.es-orig.vtt"
SHA="01e1286eca07f7b53c737837e0cd682ca62b06795ad68cca7bde55eb86c14a2c"
MIN=timedelta(minutes=1)

def documentary():
    raw=CAP.read_bytes()
    if sha256(raw).hexdigest()!=SHA:raise ValueError("Caption identity mismatch")
    c=cues(raw)
    def norm(s):return ''.join(x for x in unicodedata.normalize("NFD",s) if not unicodedata.combining(x))
    checks=[
       (290,325,("un minuto","obstaculo","soporte")),
       (515,542,("muchos high","obstaculo","tp","15 segundos")),
       (600,630,("5 minutos","4 horas","una hora","fibonacci","minimo","gigante")),
       (628,672,("estrategia numero tres","retroceso","todavia el mercado no alcanzo","15 segundos")),
       (1300,1368,("doll claro","tendencia clara","low protegido","obstaculo","riesgo variable"))]
    for a,b,terms in checks:
        if not all(t in norm(window(c,a,b)) for t in terms):raise ValueError("Missing source anchor "+str(a))
    return dict(video_id="f95Gt3-iIvo",caption_sha256=SHA,spans=[list(x[:2]) for x in checks],
       october_m3=dict(explicit_retracement_model_reference=True,unreached_fvg_destination=True,
          example_trigger_seconds=15,opposing_fvg_discussed_as_reason_to_avoid_farther_low=True,
          htf_context_examples_minutes=[60,240],fibonacci_favorable_context_mentioned=True,
          exact_fibonacci_range=None,exact_fibonacci_ratio=None,universal_trigger_seconds=None,
          august_m3_30s_example_unchanged=True),
       path=dict(liquidity_highs_distinguished_from_obstacles_in_example=True,
          one_minute_path_review_mentioned=True,fvg_support_mentioned=True,
          clear_dol_trend_manipulation_ifvg_protected_low_and_path_in_variable_risk_example=True,
          universal_obstacle_rule=None,automatic_risk_increase=False),
       audio_chart_adjudicated=False,source_model_certified=False)

def zone_relation(lo,hi,entry,target,side):
    near,far=sorted((side*(lo-entry),side*(hi-entry)))
    length=side*(target-entry)
    if far<0 or near>length:return None
    if near<=0<=far:return "contains_entry"
    if near==length:return "touches_target_at_near_edge"
    if near<length<=far:return "contains_target"
    return "strictly_between"

def compare(*,bars,cut,side,target,range_start,range_end,timeframes=(1,5,15,30,60,240)):
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit direction required")
    cut=clock(cut);a=clock(range_start);b=clock(range_end)
    out=inventory(bars=bars,cut=cut,timeframes=timeframes,widths=(1,))["payload"]
    start=clock(bars[0]["timestamp"])
    if not start<=a<=b<cut:raise ValueError("Range selection outside completed prefix")
    rows=[r for r in bars if a<=clock(r["timestamp"])<=b]
    if not rows:raise ValueError("Empty range")
    # Validate exact quarter-tick prices before any arithmetic.
    for r in bars:
        for k in ("open","high","low","close"):ticks(r[k])
    entry=ticks(bars[-1]["close"]);target=ticks(target)
    distance=side*(target-entry)
    if distance<=0:raise ValueError("Target must be ahead")
    lo=min(ticks(r["low"]) for r in rows);hi=max(ticks(r["high"]) for r in rows)
    if lo==hi:raise ValueError("Zero selected range")
    def ratio(px):return str(Fraction(px-lo,hi-lo))
    zones=[]
    for z in out["poi"]:
        l,h=ticks(z["lower"]),ticks(z["upper"])
        relation=zone_relation(l,h,entry,target,side)
        if relation is None:continue
        near,far=sorted((side*(l-entry),side*(h-entry)))
        state=dict(uncontacted=z["first_overlap_at"] is None,
            far_threshold_unobserved=z["first_far_threshold_at"] is None,
            far_wick_unobserved=z["first_wick_beyond_at"] is None,
            far_minute_close_unobserved=z["first_minute_close_beyond_at"] is None,
            far_native_close_unobserved=z["first_native_close_beyond_at"] is None)
        zones.append(dict(reference_id=z["reference_id"],tf=z["timeframe"],role="opposing" if z["side"]==-side else "same_direction",
            relation=relation,near_offset_ticks=near,far_offset_ticks=far,available_at=z["available_at"],state=state))
    levels=[]
    for z in out["liquidity"]:
        d=side*(ticks(z["price"])-entry)
        if z["side"]==side and 0<d<=distance:
            levels.append(dict(reference_id=z["reference_id"],tf=z["timeframe"],offset_ticks=d,
                at_target=d==distance,wick_breach_unobserved=z["first_wick_breach_at"] is None,
                native_close_breach_unobserved=z["first_native_close_breach_at"] is None))
    zones.sort(key=lambda z:(z["near_offset_ticks"],z["tf"],z["reference_id"]))
    levels.sort(key=lambda z:(z["offset_ticks"],z["tf"],z["reference_id"]))
    counts={}
    for k in ("uncontacted","far_threshold_unobserved","far_wick_unobserved","far_minute_close_unobserved","far_native_close_unobserved"):
        counts[k]=sum(z["role"]=="opposing" and z["relation"] in ("strictly_between","contains_entry") and z["state"][k] for z in zones)
    result=dict(format="fede_october_path_context/v1",cut=cut.isoformat(),prefix_sha256=out["prefix_sha256"],
       side=side,target_distance_ticks=distance,range=dict(start=a.isoformat(),last_bar=b.isoformat(),width_ticks=hi-lo,
           entry_fraction_from_low=ratio(entry),target_fraction_from_low=ratio(target),
           equilibrium_offset_from_entry_ticks=str(Fraction(lo+hi,2)-entry),
           source_range_selected=None,source_ratio_selected=None),
       coverage=[dict(tf=x["timeframe"],completed_bars=x["complete_bars"]) for x in out["configurations"]],
       zones=zones,liquidity_points=levels,opposing_before_target_counts=counts,
       opposing_zone_relations=dict(Counter(z["relation"] for z in zones if z["role"]=="opposing")),
       same_direction_zone_count=sum(z["role"]=="same_direction" for z in zones),
       liquidity_not_counted_as_opposing_fvg=True,overlapping_timeframes_not_independent=True,
       uncontacted_means_only_since_available_within_prefix=True,source_dol_selected=None,source_path_clear=None,
       source_fib_confirmed=False,provider_authenticated=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(result,review_sha256=digest(result))

def historical():
    import pandas as pd
    p=MONTHS/"cme.mnq.bars.10s.2026-10.parquet"
    cov=json.loads(COVERAGE.read_text(encoding="utf-8"))
    if file_hash(p)!=cov["source_files"][p.name]:raise ValueError("Archive identity mismatch")
    a=datetime.fromisoformat("2026-10-09T13:15:00+00:00");b=datetime.fromisoformat("2026-10-09T14:15:00+00:00")
    x=pd.read_parquet(p);x=x[(x.ts>=a)&(x.ts<b)]
    f,_=aggregate_complete(x,60)
    bars=[dict(timestamp=t.to_pydatetime(),**{k:float(v[k]) for k in ("open","high","low","close")}) for t,v in f.iterrows()]
    return bars,b

def build():
    d=documentary();bars,cut=historical()
    scenarios={}
    for side in (-1,1):
        for dist in (100,200,400):
            scenarios[str(side)+":"+str(dist)]=compare(bars=bars,cut=cut,side=side,
                target=bars[-1]["close"]+side*dist/4,range_start=bars[0]["timestamp"],range_end=bars[-1]["timestamp"])
    return dict(section=425,documentary=d,market_date="2026-10-09",market_provenance="complete_1m_derived_from_local_10s",
       scenarios=scenarios,scenario_distances_ticks=[100,200,400],not_source_trade_reproduction=True,
       raw_prices_published=False,source_model_certified=False,official_results_changed=False,execution_authorized=False)

if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    print(json.dumps({k:dict(counts=v["opposing_before_target_counts"],relations=v["opposing_zone_relations"],liquidity=len(v["liquidity_points"]),range=v["range"],same=v["same_direction_zone_count"]) for k,v in r["scenarios"].items()},indent=2))
