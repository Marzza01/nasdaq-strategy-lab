"""Compare M1 illustrated dates with identical causal geometry, no source selector."""
from datetime import datetime,timedelta
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous
from fede_2026_source_schedule import NY
from fede_b2026_bracket_replay import Bar
from fede_historical_geometry import events
from fede_historical_context import liquidity
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import (opening_liquidity_geometry,opening_poi_geometry,
    m1_ifvg_chronology,m1_joint_opening_sequence,m1_approach_geometry)

PUBLIC=ROOT/"reports/fede_2026_m1_two_case_sequence_section288_2026-12-10.json"
MIN=timedelta(minutes=1)
CASES={17:(33,(26,31)),20:(41,(36,))}
FLAGS=("weak_bar_order","all_completed_before_trigger_bar","strict_distinct_bar_order","prior_completed_with_reclaim")

def inspect(raw,day,scope):
    minute,formations=CASES[day]
    cut=datetime(2026,8,day,9,minute,tzinfo=NY)
    origin=datetime(2026,8,day,7,30,tzinfo=NY) if scope=="observer" else datetime(2026,8,day-1,18,tzinfo=NY)
    if scope not in ("observer","overnight") or len(raw)!=(cut-origin)//MIN or any(b["timestamp"]!=origin+i*MIN for i,b in enumerate(raw)):
        raise ValueError("Exact case prefix required")
    bars=[Bar(b["timestamp"],b["open"],b["high"],b["low"],b["close"]) for b in raw]
    ev=events(bars,60);refs=liquidity(bars,ev);last=len(bars)-1
    inv=[e for e in ev if e["kind"]=="ifvg_first_strict_close" and e["index"]==last and e["side"]==-1]
    def clock(i):return bars[i].start.astimezone(NY).strftime("%H:%M")
    if sorted(int(clock(e["reference_index"])[-2:]) for e in inv)!=list(formations):
        raise ValueError("Source-case comparator set changed")
    result=[]
    for e in sorted(inv,key=lambda x:x["reference_index"]):
        idx=e["reference_index"]
        gap=next(g for g in ev if g["kind"]=="fvg_formed" and g["reference_index"]==idx)
        identity=dict(gap_index=idx,side=-1,gap_formed_at=gap["available_at"],cut=cut.isoformat())
        c=dict(identity=identity,record_id=digest(identity),gap=gap,
            comparators=sorted(x["kind"] for x in ev if x["reference_index"]==idx and x["index"]==last and x["kind"].startswith("ifvg_first_")))
        opening=opening_liquidity_geometry(cut=cut,completed_bars=len(bars),side=-1,
            context={"liquidity_refs":refs},gap_index=idx)
        poi=opening_poi_geometry(bars=bars,cut=cut,side=-1,opening_refs=opening)
        chrono=m1_ifvg_chronology(bars=bars,cut=cut,candidate=c)
        joint=m1_joint_opening_sequence(bars=bars,cut=cut,candidate=c,opening=opening,poi=poi,chronology=chrono)
        approach=m1_approach_geometry(bars=bars,cut=cut,candidate=c,opening=opening)
        per_tf={}
        for tf in (5,15,30):
            zs=[z for z in poi["zones"] if z["timeframe_minutes"]==tf and z["valid_at_opening_contact"]]
            pairs=[p for p in joint["pairs"] if p["poi_timeframe_minutes"]==tf]
            per_tf[str(tf)]=dict(valid_contact_zones=len(zs),valid_contact_not_invalidated_by_cut=sum(not z["invalidated_by_cut"] for z in zs),
                **{k:{f:sum(p["triggers"][k][f] for p in pairs) for f in FLAGS} for k in ("first_wick","first_strict_close")})
        # Preserve identities of all pairs satisfying the completed-before-close comparator.
        qualified=[dict(pivot_bar=clock(p["reference_index"]),**{k:p[k] for k in ("pivot_width","poi_timeframe_minutes","poi_formation_available_at","penetration_bar","contact_bar","first_departure_bar")}) for p in joint["pairs"] if p["triggers"]["first_strict_close"]["all_completed_before_trigger_bar"]]
        result.append(dict(formation_bar=clock(idx),first_wick_observed_at=chrono["first_wick_observed_at"],
            first_strict_close_observed_at=chrono["first_strict_close_observed_at"],
            opening_penetrated_pivot_width_refs=sum(r["penetration_phase"]=="at_or_after_open" for r in opening["references"]),
            per_tf=per_tf,joint_summary=joint["summary"],prior_completed_close_pairs=qualified,
            full_prefix_path=approach["scopes"][approach["prefix_scope"]]["variants"],
            opening_path=approach["scopes"][approach["opening_scope"]]["variants"]))
    return dict(prefix_minutes=len(bars),cut=cut.isoformat(),candidates=result,source_selected=None)

def build():
    results={};hashes={}
    for sym in ("NQ","MNQ"):
        path=DATA.with_name(sym+"_1m_sample.csv")
        hashes[sym]=sha256(path.read_bytes()).hexdigest();data=load(path)
        results[sym]={}
        for day,(minute,_) in CASES.items():
            results[sym][str(day)]={}
            for scope in ("observer","overnight"):
                origin=datetime(2026,8,day,7,30,tzinfo=NY) if scope=="observer" else datetime(2026,8,day-1,18,tzinfo=NY)
                cut=datetime(2026,8,day,9,minute,tzinfo=NY)
                raw=contiguous(data,origin,(cut-origin)//MIN)
                if raw is None:raise ValueError("Missing prefix")
                results[sym][str(day)][scope]=inspect(raw,day,scope)
    prior=ROOT/"reports/fede_2026_m1_aug20_causal_bracket_section287_2026-12-10.json"
    if any(json.loads(prior.read_text(encoding="utf-8"))["input_hashes"][s]!=h for s,h in hashes.items()):
        raise ValueError("Archive hash changed")
    return dict(source_id="IzV6U0RjU7k",input_hashes=hashes,prior_report_sha256=sha256(prior.read_bytes()).hexdigest(),
        symbols=results,scope_counts_not_independent_trades=True,correlated_instruments=True,
        source_poi_selected=None,source_path_selected=None,source_sequence_confirmed=False,
        source_assertions_added=0,execution_authorized=False,trade_signal=False,raw_prices_published=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    for sym,days in r["symbols"].items():
        for day,scopes in days.items():
            for scope,v in scopes.items():
                for c in v["candidates"]:
                    print(sym,day,scope,c["formation_bar"],c["opening_penetrated_pivot_width_refs"],c["joint_summary"],c["opening_path"],c["per_tf"])
