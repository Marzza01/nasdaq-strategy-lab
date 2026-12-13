"""M2 source-bound coverage review. Preserve frozen section437 selector.
Enumerate explicit expansion anchor and POI validity hypotheses without future prices.
"""
from collections import Counter
from datetime import timedelta
from pathlib import Path
from hashlib import sha256
import pandas as pd
from fede_shared_session437 import MIN,ts,unknown,m2_candidate
from fede_shared_session_bar_extension440 import SOURCE,SHA,DAYS,bars_for
from fede_october_native_data414 import file_hash
from fede_structure_liquidity_poi_tool import inventory
from fede_m2_sequence416 import review,case,CAPTION_SHA
from fede_ifvg_version_scope import cues,window
from fede_2026_asia_pm_candidates import ROOT
from fede_shared_session_economic438 import screen_other
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new

PROFILES=("opening_wick_intact","early_wick_intact","early_close_intact")
ANCHORS=(60,75,150)
def documentary():
    raw=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    if sha256(raw).hexdigest()!=CAPTION_SHA:raise ValueError("Source changed")
    c=cues(raw)
    for a,b,terms in ((640,713,("8:00","8:15","incluso no manipul","retroceso","expansi")),
                      (1020,1120,("fair value gap de 5 minutos","ifvg de un minuto","primer m","muchas de las veces"))):
        if not all(t in window(c,a,b) for t in terms):raise ValueError("Source anchor absent")
    return dict(caption_sha256=CAPTION_SHA,source_spans=[[640,713],[1020,1120]],
        earlier_manipulation_optional=True,exact_expansion_anchor_certified=False,
        wick_vs_close_poi_rule_certified=False,source_target_selector_certified=False)

def enumerate_cut(bars,cut):
    cut=ts(cut)
    p=inventory(bars=bars,cut=cut,timeframes=(1,5),widths=(1,))["payload"]
    origin=bars[0]["timestamp"];opening=origin+150*MIN
    if origin.astimezone(__import__("fede_2026_source_schedule",fromlist=["NY"]).NY).strftime("%H:%M")!="07:00":
        raise ValueError("Exact 07 NY origin required")
    by=lambda t:(ts(t)-origin)//MIN
    last=bars[-1]["close"];counts={k:Counter() for k in PROFILES};found={k:None for k in PROFILES}
    for g in p["poi"]:
        if g["timeframe"]!=1 or g["first_minute_close_beyond_at"]!=cut.isoformat():continue
        side=-g["side"];gi=by(g["bar_start"]);field="high" if side==1 else "low"
        fs=[v for v in p["liquidity"] if v["timeframe"]==5 and v["side"]==side and side*(v["price"]-last)>0]
        ms=[v for v in p["liquidity"] if v["timeframe"]==1 and v["side"]==side and side*(v["price"]-last)>0]
        for profile in PROFILES:
            c=counts[profile];c["strict_close_gaps"]+=1
            for z in p["poi"]:
                if z["timeframe"]!=5 or z["side"]!=side:continue
                c["directional_zone_pairs"]+=1
                if z["first_overlap_at"] is None:continue
                contact=ts(z["first_overlap_at"]);zi=by(z["bar_start"])
                if not contact<cut or (profile==PROFILES[0] and contact<=opening):continue
                c["contact_before_trigger"]+=1
                if z["first_minute_close_beyond_at" if profile==PROFILES[2] else "first_wick_beyond_at"] is not None:continue
                c["poi_intact_under_comparator"]+=1
                for a in ((150,) if profile==PROFILES[0] else ANCHORS):
                    b=by(contact)-2
                    if b<=a or b>=gi:continue
                    b=max(range(a+1,b+1),key=lambda j:side*bars[j][field])
                    if side*(bars[b][field]-bars[a]["open"])<=0:continue
                    c["directional_expansion_combinations"]+=1
                    pair=next(((f,m) for f in fs for m in ms if by(m["bar_start"])<=b and side*(f["price"]-m["price"])>0),None)
                    if pair is None:continue
                    c["ordered_target_combinations"]+=1
                    if found[profile] is not None:continue
                    f,m=pair
                    sel=dict(expansion_start=origin+a*MIN,expansion_end=origin+b*MIN,poi_bar=origin+zi*MIN,trigger_bar=origin+gi*MIN,
                        final_bar=ts(f["bar_start"]),intermediate_bar=ts(m["bar_start"]),pivot_width=1)
                    found[profile]=dict(bars=bars,cut=cut,side=side,selection=sel,context=unknown())
    return counts,found

def build():
    source=documentary()
    if file_hash(SOURCE)!=SHA:raise ValueError("Archive changed")
    x=pd.read_parquet(SOURCE);sessions=[]
    for day in DAYS:
        (_,minute,_),_=bars_for(x,day)
        counts={k:Counter() for k in PROFILES};cases={k:[] for k in PROFILES}
        for n in range(150,240):
            bars=minute[:n];cut=bars[-1]["timestamp"]+MIN
            funnel,found=enumerate_cut(bars,cut)
            # Compare exact legacy selection, not just candidate counts.
            if found[PROFILES[0]] is not None and found[PROFILES[0]]!=m2_candidate(bars,cut):raise ValueError("Legacy selector mismatch")
            for k in PROFILES:
                counts[k].update(funnel[k]);q=found[k]
                if q is not None:
                    r=review(**q);e=screen_other("M2",q,feed_id="HFD_MNQ_10s_Nov2026")
                    if r["review_sha256"]!=e["id"]:raise ValueError("Sequence identity mismatch")
                    cases[k].append(dict(cut=cut.isoformat(),review_sha256=r["review_sha256"],
                        economic=e["economic"],geometry_blockers=r["geometry_review"]["blockers"],
                        manual_blockers=r["manual_review"]["blockers"]))
        session=dict(day=day,profiles={k:dict(funnel=dict(counts[k]),candidate_cutoffs=len(cases[k]),
            economic_compatible=sum(v["economic"] is not None and v["economic"]["within_risk_cap"] and v["economic"]["positive_net_reward"] for v in cases[k]),
            cases=cases[k]) for k in PROFILES})
        sessions.append(session)
        print(day,{k:(v["candidate_cutoffs"],v["economic_compatible"],v["funnel"]) for k,v in session["profiles"].items()},flush=True)
    if any(s["profiles"][PROFILES[0]]["candidate_cutoffs"] for s in sessions):raise ValueError("Legacy zero count changed")
    out=dict(format="fede_m2_coverage_extension/v1",source=source,archive_sha256=SHA,profiles=list(PROFILES),
        sessions=sessions,cutoffs_per_session=90,legacy_unchanged=True,source_model_certified=False,
        prior_archive_exposed=True,independent_holdout=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,coverage_sha256=digest(out))
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",required=True);a=p.parse_args()
    r=build();write_new(a.output,canonical(r).encode("utf-8"));print("HASH",r["coverage_sha256"],flush=True)
