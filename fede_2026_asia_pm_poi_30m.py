"""Add completed 30m POI coverage without changing source-selection rules."""
from collections import Counter
from datetime import date
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate,MIN,OPEN,END
from fede_2026_asia_pm_prior_htf import start_for,full_session,session_zones,ObservedHistory
from fede_2026_asia_pm_unfiltered_context import PRIVATE as CONTEXT,poi_context
from fede_2026_asia_pm_delivery_chronology import PRIVATE as CHRONO,first_contact,identity,phase
from fede_2026_asia_pm_adjudication import PRIVATE as PACKETS
from fede_2026_asia_pm_local_leg_path import index
from fede_2026_asia_pm_scenario_review import inversion_key
from fede_2026_ifvg import detect_ifvg_events

PUBLIC=ROOT/"reports/fede_2026_asia_pm_poi_30m_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_poi_30m_inventory.json"

def inspect(bars,zones,history,start,created,cut,direction):
    if not 0<=start<created<cut<=len(bars): raise ValueError("Invalid clocks")
    origin=bars[0]["timestamp"]
    post=poi_context(bars,zones,history,created,cut,direction)
    contacts=[]
    late=[]
    for z in zones:
        if z["tf"]!=30: raise ValueError("Unexpected timeframe")
        if z["direction"]!=direction or z["formed"]>origin+cut*MIN: continue
        if z["formed"]>origin+created*MIN:
            t=first_contact(bars,z,origin,created,cut)
            if t is not None:
                late.append({"formed":z["formed"].isoformat(),"lower":z["lower"],"upper":z["upper"],
                             "first_contact":t})
            continue
        t=first_contact(bars,z,origin,start,cut)
        if t is None: continue
        before,far=history.zone_state(z,origin+start*MIN) if z["formed"]<=origin+start*MIN else (False,False)
        after=first_contact(bars,z,origin,created,cut)
        near=bars[cut-1]["close"]>z["upper"] if direction==1 else bars[cut-1]["close"]<z["lower"]
        contacts.append({"tf":30,"formed":z["formed"].isoformat(),"lower":z["lower"],"upper":z["upper"],
           "scope":"current" if z["formed"]>origin else "prior",
           "known_at_run_start":z["formed"]<=origin+start*MIN,
           "contact_before_run":before,"far_edge_before_run":far,"first_contact":t,
           "phase":phase(t,start,created,cut),"first_contact_after_formation":after,
           "far_edge_by_decision":history.zone_state(z,origin+cut*MIN)[1],
           "decision_close_beyond_near_edge":near})
    if {identity(z) for z in post}!={identity(z) for z in contacts if z["first_contact_after_formation"] is not None}:
        raise ValueError("Postformation identity mismatch")
    return contacts,post,late

def build():
    rows=load(); history=ObservedHistory(rows)
    paths={"context":CONTEXT,"chronology":CHRONO,"packets":PACKETS}
    indexed={k:index(json.loads(p.read_text(encoding="utf-8"))) for k,p in paths.items()}
    base,dates=indexed["packets"]
    if any(set(a)!=set(base) or ds!=dates for a,ds in indexed.values()): raise ValueError("Cohort mismatch")
    days=[date.fromisoformat(d) for d in sorted(dates)]
    sessions={d:full_session(rows,d) for d in days}
    totals=Counter(); groups={k:Counter() for k in ("linked","unlinked")}
    details=[]
    for i,day in enumerate(days):
        bars=contiguous(rows,start_for(day),END)
        if bars is None: raise ValueError("Missing prefix")
        origin=bars[0]["timestamp"]
        prior=sessions[days[i-1]] if i else None
        current=session_zones(bars,30); prev=session_zones(prior,30)
        zones=current+prev
        totals["dates"]+=1
        totals["prior_full_dates"]+=prior is not None
        totals["current_zone_count"]+=len(current)
        totals["prior_zone_count_per_session"]+=len(prev)
        if len({identity(z) for z in zones})!=len(zones): raise ValueError("Duplicate zone")
        expected={}
        for tf in (1,5,15):
            for e in detect_ifvg_events(aggregate(bars,tf),tf):
                c=(e.created_index+1)*tf;cut=(e.inverted_index+1)*tf
                if OPEN<=cut<END:expected[inversion_key(day.isoformat(),tf,c,cut,e.signal_direction)]=(e.lower,e.upper)
        keys={k for k in base if k[0]==day.isoformat()}
        if keys!=set(expected):raise ValueError("Cohort mismatch")
        records=[]
        for k in sorted(keys):
            _,tf,c,cut,direction=k
            if expected[k]!=(base[k]["trigger"]["lower"],base[k]["trigger"]["upper"]):raise ValueError("Trigger mismatch")
            ctx=indexed["context"][0][k]; old=indexed["chronology"][0][k]
            contacts,post,late=inspect(bars,zones,history,old["run_start"],c,cut,direction)
            for st in (totals,groups["linked" if ctx["archived_linked"] else "unlinked"]):
                st["inversions"]+=1
                st["old_run_contact"]+=bool(old["contacts"])
                st["old_postformation_contact"]+=bool(ctx["poi"])
                st["with_30m_run_contact"]+=bool(contacts)
                st["with_30m_current_contact"]+=any(z["scope"]=="current" for z in contacts)
                st["with_30m_prior_contact"]+=any(z["scope"]=="prior" for z in contacts)
                st["new_run_contact"]+=bool(contacts) and not old["contacts"]
                st["new_postformation_contact"]+=bool(post) and not ctx["poi"]
                st["with_30m_postformation_contact"]+=bool(post)
                st["with_30m_contact_by_formation"]+=any(z["first_contact"]<=c for z in contacts)
                st["with_30m_first_postformation_contact"]+=any(z["first_observed_contact_after_formation"] for z in post)
                st["with_30m_near_edge_close_without_far_edge"]+=any(z["decision_close_beyond_near_edge"] and not z["far_edge_by_decision"] for z in contacts)
                st["with_30m_late_formation_contact"]+=bool(late)
                st["with_30m_run_contact_and_reclaim"]+=bool(contacts and ctx["liquidity"])
                st["contact_associations"]+=len(contacts)
            records.append({"tf":tf,"created":c,"decision":cut,"direction":direction,
               "prior_full_session_available":prior is not None,"run_contacts_30m":contacts,
               "postformation_contacts_30m":post,"late_formed_contacts_separate":late,
               "selected_poi":None,"selected_model":None,"execution_authorized":False})
        details.append({"research_date":day.isoformat(),"records":records})
    return {"source_hashes":{"MNQ":sha256(DATA.read_bytes()).hexdigest(),**{k:sha256(p.read_bytes()).hexdigest() for k,p in paths.items()}},
      "counts":dict(totals),"by_archived_link":{k:dict(v) for k,v in groups.items()},
      "scope":"completed 30m zones in current 18:00 prefix and immediately previous full observed session, formation-frozen same-direction contact and separate later-formed diagnostic",
      "source_poi_selected":False,"reaction_rule_confirmed":False,"calendar_certified":False,
      "raw_prices_published":False,"signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,separators=(",",":"))+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
