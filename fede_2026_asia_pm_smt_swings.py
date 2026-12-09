"""Asia PM sensitivity of causal NQ/ES pivot-break observations around MNQ events."""
from collections import Counter
from datetime import datetime, timedelta, time
from hashlib import sha256
import json

from fede_2026_asia_pm_candidates import ROOT, DATA, load, contiguous, aggregate, inspect_day, OPEN, END
from fede_2026_source_schedule import NY
from fede_smt_pivot_audit import scan_aligned_segment

TFS=(1,5,15)
WIDTHS=(2,3,5)
PUBLIC=ROOT/"reports/fede_2026_asia_pm_smt_swings_summary_2026-12-08.json"
PRIVATE=ROOT/"data/derived/fede_full_session/asia_pm_smt_swings_inventory.json"

def scanner_bars(bars,tf):
    return [{"t":b["timestamp"],"o":b["open"],"h":b["high"],"l":b["low"],"c":b["close"]}
            for b in aggregate(bars,tf)]

def interval_events(events, origin, penetration, decision, side):
    """Only observations available by the decision; equal cutoff remains ambiguous."""
    if not 0<=penetration<=decision<END:
        raise ValueError("Invalid event cutoffs")
    wanted="high" if side==1 else "low"
    matched=[]
    for e in events:
        dt=datetime.fromisoformat(e["available_at_utc"])
        delta=(dt-origin).total_seconds()/60
        if not penetration<=delta<=decision:
            continue
        if delta!=int(delta):
            raise ValueError("Nonminute availability")
        if e["pivot_side"]==wanted:
            matched.append({"available_minute":int(delta),"swept_market":e["swept_market"],
                "side":wanted,"nq_pivot":e["nq_reference_pivot_utc"],"es_pivot":e["es_reference_pivot_utc"],
                "pivot_gap_minutes":e["reference_pivot_time_gap_minutes"],
                "strictly_before_decision":delta<decision})
    return matched

def inspect(prefixes,levels,day):
    origin=prefixes["MNQ"][0]["timestamp"]
    output=[]
    for tf in TFS:
        for width in WIDTHS:
            known=prefixes["NQ"] is not None and prefixes["ES"] is not None
            events=[]
            if known:
                result=scan_aligned_segment(scanner_bars(prefixes["NQ"],tf),
                    scanner_bars(prefixes["ES"],tf),tf,width,width,day)
                events=result["events"]
            records=[]
            for l in levels:
                if not l["reclaim_in_source_window"]:
                    continue
                pen=l["penetration"]+1
                rec=l["reclaim"]+1
                pairs=[]
                for p in l["pairs"]:
                    cut=p["inverted_available_minute"]
                    matched=interval_events(events,origin,pen,cut,l["side"]) if known else []
                    strict=[e for e in matched if e["strictly_before_decision"]]
                    pairs.append({"tf":p["tf"],"created":p["created_available_minute"],"decision":cut,
                        "matched":matched,"state":"unavailable" if not known else "prior" if strict else "same_only" if matched else "not_observed",
                        "exact_pivot_time_prior":any(e["pivot_gap_minutes"]==0 for e in strict),
                        "within_one_tf_prior":any(e["pivot_gap_minutes"]<=tf for e in strict)})
                records.append({"level":l["level"],"side":l["side"],"penetration":pen,"reclaim":rec,"pairs":pairs})
            output.append({"tf":tf,"width":width,"available":known,"records":records})
    return output

def build():
    paths={s:DATA.with_name(s+"_1m_sample.csv") for s in ("MNQ","NQ","ES")}
    data={s:load(p) for s,p in paths.items()}
    dates=sorted({t.astimezone(NY).date()+timedelta(days=int(t.astimezone(NY).hour>=18))
                  for t in data["MNQ"] if t.astimezone(NY).hour!=17})
    stats={f"{tf}m_w{w}":Counter() for tf in TFS for w in WIDTHS}
    union=Counter()
    details=[]
    for i,day in enumerate(dates):
        start=datetime.combine(day-timedelta(days=1),time(18),NY)
        prev=datetime.combine(dates[i-1]-timedelta(days=1),time(18),NY) if i else None
        prefixes={s:contiguous(data[s],start,END) for s in data}
        if prefixes["MNQ"] is None:
            continue
        prior=contiguous(data["MNQ"],prev,1380) if prev else None
        levels=inspect_day(prefixes["MNQ"],prior)
        results=inspect(prefixes,levels,day.isoformat())
        by_pair={}
        for config in results:
            k=f'{config["tf"]}m_w{config["width"]}'
            c=stats[k]
            c["complete_dates"]+=config["available"]
            for r in config["records"]:
                for x in r["pairs"]:
                    c["associations"]+=1
                    c[x["state"]]+=1
                    c["exact_pivot_time_prior"]+=x["exact_pivot_time_prior"]
                    c["within_one_tf_prior"]+=x["within_one_tf_prior"]
                    key=(r["level"],r["side"],x["tf"],x["created"],x["decision"])
                    by_pair.setdefault(key,[]).append(x["state"])
        for states in by_pair.values():
            if len(states)!=len(TFS)*len(WIDTHS):
                raise ValueError("Missing config")
            union["associations"]+=1
            union["any_prior"]+="prior" in states
            union["all_prior"]+=all(s=="prior" for s in states)
            union["all_unavailable"]+=all(s=="unavailable" for s in states)
            union["mixed_prior"]+="prior" in states and not all(s=="prior" for s in states)
            union["same_only_any_no_prior"]+="same_only" in states and "prior" not in states
            union["none_observed_all"]+=all(s=="not_observed" for s in states)
        details.append({"research_date":day.isoformat(),"configurations":results})
    return {"source_hashes":{s:sha256(p.read_bytes()).hexdigest() for s,p in paths.items()},
        "dates":len(details),"configuration_counts":{k:dict(v) for k,v in stats.items()},
        "association_sensitivity":dict(union),
        "scope":"MNQ reclaim/IFVG associations; NQ/ES latest confirmed strict pivots; first emitted one-sided break per pivot pair/side/market; 18:00-21:30 complete prefixes",
        "same_side_only":True,"same_availability_not_ordering_proof":True,
        "whole_prefix_coverage_is_offline_filter":True,"pivot_matching_adjudicated":False,
        "direction_adjudicated":False,"objective_expiry_adjudicated":False,
        "definitive_2026_smt_confirmed":False,"raw_prices_published":False,
        "signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
