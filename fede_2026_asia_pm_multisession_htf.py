"""Multi-session causal HTF geometry, with explicit session-boundary sensitivity."""
from collections import Counter
from datetime import timedelta
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT, DATA, load, contiguous, aggregate, END, OPEN, MIN
from fede_2026_asia_pm_prior_htf import start_for, full_session
from fede_2026_asia_pm_structure_context import PRIVATE as STRUCTURE
from fede_2026_asia_pm_scenario_review import inversion_key
from fede_2026_asia_pm_smt_swings import scanner_bars
from fede_2026_ifvg import detect_ifvg_events
from fede_smt_pivot_audit import _confirmed_pivots
from fede_2026_source_schedule import NY

PUBLIC=ROOT/"reports/fede_2026_asia_pm_multisession_htf_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_multisession_htf_inventory.json"
TFS=(15,60,240)
WIDTHS=(1,2)
POLICIES=("within_session","adjacent_observed_buckets")
LOOKBACK=10

def history_dates(dates,sessions,i,limit=LOOKBACK):
    """Stop at first observed incomplete session; do not skip across missing rows."""
    result=[]
    for day in reversed(dates[max(0,i-limit):i]):
        if sessions[day] is None:
            break
        result.append(day)
    return list(reversed(result))

def collect_pivots(groups,tf,width,policy):
    if policy not in POLICIES:
        raise ValueError("Unknown boundary policy")
    # Every group is an individually contiguous session's full buckets.
    candles=[scanner_bars(b[:len(b)//tf*tf],tf) for b in groups if len(b)>=tf]
    if policy=="adjacent_observed_buckets":
        candles=[[b for group in candles for b in group]]
    refs=[]
    for group in candles:
        if any(a["t"]>=b["t"] for a,b in zip(group,group[1:])):
            raise ValueError("Nonmonotone buckets")
        lows,highs=_confirmed_pivots(group,tf,width,width)
        refs.extend({"side":side,"price":x.price,"pivot":x.timestamp,"available":x.available_at}
                    for side,items in ((-1,lows),(1,highs)) for x in items)
    return sorted(refs,key=lambda r:(r["pivot"],r["side"]))

def state(refs,cut):
    known=[r for r in refs if r["available"]<=cut]
    high=[r for r in known if r["side"]==1][-2:]
    low=[r for r in known if r["side"]==-1][-2:]
    selected=high+low
    result={"state":"insufficient","direction":None,
            "refs":[{**r,"pivot":r["pivot"].isoformat(),"available":r["available"].isoformat()} for r in selected]}
    if len(high)<2 or len(low)<2:
        return result
    dh=high[1]["price"]-high[0]["price"]
    dl=low[1]["price"]-low[0]["price"]
    direction=1 if dh>0 and dl>0 else -1 if dh<0 and dl<0 else None
    result.update(state="higher_highs_lows" if direction==1 else "lower_highs_lows" if direction==-1 else "mixed_or_equal",direction=direction)
    return result

def build():
    rows=load()
    dates=sorted({t.astimezone(NY).date()+timedelta(days=int(t.astimezone(NY).hour>=18))
                  for t in rows if t.astimezone(NY).hour!=17})
    sessions={d:full_session(rows,d) for d in dates}
    cohort=json.loads(STRUCTURE.read_text(encoding="utf-8"))
    by_date={d["research_date"]:d for d in cohort}
    if len(by_date)!=len(cohort) or set(by_date)!={d.isoformat() for d in dates}:
        raise ValueError("Structure cohort dates mismatch")
    stats={f"{tf}m_w{w}_{policy}":Counter() for tf in TFS for w in WIDTHS for policy in POLICIES}
    compare={f"{tf}m_w{w}":Counter() for tf in TFS for w in WIDTHS}
    counts=Counter(); history_counts=Counter(); details=[]
    for i,day in enumerate(dates):
        bars=contiguous(rows,start_for(day),END)
        if bars is None:
            raise ValueError("Incomplete Asia prefix")
        origin=bars[0]["timestamp"]
        prior=history_dates(dates,sessions,i)
        groups=[sessions[d] for d in prior]+[bars]
        counts["dates"]+=1
        counts["dates_with_ten_full_prior_sessions"]+=len(prior)==LOOKBACK
        history_counts[str(len(prior))]+=1
        refs={(tf,w,policy):collect_pivots(groups,tf,w,policy)
              for tf in TFS for w in WIDTHS for policy in POLICIES}
        expected=set()
        for tf in (1,5,15):
            for e in detect_ifvg_events(aggregate(bars,tf),tf):
                c=(e.created_index+1)*tf;cut=(e.inverted_index+1)*tf
                if OPEN<=cut<END:
                    expected.add(inversion_key(day.isoformat(),tf,c,cut,e.signal_direction))
        seen=set(); records=[]
        for r in by_date[day.isoformat()]["records"]:
            tf,c,cut,direction=(r[k] for k in ("tf","created","decision","direction"))
            key=inversion_key(day.isoformat(),tf,c,cut,direction)
            if key in seen or key not in expected or r["model"] is not None or r["execution_authorized"]:
                raise ValueError("Invalid structure cohort")
            seen.add(key)
            snapshots={}
            for (tf2,w,policy),p in refs.items():
                name=f"{tf2}m_w{w}_{policy}"
                opening=state(p,origin+OPEN*MIN)
                decision=state(p,origin+cut*MIN)
                snapshots[name]={"at_open":opening,"at_decision":decision}
                s=stats[name]
                s["inversions"]+=1
                s["state_"+decision["state"]]+=1
                s["state_changed_since_open"]+=opening["state"]!=decision["state"]
                s["aligned"]+=decision["direction"]==direction
                s["opposed"]+=decision["direction"]==-direction
            for tf2 in TFS:
                for w in WIDTHS:
                    a,b=[snapshots[f"{tf2}m_w{w}_{policy}"]["at_decision"] for policy in POLICIES]
                    s=compare[f"{tf2}m_w{w}"]
                    s["same_state"]+=a["state"]==b["state"]
                    s["different_state"]+=a["state"]!=b["state"]
                    s["opposite_directions"]+=a["direction"] is not None and b["direction"]==-a["direction"]
                    s["within_insufficient_adjacent_sufficient"]+=a["state"]=="insufficient" and b["state"]!="insufficient"
            counts["inversions"]+=1
            four=[v["at_decision"] for k,v in snapshots.items() if k.startswith("240m_")]
            counts["any_4h_sufficient"]+=any(v["state"]!="insufficient" for v in four)
            counts["any_4h_aligned"]+=any(v["direction"]==direction for v in four)
            counts["any_4h_opposed"]+=any(v["direction"]==-direction for v in four)
            counts["4h_both_aligned_and_opposed"]+=any(v["direction"]==direction for v in four) and any(v["direction"]==-direction for v in four)
            records.append({"tf":tf,"created":c,"decision":cut,"direction":direction,
                            "snapshots":snapshots,"model":None,"selected_htf":None,"execution_authorized":False})
        if seen!=expected:
            raise ValueError("Incomplete structure cohort")
        details.append({"research_date":day.isoformat(),"prior_full_observed_dates":[d.isoformat() for d in prior],
                        "records":records})
    return {"source_hashes":{"MNQ":sha256(DATA.read_bytes()).hexdigest(),"structure":sha256(STRUCTURE.read_bytes()).hexdigest()},
        "counts":dict(counts),"history_dates_by_count":dict(history_counts),
        "configurations":{k:dict(v) for k,v in stats.items()},"boundary_policy_comparison":{k:dict(v) for k,v in compare.items()},
        "scope":"up to ten consecutive observed full sessions plus current prefix; strict confirmed pivots, full 15m/1H/4H buckets anchored at 18:00",
        "calendar_validated":False,"partial_trailing_buckets_excluded":True,"missing_observed_sessions_break_history":True,
        "adjacent_observed_buckets_not_continuous_clock":True,"htf_trend_adjudicated":False,
        "raw_prices_published":False,"signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
