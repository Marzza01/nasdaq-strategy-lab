"""Reconcile existing delivery, liquidity and POI observations without selecting a model."""
from collections import Counter
from datetime import date, datetime, timedelta
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT, DATA, load, contiguous, MIN, END
from fede_2026_asia_pm_prior_htf import start_for, full_session, daily_zones, session_zones, ObservedHistory
from fede_2026_asia_pm_poi_targets import zones
from fede_2026_asia_pm_unfiltered_context import PRIVATE as CONTEXT
from fede_2026_asia_pm_delivery_origin import PRIVATE as DELIVERY, LEVELS
from fede_2026_asia_pm_local_leg_path import index

PUBLIC=ROOT/"reports/fede_2026_asia_pm_delivery_chronology_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_delivery_chronology_inventory.json"
PHASES=("before_run_or_at_start","during_run_before_formation","at_formation","after_formation_before_decision","at_decision")

def phase(t,start,created,cut):
    if not 0<=start<created<cut or not 0<t<=cut:
        raise ValueError("Invalid clock")
    if t<=start: return PHASES[0]
    if t<created: return PHASES[1]
    if t==created: return PHASES[2]
    if t<cut: return PHASES[3]
    return PHASES[4]

def first_contact(bars,z,origin,start,cut):
    # Zone must exist at bar start; return close availability, never intrabar ordering.
    m=int((z["formed"]-origin).total_seconds()//60)
    for i in range(max(start,m,0),cut):
        b=bars[i]
        if b["high"]>=z["lower"] and b["low"]<=z["upper"]:
            return i+1
    return None

def identity(z):
    formed=z["formed"]
    if isinstance(formed,str): formed=datetime.fromisoformat(formed)
    return z["tf"],formed,z["lower"],z["upper"]

def review(bars,context,history,liquidity,archived_poi,run,created,cut,direction):
    if run is None or not 0<=run["start"]<run["available"]<=created<cut<=len(bars):
        raise ValueError("Missing or noncausal delivery run")
    start=run["start"]; origin=bars[0]["timestamp"]
    contacts=[]; post=set()
    for z in context:
        if z["formed"]>origin+created*MIN or z["direction"]!=direction: continue
        t=first_contact(bars,z,origin,start,cut)
        after=first_contact(bars,z,origin,created,cut)
        if after is not None: post.add(identity(z))
        if t is None: continue
        before,far=history.zone_state(z,origin+start*MIN) if z["formed"]<=origin+start*MIN else (False,False)
        contacts.append({"tf":z["tf"],"formed":z["formed"].isoformat(),"lower":z["lower"],"upper":z["upper"],
            "known_at_run_start":z["formed"]<=origin+start*MIN,
            "contact_before_run":before,"far_edge_before_run":far,
            "first_contact_in_run_to_decision":t,"phase":phase(t,start,created,cut),
            "first_contact_after_formation":after})
    if post!={identity(z) for z in archived_poi}:
        raise ValueError("Postformation POI identity mismatch")
    reclaims=[]
    for r in liquidity:
        pen,rec=r["penetration"],r["reclaim"]
        if not 0<=r["available"]<pen<=rec<=cut or r["available"]>created:
            raise ValueError("Invalid reclaim")
        reclaims.append({"name":r["name"],"available":r["available"],"penetration":pen,"reclaim":rec,
            "penetration_phase":phase(pen,start,created,cut),"reclaim_phase":phase(rec,start,created,cut)})
    # Existence comparisons, not selected causal sequence or entry conditions.
    pairs=[(r["reclaim"],z["first_contact_in_run_to_decision"]) for r in reclaims for z in contacts]
    return {"contacts":contacts,"reclaims":reclaims,
        "reclaim_before_poi":any(a<b for a,b in pairs),
        "poi_before_reclaim":any(b<a for a,b in pairs),
        "same_close_availability":any(a==b for a,b in pairs),
        "both_strictly_before_formation":any(max(a,b)<created for a,b in pairs),
        "both_strictly_before_decision":any(max(a,b)<cut for a,b in pairs)}

def build():
    rows=load(); history=ObservedHistory(rows)
    base,dates=index(json.loads(CONTEXT.read_text(encoding="utf-8")))
    delivery,ds=index(json.loads(DELIVERY.read_text(encoding="utf-8")))
    if set(base)!=set(delivery) or dates!=ds: raise ValueError("Cohort mismatch")
    days=[date.fromisoformat(d) for d in sorted(dates)]
    sessions={d:full_session(rows,d) for d in days}
    daily=daily_zones(list(sessions.values()))
    stats=Counter(); by_group={g:Counter() for g in ("linked","unlinked")}
    details=[]
    for i,day in enumerate(days):
        bars=contiguous(rows,start_for(day),END)
        if bars is None: raise ValueError("Missing evening prefix")
        origin=bars[0]["timestamp"]
        prior=sessions[days[i-1]] if i else None
        context=[{"tf":tf,"direction":g.direction,"lower":g.lower,"upper":g.upper,"formed":origin+formed*MIN}
            for tf,items in zones(bars).items() if tf in (5,15,60) for g,formed in items]
        context.extend(z for z in daily if z["formed"]<=origin)
        if prior:
            for tf in (15,60,240): context.extend(session_zones(prior,tf))
        records=[]
        for key in sorted(k for k in base if k[0]==day.isoformat()):
            _,tf,c,cut,direction=key
            r=base[key]; v=delivery[key]
            if v["selected_origin"] is not None or v["selected_cisd_level"] is not None: raise ValueError("Promoted delivery input")
            view=v["views"]["formation"]
            run=view["run"]
            result=review(bars,context,history,r["liquidity"],r["poi"],run,c,cut,direction)
            g=by_group["linked" if r["archived_linked"] else "unlinked"]
            for s in (stats,g):
                s["inversions"]+=1
                s["with_run_to_decision_contact"]+=bool(result["contacts"])
                s["with_contact_by_formation"]+=any(z["first_contact_in_run_to_decision"]<=c for z in result["contacts"])
                s["with_contact_strictly_before_formation"]+=any(z["first_contact_in_run_to_decision"]<c for z in result["contacts"])
                s["with_newly_included_preformation_contact"]+=any(z["first_contact_in_run_to_decision"]<=c and z["first_contact_after_formation"] is None for z in result["contacts"])
                s["with_reclaim"]+=bool(result["reclaims"])
                s["with_reclaim_by_formation"]+=any(x["reclaim"]<=c for x in result["reclaims"])
                for k in ("reclaim_before_poi","poi_before_reclaim","same_close_availability","both_strictly_before_formation","both_strictly_before_decision"):
                    s[k]+=result[k]
                states=[x["state"] for x in view["close_observations"].values()]
                s["with_any_cisd_level_strictly_before_decision_after_freeze"]+="strictly_before_decision" in states
                s["with_ordered_reclaim_poi_and_prior_cisd_level"]+=result["reclaim_before_poi"] and result["both_strictly_before_decision"] and "strictly_before_decision" in states and any(
                    a["reclaim"]<b["first_contact_in_run_to_decision"]<q["first_postfreeze_close"]<cut
                    for a in result["reclaims"] for b in result["contacts"] for q in view["close_observations"].values()
                    if q["state"]=="strictly_before_decision")
            records.append({"tf":tf,"created":c,"decision":cut,"direction":direction,"run_start":run["start"],
                "run_known_by":c,**result,"cisd_level_observations":view["close_observations"],
                "selected_model":None,"selected_poi":None,"selected_liquidity":None,"execution_authorized":False})
        details.append({"research_date":day.isoformat(),"records":records})
    return {"source_hashes":{"MNQ":sha256(DATA.read_bytes()).hexdigest(),"context":sha256(CONTEXT.read_bytes()).hexdigest(),"delivery":sha256(DELIVERY.read_bytes()).hexdigest()},
        "dates":len(days),"counts":dict(stats),"by_archived_link":{k:dict(v) for k,v in by_group.items()},
        "scope":"formation-frozen opposing body run, observed same-direction preexisting FVGs through decision, archived first recovery references and historical CISD level proxies",
        "run_origin_not_known_until_formation_freeze":True,"earlier_contacts_outside_run_not_exhaustively_classified":True,
        "pair_existence_not_selected_sequence":True,"same_close_intrabar_order_unknown":True,"source_rules_adjudicated":False,
        "raw_prices_published":False,"signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,separators=(",",":"))+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
