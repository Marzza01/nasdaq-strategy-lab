"""August M2 intermediate vs final reference: causal frozen-level reach, not fills."""
from collections import defaultdict
from datetime import datetime,timedelta
from hashlib import sha256
import json
from fede_m2_sequence416 import case,review as sequence
from fede_august_management_market453 import source as august
from fede_october_management411 import source as october
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_2026_bound_context_review import digest
from fede_local_journal_backup import write_new
from fede_2026_asia_pm_candidates import ROOT
MIN=timedelta(minutes=1)
PUBLIC=ROOT/"reports/fede_m2_intermediate_hierarchy_section469_2026-12-13.json"
FLAGS=dict(source_model_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def compare(*,bars,cut,side,selection,context,extended):
    q=dict(bars=bars,cut=cut,side=side,selection=selection,context=context)
    r=sequence(**q)
    cut=clock(cut);origin=clock(bars[0]["timestamp"])
    if len(extended)<len(bars) or extended[:len(bars)]!=bars:raise ValueError("Extended prefix mismatch")
    if any(clock(b["timestamp"])!=origin+i*MIN for i,b in enumerate(extended)):raise ValueError("Noncontiguous extension")
    inv=inventory(bars=bars,cut=cut)["payload"]
    later_cut=origin+len(extended)*MIN
    later_hash=inventory(bars=extended,cut=later_cut,timeframes=(1,),widths=(1,))["payload"]["prefix_sha256"]
    refs={z["reference_id"]:z for z in inv["liquidity"]}
    mid=refs[r["objectives"]["intermediate_reference_id"]];fin=refs[r["objectives"]["final_reference_id"]]
    close=bars[-1]["close"]
    if not 0<side*(mid["price"]-close)<side*(fin["price"]-close):raise ValueError("Objective order mismatch")
    field="high" if side==1 else "low"
    def reach(px,start,end):
        for i in range(start,end):
            b=extended[i]
            if side*(b[field]-px)>=0:return (origin+(i+1)*MIN).isoformat()
        return None
    groups=defaultdict(list)
    for z in inv["liquidity"]:
        if z["side"]!=side or not 0<side*(z["price"]-close)<=side*(fin["price"]-close):continue
        j=(datetime.fromisoformat(z["available_at"])-origin)//MIN
        if reach(z["price"],j,len(bars)) is not None:continue
        groups[round(side*(z["price"]-close)*4)].append(z)
    rows=[]
    for d,zs in sorted(groups.items()):
        px=close+side*d/4
        rows.append(dict(distance_ticks=d,configurations=[list(v) for v in sorted({(z["timeframe"],z["width"]) for z in zs})],
            intermediate=any(z["reference_id"]==mid["reference_id"] for z in zs),final=any(z["reference_id"]==fin["reference_id"] for z in zs),
            first_post_cut_threshold_at=reach(px,len(bars),len(extended))))
    middle=[x for x in rows if x["intermediate"]];final=[x for x in rows if x["final"]]
    if len(middle)!=1 or len(final)!=1:raise ValueError("Declared objective already reached or absent")
    m,f=middle[0],final[0]
    alternatives={}
    for tf in (1,5,15,30):
        for w in (1,2):
            xs=[x for x in rows if not x["final"] and any(t>=tf and k==w for t,k in x["configurations"])]
            nearest=xs[0] if xs else None
            alternatives[f"min_tf_{tf}_width_{w}"]=dict(distance_ticks=nearest["distance_ticks"] if nearest else None,
                matches_declared_intermediate=bool(nearest and nearest["intermediate"]))
    out=dict(sequence_sha256=r["review_sha256"],prefix_sha256=inv["prefix_sha256"],extended_prefix_sha256=later_hash,
        cut=cut.isoformat(),extended_cut=later_cut.isoformat(),levels=rows,intermediate_distance_ticks=m["distance_ticks"],
        final_distance_ticks=f["distance_ticks"],intermediate_is_nearest_nonfinal=rows[0]["intermediate"],
        intermediate_first_post_cut_threshold=m["first_post_cut_threshold_at"],final_first_post_cut_threshold=f["first_post_cut_threshold_at"],
        alternatives=alternatives,source_intermediate_selector=None,actual_amendment=None,actual_fill=None,
        frozen_reference_catalog=True,threshold_is_not_fill=True,break_even_authorized=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def build():
    a=august();o=october()
    return dict(section=469,august_source=a,october_source=dict(video_id=o["video_id"],caption_sha256=o["caption_sha256"],spans=o["spans"],breakeven=o["observations"]["breakeven"]),
        cases={s:compare(**case(s),extended=case(s,170)["bars"]) for s in ("NQ","MNQ")},
        source_versions_distinct=True,exposed_case_only=True,correlated_feeds_not_independent=True,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    print("SUMMARY",[(s,x["intermediate_distance_ticks"],x["final_distance_ticks"],len(x["levels"]),x["intermediate_first_post_cut_threshold"],x["final_first_post_cut_threshold"]) for s,x in r["cases"].items()],"SHA",digest(r),flush=True)
