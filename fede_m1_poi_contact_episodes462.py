"""M1 POI contact episodes on exact completed minute prefixes.
Retrospective coverage diagnostic; not a source eligibility or mitigation rule.
"""
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timedelta
import json
from fede_m1_source_acceptance429 import ROOT,DATA,CASES,at,dt,bind_sources,review_case
from fede_2026_asia_pm_candidates import load,contiguous,MIN
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_local_journal_backup import write_new
PUBLIC=ROOT/"reports/fede_m1_poi_contact_episodes_section462_2026-12-13.json"
FLAGS=dict(source_model_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)

def episodes(bars,z,origin,opening,cut):
    available=dt(z["available_at"]);lo=z["lower"];hi=z["upper"];side=z["side"]
    if not origin<=available<=cut or lo>=hi or side not in (-1,1):raise ValueError("Invalid zone")
    out=[];current=None;first_wick=None;first_close=None
    for i,b in enumerate(bars):
        a=origin+i*MIN;end=a+MIN
        if a<available:continue
        hit=b["low"]<=hi and b["high"]>=lo
        wick=b["low"]<lo if side==1 else b["high"]>hi
        close=b["close"]<lo if side==1 else b["close"]>hi
        if hit and current is None:
            current=dict(start_bar=a.isoformat(),first_contact_available_at=end.isoformat(),
                previous_strict_wick=first_wick,previous_strict_close=first_close,
                bars=0,first_wick_beyond_at=None,first_close_beyond_at=None,
                first_directional_close_outside_at=None,exit_bar_available_at=None)
            out.append(current)
        if hit:
            current["bars"]+=1
            if wick and current["first_wick_beyond_at"] is None:current["first_wick_beyond_at"]=end.isoformat()
            if close and current["first_close_beyond_at"] is None:current["first_close_beyond_at"]=end.isoformat()
            if (b["close"]>hi if side==1 else b["close"]<lo) and current["first_directional_close_outside_at"] is None:current["first_directional_close_outside_at"]=end.isoformat()
            current["last_contact_available_at"]=end.isoformat()
        elif current is not None:
            current["exit_bar_available_at"]=end.isoformat()
            current=None
        if wick and first_wick is None:first_wick=end.isoformat()
        if close and first_close is None:first_close=end.isoformat()
    for e in out:
        e["opening_relation"]="preopening_only" if dt(e["last_contact_available_at"])<=opening else "carried_through_open" if dt(e["start_bar"])<opening else "new_at_or_after_open"
        e["open_at_cut"]=e["exit_bar_available_at"] is None
    return out

def compare_case(bars,day):
    spec=CASES[day];origin=at(day-1,18,0);opening=at(day,9,30);cut=at(day,9,spec["cut"])
    old=review_case(bars,day)
    inv=inventory(bars=bars,cut=cut)["payload"]
    if inv["prefix_sha256"]!=old["prefix_sha256"]:raise ValueError("Prefix mismatch")
    old_ids={v["id"] for v in old["parent_poi_candidates"]}
    sweeps=sorted({x["first_penetration"] for x in old["opening_high_reference_groups"]})
    rows=[]
    for z in inv["poi"]:
        if z["side"]!=-1 or z["timeframe"]<5 or dt(z["available_at"])>opening:continue
        es=episodes(bars,z,origin,opening,cut)
        if es and es[0]["first_contact_available_at"]!=z["first_overlap_at"]:raise ValueError("First contact mismatch")
        visits=[e for e in es if e["opening_relation"]!="preopening_only"]
        if not visits:continue
        for e in visits:
            first=dt(e["first_contact_available_at"])
            e["sweeps_before_contact"]=[v for v in sweeps if dt(v)<first]
            e["sweeps_same_completed_minute"]=[v for v in sweeps if dt(v)==first]
            e["contact_before_trigger"]=first<cut
        rows.append(dict(id=z["reference_id"],tf=z["timeframe"],formation=z["bar_start"],
            first_contact=z["first_overlap_at"],old_first_contact_candidate=z["reference_id"] in old_ids,
            preopening_episode_count=sum(e["opening_relation"]=="preopening_only" for e in es),
            opening_episodes=visits,first_wick_beyond=z["first_wick_beyond_at"],first_close_beyond=z["first_minute_close_beyond_at"]))
    if not old_ids.issubset({r["id"] for r in rows}):raise ValueError("Existing candidate lost")
    additional=[r for r in rows if not r["old_first_contact_candidate"]]
    return dict(day=day,prefix_sha256=inv["prefix_sha256"],old_first_contact_count=len(old_ids),
        any_opening_contact_count=len(rows),additional_visited_zones=len(additional),
        additional_new_episode_zones=sum(any(e["opening_relation"]=="new_at_or_after_open" for e in r["opening_episodes"]) for r in additional),
        additional_intact_close_zones=sum(r["first_close_beyond"] is None for r in additional),
        rows=rows,source_selected=None,first_contact_is_not_reaction=True,episode_is_completed_bar_overlap_not_intrabar_order=True,**FLAGS)

def build():
    visual,_,_=bind_sources()
    raw=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    c=cues(raw)
    if not all(t in window(c,594,645) for t in ("manipulaci","reaccione a un punto de","fair value gap")):raise ValueError("Source anchor mismatch")
    result={}
    for sym in ("NQ","MNQ"):
        p=DATA.with_name(sym+"_1m_sample.csv")
        if sha256(p.read_bytes()).hexdigest()!=visual["cases"]["aug20_ifvg"]["feeds"][sym]["input_sha256"]:raise ValueError("Archive mismatch")
        data=load(p);result[sym]={}
        for day,s in CASES.items():
            a=at(day-1,18,0);b=at(day,9,s["cut"]);bars=contiguous(data,a,(b-a)//MIN)
            if bars is None:raise ValueError("Missing prefix")
            result[sym][str(day)]=compare_case(bars,day)
    return dict(section=462,source_video_id="IzV6U0RjU7k",caption_sha256=sha256(raw).hexdigest(),source_spans=[[594,645],[975,1000],[1160,1191]],
        source_requires_reaction_context=True,source_revisit_eligibility=None,results=result,
        correlated_feeds_not_independent=True,exposed_examples_only=True,old_policy_unchanged=True,**FLAGS)

if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    print("COUNTS",[(s,d,v["old_first_contact_count"],v["any_opening_contact_count"],v["additional_new_episode_zones"],v["additional_intact_close_zones"]) for s,ds in r["results"].items() for d,v in ds.items()],"SHA",digest(r),flush=True)
