"""M3 destination FVG inventory and manual role review, no source promotion."""
from datetime import datetime,timedelta
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate,MIN
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs
from fede_day09_13_28_structural_review import completed
from fede_day28_pre_sweep_review import clock,price,evidence

PUBLIC=ROOT/"reports/fede_2026_m3_destination_poi_review_2026-12-09.json"
TFS=(1,2,3,5,15,30,60)

def observe(rows,lo,hi,side,start,end):
    near,far=(lo,hi) if side==1 else (hi,lo)
    xs=[b for b in rows if start<=b["timestamp"] and b["timestamp"]+MIN<=end]
    field="high" if side==1 else "low"
    def first(fn):
        return next(((b["timestamp"]+MIN).isoformat() for b in xs if fn(b)),None)
    return {"first_overlap":first(lambda b:b["low"]<=hi and b["high"]>=lo),
      "first_near_threshold":first(lambda b:side*(b[field]-near)>=0),
      "first_far_threshold":first(lambda b:side*(b[field]-far)>=0),
      "first_close_beyond_far":first(lambda b:side*(b["close"]-far)>0)}

def inventory(*,bars,decision,direction,tfs=TFS,point=None):
    cut=clock(decision)
    if type(direction) is not int or direction not in (-1,1):raise ValueError("Invalid direction")
    if not tfs or len(set(tfs))!=len(tfs) or any(type(t) is not int or t not in TFS for t in tfs):
        raise ValueError("Invalid timeframes")
    rows,_=completed(bars,1,cut)
    base=rows[0]["timestamp"]
    if rows[-1]["timestamp"]+MIN!=cut:raise ValueError("Completed minute cutoff required")
    # Fixed UTC hour-aligned origin to avoid accidental bucket shifts.
    if base.minute or base.second or base.microsecond:raise ValueError("Hour aligned origin required")
    if point is not None:point=price(point)
    close=rows[-1]["close"];zones=[]
    for tf in tfs:
        n=len(rows)//tf*tf
        if not n:continue
        for g in detect_fvgs(aggregate(rows[:n],tf),tf):
            formed=base+(g.created_index+1)*tf*MIN
            lo,hi=g.lower,g.upper
            ahead=direction*((lo if direction==1 else hi)-close)>0
            approach=observe(rows,lo,hi,direction,formed,cut)
            mitigation=observe(rows,lo,hi,-g.direction,formed,cut)
            rel=None if point is None else "contains" if lo<=point<=hi else "above" if lo>point else "below"
            zones.append({"id":f"{tf}:{formed.isoformat()}:{g.direction}","tf":tf,"direction":g.direction,
                "formed_at":formed.isoformat(),"lower":lo,"upper":hi,"ahead":ahead,
                "relation_to_point":rel,"destination_approach":approach,"native_return_geometry":mitigation,
                "unreached_ahead":ahead and approach["first_near_threshold"] is None and approach["first_overlap"] is None})
    return rows,zones

def review(*,bars,decision,direction,selections,point=None,tfs=TFS):
    cut=clock(decision);rows,zones=inventory(bars=bars,decision=cut,direction=direction,tfs=tfs,point=point)
    if not isinstance(selections,dict) or set(selections)-{"reaction","destination"}:raise ValueError("Unknown role")
    byid={z["id"]:z for z in zones};roles={};blockers=[]
    for role in ("reaction","destination"):
        sel=selections.get(role)
        if sel is None:
            roles[role]=None;blockers.append(role+"_unresolved");continue
        av=evidence(sel,cut,("zone_id","selected_at","rationale"))
        if sel["zone_id"] not in byid:raise ValueError("Selected zone not in completed inventory")
        z=byid[sel["zone_id"]];formed=datetime.fromisoformat(z["formed_at"]);chosen=clock(sel["selected_at"])
        if not formed<=chosen<=av:raise ValueError("Invalid selection chronology")
        if not isinstance(sel["rationale"],str) or not sel["rationale"].strip():raise ValueError("Rationale required")
        if av>chosen:blockers.append(role+"_retrospective_selection_evidence")
        if (chosen-rows[0]["timestamp"])%MIN:blockers.append(role+"_unaligned_selection_clock")
        pre=observe(rows,z["lower"],z["upper"],direction if role=="destination" else -z["direction"],formed,chosen)
        post=observe(rows,z["lower"],z["upper"],direction if role=="destination" else -z["direction"],chosen,cut)
        at_choice=next((b["close"] for b in rows if b["timestamp"]+MIN==chosen),None)
        if role=="destination":
            near=z["lower"] if direction==1 else z["upper"]
            if at_choice is None or direction*(near-at_choice)<=0:blockers.append("destination_not_strictly_ahead_at_selection")
            if pre["first_near_threshold"] or pre["first_overlap"]:blockers.append("destination_previously_reached")
            if not z["unreached_ahead"]:blockers.append("destination_not_unreached_ahead_at_cutoff")
        elif z["native_return_geometry"]["first_overlap"] is None:
            blockers.append("reaction_contact_unobserved")
        roles[role]={"zone":z,"selection_at":chosen.isoformat(),"evidence_available":av.isoformat(),
          "evidence_ref":sel["evidence_ref"],"rationale":sel["rationale"],"through_selection":pre,"after_selection":post}
    if all(roles.values()) and roles["reaction"]["zone"]["id"]==roles["destination"]["zone"]["id"]:
        blockers.append("same_zone_selected_for_both_roles")
    return {"roles":roles,"inventory_count":len(zones),"blockers":blockers,
      "status":"manual_geometry_consistent" if not blockers else "review_required",
      "source_poi_selected":False,"source_trigger_selected":None,"source_tp_selected":None,
      "source_reach_rule_confirmed":False,"source_2026_rule_confirmed":False,"execution_authorized":False}

def case_summary(bars,cut,point):
    rows,zones=inventory(bars=bars,decision=cut,direction=1,point=point)
    def label(t):return datetime.fromisoformat(t).astimezone(NY).strftime("%Y-%m-%d %H:%M") if t else None
    candidates=[z for z in zones if z["unreached_ahead"]]
    summary={str(tf):{"formed":sum(z["tf"]==tf for z in zones),"ahead":sum(z["tf"]==tf and z["ahead"] for z in zones),
      "unreached_ahead":sum(z["tf"]==tf for z in candidates)} for tf in TFS}
    matches=[{"tf":z["tf"],"direction":z["direction"],"formed_ny":label(z["formed_at"]),
      "point_relation":z["relation_to_point"]} for z in candidates]
    return {"minute_count":len(rows),"by_tf":summary,"candidates":matches,
      "containing_upper_reference":[m for m in matches if m["point_relation"]=="contains"],
      "total_unreached_ahead":len(candidates),"source_selected_zone":None}

def build():
    start=datetime(2026,8,19,18,tzinfo=NY);morning=datetime(2026,8,20,8,tzinfo=NY)
    cut=datetime(2026,8,20,9,55,tzinfo=NY)
    paths={sym:DATA.with_name(sym+"_1m_sample.csv") for sym in ("NQ","MNQ")}
    syms={}
    for sym,p in paths.items():
        rows=load(p);full=contiguous(rows,start,955);short=contiguous(rows,morning,115)
        if full is None or short is None:raise ValueError("Incomplete source-case prefix")
        if full[-115:]!=short:raise ValueError("Morning prefix mismatch")
        point=short[108]["high"]
        syms[sym]={"session_prefix":case_summary(full,cut,point),"morning_prefix":case_summary(short,cut,point)}
    names=("fede_2026_m3_poi_target_crosscheck_2026-12-08.json","fede_2026_target_drawing_reconciliation_2026-12-09.json")
    return {"source_id":"IzV6U0RjU7k","case_date":"2026-08-20","context_cut_ny":"09:55",
      "input_hashes":{k:sha256(v.read_bytes()).hexdigest() for k,v in paths.items()},
      "source_report_hashes":{n:sha256((ROOT/"reports"/n).read_bytes()).hexdigest() for n in names},
      "symbols":syms,"reaction_zone_reference":"5m available 08:55, contact 09:53 bar (previous crosscheck)",
      "upper_point_reference":"09:48 1m high candidate","native_30s_data_verified":False,
      "source_destination_selected":None,"source_reaction_selected":None,"source_trigger_selected":None,"source_tp_selected":None,
      "complete_session_prefix_not_complete_historical_inventory":True,"source_rule_confirmed":False,
      "raw_prices_published":False,"signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
