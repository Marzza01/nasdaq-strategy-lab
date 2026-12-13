"""M1 reaction/mitigation chronology; separate native and minute closes.
Descriptive only, no source reaction threshold or eligibility promotion.
"""
import json
from hashlib import sha256
from collections import Counter
from fede_m1_poi_contact_episodes462 import PUBLIC as PARENT,ROOT,DATA,CASES,at,dt,bind_sources
from fede_2026_asia_pm_candidates import load,contiguous,MIN
from fede_structure_liquidity_poi_tool import inventory
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_local_journal_backup import write_new
PUBLIC=ROOT/"reports/fede_m1_poi_reaction_clock_section463_2026-12-13.json"
PARENT_SHA="67e464b17dd1b112bfb6801b34f9917e91d06455d538f623b2a27ed58f34957b"
FLAGS=dict(source_model_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def relation(a,b):
    if a is None or b is None:return "unobserved"
    a,b=dt(a),dt(b)
    return "before" if a<b else "after" if a>b else "same_completed_minute"
def lifecycle_at(z,when):
    # Do not attribute a later observed threshold to an earlier decision.
    if when is None:return None
    fields=("first_far_threshold_at","first_wick_beyond_at","first_minute_close_beyond_at","first_native_close_beyond_at")
    return {f:relation(z[f],when) if z[f] is not None and dt(z[f])<=dt(when) else "not_observed_by_cut" for f in fields}
def episode(z,e,gap,cut):
    contact=e["first_contact_available_at"];reaction=e["first_directional_close_outside_at"]
    if dt(contact)>dt(cut) or (reaction is not None and not dt(contact)<=dt(reaction)<=dt(cut)):raise ValueError("Episode chronology mismatch")
    return dict(contact=contact,reaction_close=reaction,contact_vs_gap_available=relation(contact,gap["available_at"]),
        reaction_vs_gap_available=relation(reaction,gap["available_at"]),reaction_vs_inversion=relation(reaction,cut),
        lifecycle_at_contact=lifecycle_at(z,contact),lifecycle_at_reaction=lifecycle_at(z,reaction),lifecycle_at_inversion=lifecycle_at(z,cut),
        contact_and_reaction_same_minute=reaction is not None and dt(contact)==dt(reaction),
        source_reaction_certified=False)
def build():
    p=json.loads(PARENT.read_text(encoding="utf-8"))
    if digest(p)!=PARENT_SHA:raise ValueError("Parent report mismatch")
    v,_,_=bind_sources()
    raw=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    if sha256(raw).hexdigest()!=p["caption_sha256"]:raise ValueError("Caption mismatch")
    c=cues(raw)
    if not all(t in window(c,620,640) for t in ("reaccione a un punto de","fair value gap")) or not all(t in window(c,1145,1191) for t in ("nico fair value gap","apenas cierra")):raise ValueError("Source anchor mismatch")
    results={}
    for sym,days in p["results"].items():
        path=DATA.with_name(sym+"_1m_sample.csv")
        if sha256(path.read_bytes()).hexdigest()!=v["cases"]["aug20_ifvg"]["feeds"][sym]["input_sha256"]:raise ValueError("Archive mismatch")
        data=load(path);results[sym]={}
        for ds,r in days.items():
            day=int(ds);s=CASES[day];a=at(day-1,18,0);b=at(day,9,s["cut"])
            bars=contiguous(data,a,(b-a)//MIN);inv=inventory(bars=bars,cut=b)["payload"]
            if inv["prefix_sha256"]!=r["prefix_sha256"]:raise ValueError("Prefix mismatch")
            zs={z["reference_id"]:z for z in inv["poi"]}
            candidates=[z for z in zs.values() if z["timeframe"]==1 and z["side"]==1 and dt(z["bar_start"])==at(day,9,s["gap"]) and dt(z["first_minute_close_beyond_at"])==b]
            if len(candidates)!=1:raise ValueError("Gap identity mismatch")
            g=candidates[0];rows=[]
            for x in r["rows"]:
                z=zs[x["id"]]
                es=[episode(z,e,g,b.isoformat()) for e in x["opening_episodes"]]
                rows.append(dict(id=x["id"],tf=x["tf"],formation=x["formation"],old_first_contact_candidate=x["old_first_contact_candidate"],
                    episodes=es,minute_close_beyond_by_cut=z["first_minute_close_beyond_at"] is not None,
                    native_close_beyond_by_cut=z["first_native_close_beyond_at"] is not None,
                    far_threshold_by_cut=z["first_far_threshold_at"] is not None))
            intact=[x for x in rows if not x["minute_close_beyond_by_cut"]]
            counts=Counter(e["reaction_vs_gap_available"] for x in intact for e in x["episodes"])
            results[sym][ds]=dict(prefix_sha256=r["prefix_sha256"],gap_id=g["reference_id"],gap_available=g["available_at"],inversion=b.isoformat(),
                visited_zones=len(rows),minute_close_intact_zones=len(intact),
                native_close_intact_zones=sum(not x["native_close_beyond_by_cut"] for x in rows),
                intact_minute_reaction_comparisons=dict(counts),
                minute_intact_reaction_zones=[dict(tf=x["tf"],formation=x["formation"],episodes=x["episodes"]) for x in intact],
                rows=rows)
    return dict(section=463,parent_sha256=PARENT_SHA,source_video_id="IzV6U0RjU7k",source_spans=[[620,640],[1145,1191]],
        source_reaction_definition=None,source_mitigation_rule=None,source_native_invalidation_rule=None,
        results=results,correlated_feeds_not_independent=True,old_policy_unchanged=True,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    print("COUNTS",[(s,d,v["visited_zones"],v["minute_close_intact_zones"],v["native_close_intact_zones"],v["intact_minute_reaction_comparisons"]) for s,ds in r["results"].items() for d,v in ds.items()],"SHA",digest(r),flush=True)
