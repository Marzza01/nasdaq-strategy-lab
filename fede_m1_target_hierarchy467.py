"""Compare target hierarchy on the illustrated Aug17 case, never select a policy."""
from collections import defaultdict
from hashlib import sha256
import json
from fede_m1_source_acceptance429 import ROOT,DATA,at,dt,bind_sources,load,contiguous,MIN,CAP
from fede_structure_liquidity_poi_tool import inventory
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_local_journal_backup import write_new
PUBLIC=ROOT/"reports/fede_m1_target_hierarchy_section467_2026-12-13.json"
FLAGS=dict(source_model_certified=False,source_target_rule_confirmed=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)

def compare(bars,origin,cut,reference,side=-1):
    inv=inventory(bars=bars,cut=cut)["payload"]
    if dt(inv["origin"])!=origin:raise ValueError("Exact origin required")
    if type(side) is not int or side not in (-1,1):raise ValueError("Invalid direction")
    target=[r for r in inv["liquidity"] if r["side"]==side and r["timeframe"]==1 and dt(r["bar_start"])==reference]
    if not target or len({r["price"] for r in target})!=1:raise ValueError("Illustrated target absent")
    close=bars[-1]["close"];target_ticks=round(side*(target[0]["price"]-close)*4)
    groups=defaultdict(list)
    for r in inv["liquidity"]:
        if r["side"]!=side or side*(r["price"]-close)<=0:continue
        i=(dt(r["available_at"])-origin)//MIN
        if any(side*(b["high" if side==1 else "low"]-r["price"])>=0 for b in bars[i:]):continue
        d=round(side*(r["price"]-close)*4)
        groups[d].append(r)
    if target_ticks not in groups or not any(r["reference_id"]==t["reference_id"] for r in groups[target_ticks] for t in target):raise ValueError("Target threshold already observed")
    rows=[]
    for d,refs in sorted(groups.items()):
        rows.append(dict(distance_ticks=d,timeframes=sorted({r["timeframe"] for r in refs}),
            configurations=[list(x) for x in sorted({(r["timeframe"],r["width"]) for r in refs})],
            references=len(refs),illustrated_comparator=d==target_ticks))
    alternatives={}
    for tf in (1,5,15,30,60,240):
        for width in (1,2):
            a=[x for x in rows if any(t>=tf and w==width for t,w in x["configurations"])]
            alternatives[f"min_tf_{tf}_width_{width}"]=dict(count=len(a),nearest_distance_ticks=a[0]["distance_ticks"] if a else None,
                matches_illustrated=bool(a and a[0]["distance_ticks"]==target_ticks))
    return dict(prefix_sha256=inv["prefix_sha256"],cut=cut.isoformat(),minutes=len(bars),target_distance_ticks=target_ticks,
        target_rank=next(i+1 for i,x in enumerate(rows) if x["illustrated_comparator"]),levels=rows,alternatives=alternatives,
        source_selected=None,scope="completed prefix threshold-unobserved since pivot confirmation",**FLAGS)
def build():
    visual,_,_=bind_sources()
    raw=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    if sha256(raw).hexdigest()!=CAP:raise ValueError("Source identity mismatch")
    c=cues(raw)
    for a,b,terms in ((1070,1120,("primer m","no es mi tp","mover")),(1145,1191,("punto de inter","nico fair value gap","invalidando"))):
        if not all(t in window(c,a,b).lower() for t in terms):raise ValueError("Source anchor mismatch")
    results={}
    for sym in ("NQ","MNQ"):
        path=DATA.with_name(sym+"_1m_sample.csv")
        if sha256(path.read_bytes()).hexdigest()!=visual["cases"]["aug20_ifvg"]["feeds"][sym]["input_sha256"]:raise ValueError("Archive identity mismatch")
        data=load(path);results[sym]={}
        for label,origin in (("session18",at(16,18,0)),("0730",at(17,7,30))):
            for minute in (31,33):
                cut=at(17,9,minute);bars=contiguous(data,origin,(cut-origin)//MIN)
                if bars is None:raise ValueError("Missing prefix")
                results[sym][label+"_"+str(minute)]=compare(bars,origin,cut,at(17,8,49))
    return dict(section=467,source_video_id="IzV6U0RjU7k",source_spans=[[1070,1120],[1145,1191]],caption_sha256=CAP,
        one_source_case=True,correlated_feeds_not_independent=True,source_contextual_intermediate_distinct=True,
        source_intermediate_exact_selector=None,source_timeframe_priority=None,results=results,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    print("COUNTS",[(s,k,v["target_rank"],v["target_distance_ticks"],[a for a,x in v["alternatives"].items() if x["matches_illustrated"]]) for s,rs in r["results"].items() for k,v in rs.items()],"SHA",digest(r),flush=True)
