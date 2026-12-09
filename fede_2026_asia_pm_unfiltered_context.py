"""Common formation-to-inversion context for all Asia PM geometric inversions.

No first-reclaim prefilter, no scenario labels, no trade selection.
"""
from collections import Counter, defaultdict
from datetime import timedelta
from hashlib import sha256
import json

from fede_2026_asia_pm_candidates import ROOT, DATA, load, contiguous, inspect_day, first_reclaim, MIN, END
from fede_2026_asia_pm_scenario_review import PRIVATE as COHORT, inversion_key
from fede_2026_asia_pm_poi_targets import zones, pivot_refs, target_refs
from fede_2026_asia_pm_prior_htf import start_for, full_session, daily_zones, session_zones, prior_pivots, previous_week, ObservedHistory
from fede_2026_asia_pm_smt_swings import scanner_bars, TFS, WIDTHS
from fede_smt_pivot_audit import scan_aligned_segment
from fede_2026_source_schedule import NY

PUBLIC=ROOT/"reports/fede_2026_asia_pm_unfiltered_context_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_unfiltered_context_inventory.json"

def liquidity_context(bars,levels,pivots,created,cut,direction):
    # Opposing side references frozen at IFVG formation, not chosen retrospectively.
    side=-direction
    refs=[{"name":l["level"],"price":l["price"],"available":l["available_minute"]}
          for l in levels if l["side"]==side and l["available_minute"]<=created]
    for tf in (5,15):
        eligible=[r for r in pivots if r["tf"]==tf and r["side"]==side and r["available"]<=created]
        if eligible:
            r=max(eligible,key=lambda r:r["available"])
            refs.append({k:r[k] for k in ("name","price","available")})
    result=[]
    for r in refs:
        event=first_reclaim(bars[:cut],r["price"],side,r["available"])
        pen,rec=event["penetration"],event["reclaim"]
        if rec is not None:
            result.append({**r,"penetration":pen+1,"reclaim":rec+1,
                "reclaimed_by_formation":rec+1<=created,
                "reclaimed_after_formation":created<rec+1<=cut})
    return result

def poi_context(bars,context,history,created,cut,direction):
    origin=bars[0]["timestamp"]
    begin,end=origin+created*MIN,origin+cut*MIN
    result=[]
    for z in context:
        if z["formed"]>begin or z["direction"]!=direction:
            continue
        if not any(b["high"]>=z["lower"] and b["low"]<=z["upper"] for b in bars[created:cut]):
            continue
        before,far_before=history.zone_state(z,begin)
        _,far_now=history.zone_state(z,end)
        result.append({"tf":z["tf"],"formed":z["formed"].isoformat(),"lower":z["lower"],"upper":z["upper"],
            "contact_before_formation":before,"far_edge_before_formation":far_before,
            "far_edge_by_decision":far_now,"first_observed_contact_after_formation":not before})
    return result

def smt_context(events,origin,created,cut,direction):
    wanted="low" if direction==1 else "high"
    states={}
    for cfg,items in events.items():
        if items is None:
            states[cfg]="unavailable"
            continue
        matches=[(datetime_from(e["available_at_utc"])-origin).total_seconds()/60
                 for e in items if e["pivot_side"]==wanted]
        states[cfg]=("prior" if any(created<=x<cut for x in matches) else
                     "same_only" if cut in matches else "not_observed")
    return states

def datetime_from(value):
    from datetime import datetime
    return datetime.fromisoformat(value)

def targets_context(bars,levels,pivots,refs,history,cut,direction):
    current=bars[cut-1]["close"]
    cutoff=bars[0]["timestamp"]+cut*MIN
    grouped=defaultdict(list)
    for t in target_refs(levels,pivots,bars,cut,direction):
        grouped[t["price"]].extend({"source":"current","reference":r,
              "observed_reached":r["reached_since_available"]} for r in t["references"])
    for r in refs:
        if r["available"]<=cutoff and r["side"]==direction and direction*(r["price"]-current)>0:
            grouped[r["price"]].append({"source":"prior",
                "reference":{**r,"available":r["available"].isoformat()},
                "observed_reached":history.reached(r,cutoff)})
    return [{"price":price,"references":v,"all_observed_unreached":all(not x["observed_reached"] for x in v)}
            for price,v in sorted(grouped.items())]

def build():
    paths={sym:DATA.with_name(sym+"_1m_sample.csv") for sym in ("MNQ","NQ","ES")}
    data={s:load(p) for s,p in paths.items()}
    rows=data["MNQ"]
    dates=sorted({t.astimezone(NY).date()+timedelta(days=int(t.astimezone(NY).hour>=18))
                  for t in rows if t.astimezone(NY).hour!=17})
    cohort=json.loads(COHORT.read_text(encoding="utf-8"))
    by_date={d["research_date"]:d for d in cohort}
    if len(by_date)!=len(cohort) or set(by_date)!={d.isoformat() for d in dates}:
        raise ValueError("Cohort dates mismatch")
    sessions={d:full_session(rows,d) for d in dates}
    daily=daily_zones(list(sessions.values()))
    history=ObservedHistory(rows)
    stats={k:Counter() for k in ("linked","unlinked")}
    details=[]; seen=set()
    for i,day in enumerate(dates):
        start=start_for(day)
        bars=contiguous(rows,start,END)
        if bars is None:
            raise ValueError("Missing MNQ prefix")
        origin=bars[0]["timestamp"]
        prior=sessions[dates[i-1]] if i else None
        levels=inspect_day(bars,prior)
        pivots=pivot_refs(bars)
        context=[{"tf":tf,"direction":g.direction,"lower":g.lower,"upper":g.upper,"formed":origin+formed*MIN}
                 for tf,items in zones(bars).items() if tf in (5,15,60) for g,formed in items]
        context.extend(z for z in daily if z["formed"]<=origin)
        refs=[]
        if prior:
            for tf in (15,60,240):
                context.extend(session_zones(prior,tf))
            refs.extend({**r,"kind":"prior_session_pivot"} for r in prior_pivots(prior))
        week=previous_week(day,sessions)
        if week:
            refs.extend({"kind":"strict_prior_week","side":s,"price":week[f],"available":week["available"]}
                        for s,f in ((1,"high"),(-1,"low")))
        nq,es=(contiguous(data[s],start,END) for s in ("NQ","ES"))
        events={}
        for tf in TFS:
            for w in WIDTHS:
                events[f"{tf}m_w{w}"]=(None if nq is None or es is None else
                    scan_aligned_segment(scanner_bars(nq,tf),scanner_bars(es,tf),tf,w,w,day.isoformat())["events"])
        # independently check archived inversion identities and bounds before enriching.
        from fede_2026_ifvg import detect_ifvg_events
        from fede_2026_asia_pm_candidates import aggregate, OPEN
        expected={}
        for tf in TFS:
            for e in detect_ifvg_events(aggregate(bars,tf),tf):
                c=(e.created_index+1)*tf; d=(e.inverted_index+1)*tf
                if OPEN<=d<END:
                    expected[inversion_key(day.isoformat(),tf,c,d,e.signal_direction)]=(e.lower,e.upper)
        day_found=set(); records=[]
        for batch in by_date[day.isoformat()]["decision_batches"]:
            cut=batch["decision"]
            for x in batch["candidates"]:
                tf,created,direction=x["tf"],x["created"],x["direction"]
                key=inversion_key(day.isoformat(),tf,created,cut,direction)
                if key in seen or expected.get(key)!=(x["lower"],x["upper"]):
                    raise ValueError("Cohort inversion mismatch")
                if x["model"] is not None or x["manual_evidence"] is not None:
                    raise ValueError("Unexpected adjudication")
                seen.add(key);day_found.add(key)
                linked=bool(x["linked_levels"])
                liq=liquidity_context(bars,levels,pivots,created,cut,direction)
                poi=poi_context(bars,context,history,created,cut,direction)
                smt=smt_context(events,origin,created,cut,direction)
                targets=targets_context(bars,levels,pivots,refs,history,cut,direction)
                s=stats["linked" if linked else "unlinked"]
                s["inversions"]+=1
                s["with_frozen_reference_reclaim"]+=bool(liq)
                s["with_reclaim_after_formation"]+=any(r["reclaimed_after_formation"] for r in liq)
                s["with_poi_contact"]+=bool(poi)
                s["with_first_observed_poi_contact"]+=any(z["first_observed_contact_after_formation"] for z in poi)
                s["with_swing_prior"]+="prior" in smt.values()
                s["smt_unavailable"]+=all(v=="unavailable" for v in smt.values())
                s["with_observed_unreached_target"]+=any(t["all_observed_unreached"] for t in targets)
                s["with_reclaim_poi_unreached_target"]+=bool(liq and poi and any(t["all_observed_unreached"] for t in targets))
                s["with_reclaim_poi_unreached_target_swing_prior"]+=bool(liq and poi and "prior" in smt.values() and any(t["all_observed_unreached"] for t in targets))
                records.append({"tf":tf,"created":created,"decision":cut,"direction":direction,
                    "archived_linked":linked,"liquidity":liq,"poi":poi,"swing_smt":smt,"targets":targets,
                    "model":None,"selected_poi":None,"selected_target":None,"execution_authorized":False})
        if day_found!=set(expected):
            raise ValueError("Missing inversion in cohort")
        details.append({"research_date":day.isoformat(),"records":records})
    return {"source_hashes":{**{s:sha256(p.read_bytes()).hexdigest() for s,p in paths.items()},
              "cohort":sha256(COHORT.read_bytes()).hexdigest()},
        "dates":len(details),"counts_by_archived_link":{k:dict(v) for k,v in stats.items()},
        "scope":"formation-to-decision context; frozen opposing liquidity proxies; preexisting FVG contact; NQ/ES same-side pivot observations; directional target inventory",
        "whole_prefix_is_offline_coverage_filter":True,"unlinked_does_not_mean_no_liquidity":True,
        "source_rules_adjudicated":False,"raw_prices_published":False,"signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
