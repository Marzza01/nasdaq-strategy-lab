"""Causal structural sensitivity for Asia PM inversions; no M1/M2/M3 labels."""
from collections import Counter
from datetime import timedelta
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT, DATA, load, contiguous, aggregate, MIN, END
from fede_2026_asia_pm_prior_htf import start_for, full_session
from fede_2026_asia_pm_unfiltered_context import PRIVATE as CONTEXT
from fede_2026_asia_pm_scenario_review import inversion_key
from fede_2026_asia_pm_smt_swings import scanner_bars
from fede_2026_ifvg import detect_ifvg_events
from fede_smt_pivot_audit import _confirmed_pivots
from fede_2026_source_schedule import NY

PUBLIC=ROOT/"reports/fede_2026_asia_pm_structure_context_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_structure_context_inventory.json"
TFS=(1,5,15)
WIDTHS=(1,2)

def pivots(bars,tf,width,origin):
    n=len(bars)//tf*tf
    if not n:
        return []
    lows,highs=_confirmed_pivots(scanner_bars(bars[:n],tf),tf,width,width)
    return sorted([{"side":side,"price":x.price,
                    "pivot":int((x.timestamp-origin).total_seconds()//60),
                    "available":int((x.available_at-origin).total_seconds()//60)}
                   for side,items in ((-1,lows),(1,highs)) for x in items],
                   key=lambda x:(x["pivot"],x["side"]))

def snapshot(refs,bars,cut,tf):
    """Use latest four confirmed pivot occurrences; never invent ordering of same-bar extrema."""
    known=[r for r in refs if r["available"]<=cut]
    last=known[-4:]
    result={"state":"insufficient","pivots":last,"direction":None,
            "pullback_fraction":None,"post_confirmation_wick_break":None,
            "post_confirmation_close_break":None,"post_confirmation_same_tf_close_break":None}
    if len(last)<4:
        return result
    if len({r["pivot"] for r in last})!=4 or (len(known)>4 and known[-5]["pivot"]==last[0]["pivot"]):
        result["state"]="ambiguous_same_bar"
        return result
    a,b,c,d=last
    if [r["side"] for r in last] not in ([1,-1,1,-1],[-1,1,-1,1]):
        result["state"]="nonalternating"
        return result
    # H,L,HH,HL or L,H,LL,LH: strict higher/lower extremes, not source-approved swing selection.
    direction=a["side"]
    if direction*(c["price"]-a["price"])<=0 or direction*(d["price"]-b["price"])<=0:
        result["state"]="other_alternating"
        return result
    impulse=direction*(c["price"]-b["price"])
    pullback=direction*(c["price"]-d["price"])
    if impulse<=0 or pullback<=0:
        result["state"]="other_alternating"
        return result
    result.update(state="ordered_expansion_pullback",direction=direction,
                  pullback_fraction=pullback/impulse)
    # Check continuation only after the final pivot is released; same-close release is not a breakout.
    start=max(r["available"] for r in last)
    segment=bars[max(0,start):cut]
    field="high" if direction==1 else "low"
    result["post_confirmation_wick_break"]=any(direction*(x[field]-c["price"])>0 for x in segment)
    result["post_confirmation_close_break"]=any(direction*(x["close"]-c["price"])>0 for x in segment)
    result["post_confirmation_same_tf_close_break"]=any(
        direction*(bars[i-1]["close"]-c["price"])>0
        for i in range(start+tf,cut+1,tf))
    return result

def htf_state(refs,cut):
    known=[r for r in refs if r["available"]<=cut]
    high=[r for r in known if r["side"]==1][-2:]
    low=[r for r in known if r["side"]==-1][-2:]
    if len(high)<2 or len(low)<2:
        return "insufficient"
    dh=high[1]["price"]-high[0]["price"];dl=low[1]["price"]-low[0]["price"]
    return "higher_highs_lows" if dh>0 and dl>0 else "lower_highs_lows" if dh<0 and dl<0 else "mixed_or_equal"

def build():
    rows=load()
    cohort=json.loads(CONTEXT.read_text(encoding="utf-8"))
    dates=sorted({t.astimezone(NY).date()+timedelta(days=int(t.astimezone(NY).hour>=18))
                  for t in rows if t.astimezone(NY).hour!=17})
    indexed={d["research_date"]:d for d in cohort}
    if len(indexed)!=len(cohort) or set(indexed)!={d.isoformat() for d in dates}:
        raise ValueError("Context dates mismatch")
    stats={f"{tf}m_w{w}":Counter() for tf in TFS for w in WIDTHS}
    htfstats={f"{tf}m_w{w}":Counter() for tf in (15,60,240) for w in WIDTHS}
    union=Counter()
    details=[]
    for i,day in enumerate(dates):
        bars=contiguous(rows,start_for(day),END)
        if bars is None:
            raise ValueError("Missing evening prefix")
        origin=bars[0]["timestamp"]
        refs={(tf,w):pivots(bars,tf,w,origin) for tf in TFS for w in WIDTHS}
        prior=full_session(rows,dates[i-1]) if i else None
        htf={(tf,w):pivots(prior,tf,w,origin) if prior else None
             for tf in (15,60,240) for w in WIDTHS}
        expected=set()
        for tf in TFS:
            for e in detect_ifvg_events(aggregate(bars,tf),tf):
                created=(e.created_index+1)*tf; cut=(e.inverted_index+1)*tf
                if 120<=cut<END:
                    expected.add(inversion_key(day.isoformat(),tf,created,cut,e.signal_direction))
        seen=set(); records=[]
        for r in indexed[day.isoformat()]["records"]:
            tf,created,cut,direction=(r[k] for k in ("tf","created","decision","direction"))
            key=inversion_key(day.isoformat(),tf,created,cut,direction)
            if key in seen or key not in expected or r["model"] is not None or r["execution_authorized"]:
                raise ValueError("Invalid cohort identity or promotion")
            seen.add(key)
            configs={}
            for (tf2,w),p in refs.items():
                name=f"{tf2}m_w{w}"
                before=snapshot(p,bars,created,tf2)
                after=snapshot(p,bars,cut,tf2)
                configs[name]={"at_formation":before,"at_decision":after}
                c=stats[name]
                c["inversions"]+=1
                c["state_"+after["state"]]+=1
                if after["direction"] is not None:
                    c["aligned" if after["direction"]==direction else "opposed"]+=1
                    c["aligned_close_continuation"]+=after["direction"]==direction and after["post_confirmation_close_break"]
                    c["aligned_same_tf_close_continuation"]+=after["direction"]==direction and after["post_confirmation_same_tf_close_break"]
                c["state_or_direction_changed"]+=(before["state"],before["direction"])!=(after["state"],after["direction"])
            contexts={}
            for (tf2,w),p in htf.items():
                name=f"{tf2}m_w{w}"
                state="unavailable" if p is None else htf_state(p,0)
                contexts[name]=state
                htfstats[name][state]+=1
            aligned=any(v["at_decision"]["direction"]==direction for v in configs.values())
            opposed=any(v["at_decision"]["direction"]==-direction for v in configs.values())
            union["inversions"]+=1
            union["any_aligned"]+=aligned
            union["any_opposed"]+=opposed
            union["both_aligned_and_opposed"]+=aligned and opposed
            union["neither"]+=not aligned and not opposed
            union["any_aligned_close_continuation"]+=any(v["at_decision"]["direction"]==direction and v["at_decision"]["post_confirmation_close_break"] for v in configs.values())
            union["any_aligned_same_tf_close_continuation"]+=any(v["at_decision"]["direction"]==direction and v["at_decision"]["post_confirmation_same_tf_close_break"] for v in configs.values())
            union["any_aligned_with_poi_and_unreached_target"]+=aligned and bool(r["poi"]) and any(t["all_observed_unreached"] for t in r["targets"])
            records.append({"tf":tf,"created":created,"decision":cut,"direction":direction,
                            "configurations":configs,"prior_session_htf_states":contexts,
                            "model":None,"selected_structure":None,"execution_authorized":False})
        if seen!=expected:
            raise ValueError("Incomplete context cohort")
        details.append({"research_date":day.isoformat(),"records":records})
    return {"source_hashes":{"MNQ":sha256(DATA.read_bytes()).hexdigest(),"context":sha256(CONTEXT.read_bytes()).hexdigest()},
        "dates":len(details),"counts":dict(union),
        "structure_by_configuration":{k:dict(v) for k,v in stats.items()},
        "prior_htf_by_configuration":{k:dict(v) for k,v in htfstats.items()},
        "scope":"latest four strict confirmed pivot occurrences in current 18:00 prefix, 1m/5m/15m widths 1/2; prior full-session independent HTF snapshots",
        "source_rule_adjudicated":False,"htf_trend_adjudicated":False,"raw_prices_published":False,
        "signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
