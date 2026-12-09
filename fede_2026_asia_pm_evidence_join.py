"""Join archived Asia PM observations by exact association identity, never select trades."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT, DATA, OPEN, END

LOCAL=ROOT/"data/derived/fede_full_session"
PUBLIC=ROOT/"reports/fede_2026_asia_pm_evidence_join_summary_2026-12-08.json"
PRIVATE=LOCAL/"asia_pm_evidence_join_inventory.json"
INPUTS={
 "base":"asia_pm_candidate_inventory.json",
 "fixed_smt":"asia_pm_smt_inventory.json",
 "swing_smt":"asia_pm_smt_swings_inventory.json",
 "current_poi":"asia_pm_poi_targets_inventory.json",
 "prior_htf":"asia_pm_prior_htf_inventory.json",
}
CONFIGS={(tf,w) for tf in (1,5,15) for w in (2,3,5)}

def put(out,key,value):
    if key in out:
        raise ValueError("Duplicate association identity")
    out[key]=value

def index(kind,days):
    result={}
    seen=set()
    for day in days:
        d=day["research_date"]
        if d in seen:
            raise ValueError("Duplicate date")
        seen.add(d)
        if kind=="base":
            for l in day["levels"]:
                if not l["reclaim_in_source_window"]:
                    continue
                for x in l["pairs"]:
                    key=(d,l["level"],x["tf"],x["created_available_minute"],x["inverted_available_minute"])
                    put(result,key,(l,x))
        elif kind=="fixed_smt":
            for l in day["observations"]:
                for x in l["pairs"]:
                    put(result,(d,l["level"],x["tf"],x["created"],x["decision"]),(l,x))
        elif kind=="swing_smt":
            configs=set()
            for c in day["configurations"]:
                cfg=(c["tf"],c["width"])
                if cfg in configs:
                    raise ValueError("Duplicate swing config")
                configs.add(cfg)
                for l in c["records"]:
                    for x in l["pairs"]:
                        key=(d,l["level"],x["tf"],x["created"],x["decision"])
                        put(result.setdefault(key,{}),cfg,(l,x,c["available"]))
            if configs!=CONFIGS:
                raise ValueError("Missing swing config")
        elif kind in ("current_poi","prior_htf"):
            for r in day["records"]:
                put(result,(d,r["level"],r["ifvg_tf"],r["ifvg_created"] if kind=="current_poi" else r["created"],r["decision"]),r)
        else:
            raise ValueError("Unknown inventory")
    return result,seen

def merged_targets(current,prior):
    grouped=defaultdict(list)
    for kind,targets in (("current",current),("prior",prior)):
        seen=set()
        for t in targets:
            price=t["price"]
            if price in seen:
                raise ValueError("Duplicate target price in source")
            seen.add(price)
            refs=t["references"] if kind=="current" else t["refs"]
            if not refs:
                raise ValueError("Empty provenance")
            flags=[r["reached_since_available" if kind=="current" else "reached_in_observed_bars"] for r in refs]
            if any(type(f) is not bool for f in flags):
                raise ValueError("Invalid reach flag")
            flag=t["all_references_unreached" if kind=="current" else "all_observed_unreached"]
            if flag!=all(not f for f in flags):
                raise ValueError("Inconsistent target lifecycle")
            grouped[price].append({"source":kind,"references":refs,"unreached":flag,
                "path":t.get("path") if kind=="current" else None})
    return [{"price":price,"sources":sources,
        "all_observed_unreached":all(s["unreached"] for s in sources),
        "has_current_path_review":any(s["path"] is not None for s in sources)}
        for price,sources in sorted(grouped.items())]

def join(inputs):
    indexed={k:index(k,v) for k,v in inputs.items()}
    if set(indexed)!=set(INPUTS):
        raise ValueError("Missing inventory")
    base,dates=indexed["base"]
    for k,(rows,ds) in indexed.items():
        if set(rows)!=set(base) or ds!=dates:
            raise ValueError("Association or date mismatch: "+k)
    out=[]
    for key,(l,x) in sorted(base.items()):
        d,name,tf,created,cut=key
        pen,rec,side=l["penetration"],l["reclaim"],l["side"]
        if not 0<=pen<=rec<cut<END or not OPEN<=rec+1 or not 0<created<cut:
            raise ValueError("Invalid base chronology")
        if x["same_availability_as_reclaim"]!=(rec+1==cut):
            raise ValueError("Base same-time mismatch")
        if l["source_confirmed"]:
            raise ValueError("Unexpected source promotion")
        fl,fx=indexed["fixed_smt"][0][key]
        cur=indexed["current_poi"][0][key]
        prior=indexed["prior_htf"][0][key]
        if (fl["side"],fl["penetration"],fl["reclaim"])!=(side,pen+1,rec+1):
            raise ValueError("Fixed SMT event mismatch")
        if (cur["direction"],cur["penetration_bar"])!=(-side,pen) or (prior["direction"],prior["penetration"])!=(-side,pen):
            raise ValueError("POI event mismatch")
        if any(r["execution_authorized"] or r["selected_poi"] is not None or r["selected_target"] is not None for r in (cur,prior)):
            raise ValueError("Unexpected POI promotion")
        if fl["execution_authorized"] or fl["manual_smt_direction"] is not None:
            raise ValueError("Unexpected SMT promotion")
        swing=indexed["swing_smt"][0][key]
        if set(swing)!=CONFIGS:
            raise ValueError("Missing swing association config")
        states={}
        for cfg,(sl,sx,known) in sorted(swing.items()):
            if (sl["side"],sl["penetration"],sl["reclaim"])!=(side,pen+1,rec+1):
                raise ValueError("Swing event mismatch")
            for e in sx["matched"]:
                if not pen+1<=e["available_minute"]<=cut or e["strictly_before_decision"]!=(e["available_minute"]<cut):
                    raise ValueError("Noncausal swing evidence")
            expected=("unavailable" if not known else "prior" if any(e["strictly_before_decision"] for e in sx["matched"])
                      else "same_only" if sx["matched"] else "not_observed")
            if sx["state"]!=expected or (not known and sx["matched"]):
                raise ValueError("Inconsistent swing state")
            states[f"{cfg[0]}m_w{cfg[1]}"]=sx["state"]
        targets=merged_targets(cur["targets"],prior["targets"])
        pois=cur["pois"]; old=prior["prior_poi_contacts"]
        fixed=fx["states"]["NQ_ES"]
        if fixed not in ("first_only","second_only","both","neither","unavailable"):
            raise ValueError("Invalid fixed state")
        known=set(fl["reference_available"])
        firsts=fl["first_breach_available"]
        a,b=(firsts[s] is not None and firsts[s]<=cut for s in ("NQ","ES"))
        expected_fixed=("unavailable" if not {"NQ","ES"}<=known else
                        "both" if a and b else "first_only" if a else "second_only" if b else "neither")
        if fixed!=expected_fixed:
            raise ValueError("Inconsistent fixed state at decision")
        out.append({"research_date":d,"level":name,"ifvg_tf":tf,"ifvg_created":created,"decision":cut,
            "side":side,"penetration":pen+1,"reclaim":rec+1,
            "fixed_smt_state":fixed,"swing_states":states,
            "current_poi_contact":bool(pois),"prior_poi_contact":bool(old),
            "current_first_contact":any(z["first_touch_in_event"] for z in pois),
            "prior_first_observed_contact":any(z["first_observed_contact_in_event"] for z in old),
            "targets":targets,"selected_poi":None,"selected_target":None,
            "m1":"unresolved","m2":"unresolved","m3":"unresolved",
            "day_conditions_good":None,"trade_already_taken":None,
            "execution_authorized":False})
    return out

def summarize(rows):
    c=Counter()
    inv=defaultdict(list)
    sweeps=defaultdict(list)
    for r in rows:
        fixed=r["fixed_smt_state"] in ("first_only","second_only")
        swing="prior" in r["swing_states"].values()
        poi=r["current_poi_contact"] or r["prior_poi_contact"]
        unreached=[t for t in r["targets"] if t["all_observed_unreached"]]
        single=any(s["path"] is not None and s["path"][str(r["ifvg_tf"])]["untouched"]==1
                   for t in unreached for s in t["sources"])
        c["associations"]+=1
        c["current_or_prior_poi"]+=poi
        c["both_poi_inventories"]+=r["current_poi_contact"] and r["prior_poi_contact"]
        c["any_first_observed_poi_contact"]+=r["current_first_contact"] or r["prior_first_observed_contact"]
        c["fixed_and_swing_observed"]+=fixed and swing
        c["fixed_only_observed"]+=fixed and not swing
        c["swing_only_observed"]+=swing and not fixed
        c["swing_prior_fixed_unavailable"]+=swing and r["fixed_smt_state"]=="unavailable"
        c["swing_prior_fixed_known_not_one_sided"]+=swing and r["fixed_smt_state"] in ("both","neither")
        c["unreached_merged_target"]+=bool(unreached)
        c["merged_target_price_associations"]+=len(r["targets"])
        c["merged_unreached_target_price_associations"]+=len(unreached)
        c["shared_target_prices"]+=sum(len(t["sources"])==2 for t in r["targets"])
        c["shared_target_reach_disagreement"]+=sum(len(t["sources"])==2 and len({s["unreached"] for s in t["sources"]})>1 for t in r["targets"])
        c["prior_only_unreached_without_path"]+=sum(not t["has_current_path_review"] for t in unreached)
        c["poi_unreached_and_swing_prior"]+=poi and bool(unreached) and swing
        c["poi_unreached_swing_prior_and_fixed"]+=poi and bool(unreached) and swing and fixed
        c["poi_unreached_swing_prior_single_untouched_current_path"]+=poi and bool(unreached) and swing and single
        inv[(r["research_date"],r["side"],r["ifvg_tf"],r["ifvg_created"],r["decision"])].append(r)
        sweeps[(r["research_date"],r["side"],r["penetration"],r["reclaim"])].append(r)
    c["distinct_inversions"]=len(inv)
    c["paired_sweep_clocks"]=len(sweeps)
    c["inversions_with_multiple_level_references"]=sum(len(v)>1 for v in inv.values())
    c["paired_sweep_clocks_with_tied_earliest_associations"]=sum(sum(r["decision"]==min(x["decision"] for x in v) for r in v)>1 for v in sweeps.values())
    return dict(c)

def build():
    paths={k:LOCAL/v for k,v in INPUTS.items()}
    inputs={k:json.loads(p.read_text(encoding="utf-8")) for k,p in paths.items()}
    rows=join(inputs)
    return {"input_artifact_sha256":{k:sha256(p.read_bytes()).hexdigest() for k,p in paths.items()},
        "counts":summarize(rows),"scope":"exact archived association join; no independent OHLC recomputation",
        "overlap_is_not_methodology_gate":True,"missing_smt_is_not_negative_evidence":True,
        "all_model_states_unresolved":True,"raw_prices_published":False,"signals":0,"backtest_trades":0},rows

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
