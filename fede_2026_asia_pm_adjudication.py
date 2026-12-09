"""Source-scoped manual review packets. Geometry is never a model classification."""
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT, DATA, load, MIN
from fede_2026_asia_pm_scenario_review import PRIVATE as SCENARIO, inversion_key
from fede_2026_asia_pm_unfiltered_context import PRIVATE as CONTEXT
from fede_2026_asia_pm_structure_context import PRIVATE as STRUCTURE
from fede_2026_asia_pm_multisession_htf import PRIVATE as HTF
from fede_2026_asia_pm_expanded_target_path import PRIVATE as PATHS, DEFINITIONS
from fede_2026_asia_pm_prior_htf import start_for

PUBLIC=ROOT/"reports/fede_2026_asia_pm_adjudication_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_adjudication_packets.json"
INPUTS={"scenario":SCENARIO,"context":CONTEXT,"structure":STRUCTURE,"htf":HTF,"path":PATHS}
REVIEW_FIELDS=("opening_manipulation","liquidity_selection","poi_reaction","htf_direction",
               "expansion","pullback","continuation","retracement","ifvg_invalidation",
               "target_selection","path_clarity","earlier_opportunity_status","day_suitable","trade_taken")
SOURCE_CONTRACT={
 "shared":["09:48-10:43","12:07-12:39"],
 "M1":["10:43-11:00","19:11-19:50"],
 "M2":["11:01-11:32","17:18-17:45"],
 "M3":["11:51-12:39","13:53-15:42"],
 "HTF":["13:28-13:53","19:11-19:30"],
 "precedence":["13:12-13:27","16:02-16:21","18:24-18:56","20:05-20:30"],
 "historical_path":["Day28 07:19-08:03","Day28 09:24-09:37","Day28 14:41-15:09"],
}

def index(days,kind):
    out={};dates=set()
    for d in days:
        day=d["research_date"]
        if day in dates:
            raise ValueError("Duplicate date")
        dates.add(day)
        entries=((b["decision"],x) for b in d["decision_batches"] for x in b["candidates"]) if kind=="scenario" else ((x["decision"],x) for x in d["records"])
        for cut,x in entries:
            key=inversion_key(day,x["tf"],x["created"],cut,x["direction"])
            if key in out:
                raise ValueError("Duplicate inversion")
            if x["model"] is not None or x.get("execution_authorized",False):
                raise ValueError("Unexpected promotion")
            out[key]=x
    return out,dates

def direction_set(values,direction):
    aligned=any(v==direction for v in values)
    opposed=any(v==-direction for v in values)
    return "conflict" if aligned and opposed else "aligned_only" if aligned else "opposed_only" if opposed else "neither"

def target_evidence(targets,paths,tf,created,origin,direction,lo,hi,close):
    a={t["price"]:t for t in targets}; b={t["price"]:t for t in paths}
    if len(a)!=len(targets) or len(b)!=len(paths) or set(a)!=set(b):
        raise ValueError("Target identity mismatch")
    trigger=(origin+created*MIN,-direction,lo,hi)
    result=[]
    for price,t in sorted(b.items()):
        if t["observed_unreached"]!=a[price]["all_observed_unreached"] or direction*(price-close)<=0:
            raise ValueError("Target state mismatch")
        same={}
        for scope,values in t["paths"].items():
            if values is None:
                same[scope]=None
                continue
            v=values[str(tf)]
            single={}
            for definition in DEFINITIONS:
                z=v["single_zone"][definition]
                if (z is not None)!=(v[definition]==1):
                    raise ValueError("Single zone identity mismatch")
                if z is None:
                    single[definition]="not_single"
                else:
                    zid=(datetime.fromisoformat(z["formed"]),z["direction"],z["lower"],z["upper"])
                    single[definition]="trigger" if zid==trigger else "other_zone"
            same[scope]=single
        result.append({"price":price,"observed_unreached":t["observed_unreached"],"same_tf_single_zone_identity":same})
    return result

def build():
    inputs={k:json.loads(p.read_text(encoding="utf-8")) for k,p in INPUTS.items()}
    indexed={k:index(v,k) for k,v in inputs.items()}
    base,dates=indexed["scenario"]
    if any(set(rows)!=set(base) or ds!=dates for rows,ds in indexed.values()):
        raise ValueError("Cohort identity mismatch")
    data=load()
    counts=Counter(); by_day=defaultdict(list); by_batch=Counter()
    for key,x in sorted(base.items(),key=lambda item:(item[0][0],item[0][3],item[0][1],item[0][2],item[0][4])):
        day,tf,created,cut,direction=key
        origin=start_for(date.fromisoformat(day)).astimezone(timezone.utc)
        bar=data[origin+(cut-1)*MIN]
        close=bar["close"];lo,hi=x["lower"],x["upper"]
        if not lo<hi or (close<=hi if direction==1 else close>=lo):
            raise ValueError("Historical inversion boundary mismatch")
        c=indexed["context"][0][key];s=indexed["structure"][0][key]
        h=indexed["htf"][0][key];p=indexed["path"][0][key]
        targets=target_evidence(c["targets"],p["targets"],tf,created,origin,direction,lo,hi,close)
        st=direction_set([v["at_decision"]["direction"] for v in s["configurations"].values()],direction)
        ht=direction_set([v["at_decision"]["direction"] for v in h["snapshots"].values()],direction)
        # Evidence flags are descriptive, never tests of source validity.
        counts["inversions"]+=1
        counts["structure_"+st]+=1
        counts["htf_"+ht]+=1
        counts["with_both_structure_and_htf_conflict"]+=st==ht=="conflict"
        counts["with_observed_unreached_target"]+=any(t["observed_unreached"] for t in targets)
        counts["with_prior_reclaim_observation"]+=bool(c["liquidity"])
        counts["with_poi_contact"]+=bool(c["poi"])
        counts["with_smt_prior_observation"]+="prior" in c["swing_smt"].values()
        for t in targets:
            if not t["observed_unreached"]:
                continue
            counts["unreached_target_prices"]+=1
            for scope,flags in t["same_tf_single_zone_identity"].items():
                if flags is None:
                    continue
                for definition,identity in flags.items():
                    counts[f"{scope}_{definition}_{identity}"]+=1
        by_batch[(day,cut)]+=1
        by_day[day].append({"tf":tf,"created":created,"decision":cut,"direction":direction,
            "trigger":{"lower":lo,"upper":hi,"historical_strict_close":True},
            "structure_observation":st,"htf_observation":ht,
            "archived_linked":c["archived_linked"],"liquidity_observations":len(c["liquidity"]),
            "poi_contacts":len(c["poi"]),"smt_states":c["swing_smt"],
            "targets":targets,"manual":{k:None for k in REVIEW_FIELDS},
            "manual_evidence_as_of":None,"selected_model":None,"execution_authorized":False})
    counts["decision_batches"]=len(by_batch)
    counts["multi_candidate_batches"]=sum(n>1 for n in by_batch.values())
    counts["manual_fields_unresolved"]=len(base)*len(REVIEW_FIELDS)
    packets=[{"research_date":day,"records":by_day[day],"session_review_complete":False} for day in sorted(dates)]
    return {"source_hashes":{k:sha256(p.read_bytes()).hexdigest() for k,p in INPUTS.items()},
        "minute_sha256":sha256(DATA.read_bytes()).hexdigest(),"source_contract":SOURCE_CONTRACT,
        "source_ids":{"definitive_2026":"IzV6U0RjU7k","historical_Day28":"NTnjdu_rwWI"},
        "counts":dict(counts),"dates":len(dates),
        "trigger_path_distinction":"strict historical close lies beyond trigger far edge; open segment toward directional target excludes trigger; path singles are other zones",
        "source_path_rule_adjudicated":False,"manual_review_only":True,"raw_prices_published":False,
        "signals":0,"backtest_trades":0},packets

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
