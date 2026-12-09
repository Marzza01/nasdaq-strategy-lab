"""Chronological Asia PM manual-review cohorts, not scenario classifications."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta, time
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT, DATA, load, contiguous, aggregate, OPEN, END, TFS
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_ifvg_events
from fede_2026_scenario_precedence import review_2026_session_opportunities

LOCAL=ROOT/"data/derived/fede_full_session"
JOIN=LOCAL/"asia_pm_evidence_join_inventory.json"
PRIVATE=LOCAL/"asia_pm_scenario_review_inventory.json"
PUBLIC=ROOT/"reports/fede_2026_asia_pm_scenario_review_summary_2026-12-08.json"

def inversion_key(day,tf,created,decision,side):
    if tf not in TFS or side not in (-1,1) or not 0<created<decision or not OPEN<=decision<END:
        raise ValueError("Invalid inversion identity")
    if created%tf or decision%tf:
        raise ValueError("Unaligned inversion clock")
    return day,tf,created,decision,side

def index_join(rows):
    result=defaultdict(list)
    seen=set()
    for r in rows:
        key=inversion_key(r["research_date"],r["ifvg_tf"],r["ifvg_created"],r["decision"],-r["side"])
        identity=key+(r["level"],)
        if identity in seen:
            raise ValueError("Duplicate joined association")
        seen.add(identity)
        if not 0<r["penetration"]<=r["reclaim"]<=r["decision"]:
            raise ValueError("Invalid sweep chronology")
        if r["execution_authorized"] or r["selected_poi"] is not None or r["selected_target"] is not None:
            raise ValueError("Unexpected selection")
        if any(r[m]!="unresolved" for m in ("m1","m2","m3")) or r["trade_already_taken"] is not None or r["day_conditions_good"] is not None:
            raise ValueError("Expected unadjudicated source")
        result[key].append(r)
    return result

def scan_day(day,bars,joined):
    if len(bars)!=END:
        raise ValueError("Incomplete evening prefix")
    output=defaultdict(list)
    found=set()
    for tf in TFS:
        for e in detect_ifvg_events(aggregate(bars,tf),tf):
            created=(e.created_index+1)*tf
            cut=(e.inverted_index+1)*tf
            if not OPEN<=cut<END:
                continue
            key=inversion_key(day,tf,created,cut,e.signal_direction)
            if key in found:
                raise ValueError("Duplicate inversion")
            found.add(key)
            refs=joined.get(key,[])
            output[cut].append({"tf":tf,"created":created,"direction":e.signal_direction,
                "lower":e.lower,"upper":e.upper,
                "linked_levels":[{"level":r["level"],"penetration":r["penetration"],"reclaim":r["reclaim"]}
                                 for r in sorted(refs,key=lambda r:r["level"])],
                "geometry_only":True,"model":None,"manual_evidence":None})
    batches=[]
    high=max(b["high"] for b in bars[:OPEN]);low=min(b["low"] for b in bars[:OPEN])
    for cut,items in sorted(output.items()):
        # At decision, only completed post-open bars; equal boundary has none.
        past=bars[OPEN:cut]
        hi=any(b["high"]>high for b in past)
        lo=any(b["low"]<low for b in past)
        batches.append({"decision":cut,"candidates":sorted(items,key=lambda x:(x["tf"],x["created"],x["direction"])),
            "opening_range_breach_by_decision":"both" if hi and lo else "high_only" if hi else "low_only" if lo else "neither",
            "m1":"unresolved","m2":"unresolved","m3":"unresolved",
            "day_conditions_good":None,"trade_already_taken":None,
            "review":review_2026_session_opportunities(m1="unresolved",m2="unresolved",m3="unresolved",
                day_conditions_good=None,trade_already_taken=None)})
    return batches,found

def build():
    rows=load()
    joined=index_join(json.loads(JOIN.read_text(encoding="utf-8")))
    dates=sorted({t.astimezone(NY).date()+timedelta(days=int(t.astimezone(NY).hour>=18))
                  for t in rows if t.astimezone(NY).hour!=17})
    counts=Counter(); by_tf=defaultdict(Counter); by_range=defaultdict(Counter)
    details=[]; found=set()
    for day in dates:
        bars=contiguous(rows,datetime.combine(day-timedelta(days=1),time(18),NY),END)
        if bars is None:
            raise ValueError("Incomplete expected prefix")
        batches,keys=scan_day(day.isoformat(),bars,joined)
        found.update(keys)
        counts["dates"]+=1
        counts["dates_with_inversions"]+=bool(batches)
        counts["dates_with_linked_inversions"]+=any(x["linked_levels"] for b in batches for x in b["candidates"])
        counts["dates_with_unlinked_inversions"]+=any(not x["linked_levels"] for b in batches for x in b["candidates"])
        counts["decision_batches"]+=len(batches)
        counts["multi_candidate_batches"]+=sum(len(b["candidates"])>1 for b in batches)
        counts["mixed_direction_batches"]+=sum(len({x["direction"] for x in b["candidates"]})>1 for b in batches)
        counts["batches_with_only_unlinked_inversions"]+=sum(all(not x["linked_levels"] for x in b["candidates"]) for b in batches)
        for b in batches:
            for x in b["candidates"]:
                linked=bool(x["linked_levels"])
                counts["inversions"]+=1
                counts["linked_inversions"]+=linked
                counts["unlinked_inversions"]+=not linked
                counts["linked_associations"]+=len(x["linked_levels"])
                counts["unlinked_before_any_opening_range_breach"]+=not linked and b["opening_range_breach_by_decision"]=="neither"
                by_tf[str(x["tf"])]["linked" if linked else "unlinked"]+=1
                by_range[b["opening_range_breach_by_decision"]]["linked" if linked else "unlinked"]+=1
        details.append({"research_date":day.isoformat(),"ny_session_open":bars[0]["timestamp"].astimezone(NY).isoformat(),
            "decision_batches":batches,"session_review_complete":False})
    if not set(joined)<=found:
        raise ValueError("Archived inversion missing in independent scan")
    return {"source_hashes":{"minute":sha256(DATA.read_bytes()).hexdigest(),"joined":sha256(JOIN.read_bytes()).hexdigest()},
        "counts":dict(counts),"by_tf":{k:dict(v) for k,v in sorted(by_tf.items())},
        "by_opening_range_breach":{k:dict(v) for k,v in sorted(by_range.items())},
        "scope":"all strict-close first inversions of current 18:00 prefix FVGs; 1m/5m/15m; independent of archived reclaim prefilter",
        "unlinked_does_not_mean_no_liquidity_or_m2":True,"opening_range_is_engineering_proxy":True,
        "ny_model_cutoffs_transferred_to_asia":False,"all_model_states_unresolved":True,
        "raw_prices_published":False,"signals":0,"backtest_trades":0},details

if __name__=="__main__":
    r,d=build()
    PRIVATE.write_text(json.dumps(d,indent=2)+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
