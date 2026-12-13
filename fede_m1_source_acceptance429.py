"""Regression acceptance cases for the two August M1 illustrations, using 1m archive only.
Case-specific geometric evidence; never original feed authentication or a trade classifier.
"""
from datetime import datetime
from pathlib import Path
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,MIN
from fede_2026_source_schedule import NY
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_m1_liquidity_source_boundary import observe
from fede_2026_bound_context_review import digest
from fede_m1_visual_zone_match402 import PUBLIC as VISUAL
from fede_m1_path_discrimination403 import PUBLIC as PATH
from fede_m1_source_framework407 import load_verified
from fede_ifvg_version_scope import cues,window
from fede_local_journal_backup import write_new

PUBLIC=ROOT/"reports/fede_m1_source_acceptance_section429_2026-12-12.json"
CAP="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"
FRAMES={"section388/frame_1184.jpg":"96cc933fa6ce8cda9f35bfc981f1895857ccc25106de5a39264f57a6bb07ef19",
        "section390/example_993.jpg":"be880386c93338c39cfd4323bf87d808a7f8984a6a1f125288aa0193acdaecc4"}
CASES={17:dict(cut=33,gap=31,poi=(30,8,30),target=(8,49),highs_narrated=2),
       20:dict(cut=41,gap=36,poi=None,target=None,highs_narrated=1)}
def at(d,h,m):return clock(datetime(2026,8,d,h,m,tzinfo=NY))
def dt(x):return None if x is None else datetime.fromisoformat(x)
def bind_sources():
    raw=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    if sha256(raw).hexdigest()!=CAP:raise ValueError("Caption identity mismatch")
    c=cues(raw)
    for a,b,terms in [(975,1000,("manipula un","variable uno","objetivo")),(1160,1191,("este otro m","nico fair value gap","apenas cierra"))]:
        if not all(t in window(c,a,b) for t in terms):raise ValueError("Source passage mismatch")
    for name,h in FRAMES.items():
        if sha256((ROOT/"reports/_source_video_temp"/name).read_bytes()).hexdigest()!=h:raise ValueError("Source frame mismatch")
    v=json.loads(VISUAL.read_text(encoding="utf-8"));p=json.loads(PATH.read_text(encoding="utf-8"))
    if digest(v)!="33ce2ee5fec2759c3aeef68ccf5d8ac6e1f519a8582971e964bde8176eb12cac" or digest(p)!="5d4ec4cf69d0badae5794b778b4dbabf3ed082520d37730f366223b1397e11ff":
        raise ValueError("Prior case evidence changed")
    framework=load_verified()
    return v,p,framework

def review_case(bars,day):
    spec=CASES[day];origin=at(day-1,18,0);opening=at(day,9,30);cut=at(day,9,spec["cut"])
    if not bars or clock(bars[0]["timestamp"])!=origin:raise ValueError("Exact case origin required")
    inv=inventory(bars=bars,cut=cut)["payload"]
    # Reference prices kept private; group duplicate widths and TFs sharing the same price.
    levels={}
    for r in inv["liquidity"]:
        t=dt(r["penetration_at"])
        if r["side"]!=1 or t is None or not opening<t<=cut or dt(r["available_at"])>opening:continue
        # A causal first penetration must intersect the level, not only jump beyond it.
        available=(dt(r["available_at"])-origin)//MIN
        result=observe(bars,price=r["price"],side=1,available=available,tf=1)
        f=result["first_penetration"]
        if f is None or origin+f["end"]*MIN!=t:continue
        key=r["price"]
        z=levels.setdefault(key,dict(first_penetration=t.isoformat(),state=f["state"],references=[],
            reclaim_at=None if result["later_strict_inside_close_end"] is None else (origin+result["later_strict_inside_close_end"]*MIN).isoformat()))
        z["references"].append(dict(id=r["reference_id"],tf=r["timeframe"],width=r["width"],bar=r["bar_start"],available=r["available_at"]))
    highs=list(levels.values())
    pois=[]
    for z in inv["poi"]:
        if z["side"]!=-1 or z["timeframe"]<5 or dt(z["available_at"])>opening:continue
        t=dt(z["first_overlap_at"])
        if t is None or not opening<t<=cut:continue
        pois.append(dict(id=z["reference_id"],tf=z["timeframe"],formation=z["bar_start"],available=z["available_at"],
            contact=z["first_overlap_at"],wick=z["first_wick_beyond_at"],close=z["first_minute_close_beyond_at"],
            strict_close_intact=z["first_minute_close_beyond_at"] is None,wick_intact=z["first_wick_beyond_at"] is None,
            contact_before_trigger=t<cut))
    gaps=[z for z in inv["poi"] if z["side"]==1 and z["timeframe"]==1 and dt(z["first_minute_close_beyond_at"])==cut]
    selected=[z for z in gaps if dt(z["bar_start"])==at(day,9,spec["gap"])]
    if len(selected)!=1:raise ValueError("Conditional illustrated gap absent")
    g=selected[0];poi=None;target=None
    if spec["poi"]:
        tf,h,m=spec["poi"];matches=[z for z in pois if z["tf"]==tf and dt(z["formation"])==at(day,h,m)]
        if len(matches)!=1:raise ValueError("Illustrated POI comparator absent")
        poi=matches[0]
    if spec["target"]:
        h,m=spec["target"]
        matches=[r for r in inv["liquidity"] if r["side"]==-1 and r["timeframe"]==1 and dt(r["bar_start"])==at(day,h,m)]
        if not matches or any(r["first_wick_breach_at"] is not None for r in matches):raise ValueError("Illustrated target comparator absent or breached")
        target=dict(bar=matches[0]["bar_start"],refs=[r["reference_id"] for r in matches],distance_ticks=round((bars[-1]["close"]-matches[0]["price"])*4),
            strict_breach_unobserved=True,exact_touch_unobserved=not any(b["low"]<=matches[0]["price"] for b in bars[(min(dt(r["available_at"]) for r in matches)-origin)//MIN:]))
    gap=dict(id=g["reference_id"],formation=g["bar_start"],available=g["available_at"],
        first_wick=g["first_wick_beyond_at"],first_close=g["first_minute_close_beyond_at"])
    # Preserve the distinction between penetration, failure/recovery, and POI contact.
    prior=[h for h in highs if dt(h["first_penetration"])<cut]
    seq=None if poi is None else dict(penetration_before_or_same_contact=sum(dt(h["first_penetration"])<=dt(poi["contact"]) for h in prior),
         contact_before_gap_available=dt(poi["contact"])<dt(gap["available"]),
         gap_available_before_close=dt(gap["available"])<cut,
         close_below_poi=bars[-1]["close"]<next(z["lower"] for z in inv["poi"] if z["reference_id"]==poi["id"]),
         intrabar_order_certified=False)
    out=dict(day=day,cut=cut.isoformat(),prefix_sha256=inv["prefix_sha256"],minutes=len(bars),highs_narrated=spec["highs_narrated"],
       opening_high_price_groups=len(highs),opening_high_reference_groups=highs,prior_high_groups=len(prior),
       parent_poi_candidates=pois,strict_close_intact_parent_count=sum(z["strict_close_intact"] for z in pois),
       wick_intact_parent_count=sum(z["wick_intact"] for z in pois),current_strict_close_gap_count=len(gaps),
       current_strict_close_gap_formations=[z["bar_start"] for z in gaps],conditional_gap=gap,
       visually_supported_parent_comparator=poi,illustrated_target_comparator=target,conditional_sequence=seq,
       source_conditions=dict(opening_manipulation="geometry_observed_not_source_selection",
          liquidity_selection="unresolved_exact_reference",poi_reaction="conditional_visual_match" if poi else "unresolved_parent",
          ifvg_invalidation="conditional_gap_reproduced",path_clarity="conditional_path_not_universal",
          target_selection="conditional_reference" if target else "unresolved_exact_target",htf_context_reviewed="unresolved_source_hierarchy"),
       source_original_30s_available=False,source_feed_authenticated=False,source_model_certified=False,
       source_trade_reproduced=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,case_sha256=digest(out))

def build():
    v,p,framework=bind_sources()
    results={}
    for sym in ("NQ","MNQ"):
        path=DATA.with_name(sym+"_1m_sample.csv")
        if sha256(path.read_bytes()).hexdigest()!=v["cases"]["aug20_ifvg"]["feeds"][sym]["input_sha256"]:raise ValueError("Archive identity mismatch")
        data=load(path);results[sym]={}
        for day,s in CASES.items():
            a=at(day-1,18,0);b=at(day,9,s["cut"]);bars=contiguous(data,a,(b-a)//MIN)
            if bars is None:raise ValueError("Missing source example archive")
            r=review_case(bars,day)
            for members in p["consistent_member_identities"][sym][str(day)].values():
                if len(members)!=1 or dt(members[0])!=dt(r["conditional_gap"]["formation"]):raise ValueError("Path comparison identity differs")
            results[sym][str(day)]=r
    return dict(section=429,source_video_id="IzV6U0RjU7k",caption_sha256=CAP,frame_sha256=FRAMES,
        parent_visual_sha256=digest(v),parent_path_sha256=digest(p),source_framework_sha256=digest(framework),
        results=results,distinct_source_cases=2,correlated_feeds_not_independent=True,
        scope="source-case regression, not universal decision or independent performance validation",
        source_selector_certified=False,source_model_certified=False,official_results_changed=False,execution_authorized=False)
if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    for sym,days in r["results"].items():
        for day,x in days.items():print(sym,day,"high groups",x["opening_high_price_groups"],"POI",len(x["parent_poi_candidates"]),x["strict_close_intact_parent_count"],x["wick_intact_parent_count"],"gaps",x["current_strict_close_gap_count"],"seq",x["conditional_sequence"],"target",x["illustrated_target_comparator"])
    print("SHA",digest(r))
