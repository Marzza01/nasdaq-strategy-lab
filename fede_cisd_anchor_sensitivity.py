"""Compare existing anchor observations, not a CISD detector."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import csv
import hashlib
import json
from math import isfinite
from pathlib import Path

ROOT=Path(__file__).resolve().parent
ANCHORS=ROOT/"reports/fede_b2026_ob_breaker_anchor_lifecycle_2026-12-03.csv"
CHRON=ROOT/"reports/fede_b2026_priority_chronology_audit_2026-11-30.csv"
OUTPUT=ROOT/"reports/fede_cisd_anchor_sensitivity_2026-12-08.json"
VARIANTS={"last_opposite_close","first_opposite_open","last_opposite_open","next_completed_candle_open"}

def stamp(x):
    t=datetime.fromisoformat(x)
    if t.utcoffset() is None:
        raise ValueError("Timezone-aware timestamp required")
    return t

def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def compare(rows,chron):
    events={r["event_id"]:r for r in chron}
    if len(events)!=len(chron):
        raise ValueError("Duplicate event")
    groups=defaultdict(list)
    for r in rows:
        groups[(r["event_id"],int(r["review_timeframe_minutes"]))].append(r)
    result=[]
    for (eid,tf),group in sorted(groups.items()):
        if len(group)!=4 or {r["anchor_variant"] for r in group}!=VARIANTS or tf not in (1,5):
            raise ValueError("Missing or duplicate anchor variant")
        c=events[eid]
        pen,reclaim,decision=map(stamp,(c["penetration_available_at_et"],c["reclaim_available_at_et"],c["ifvg_available_at_et"]))
        if not pen<=reclaim<=decision:
            raise ValueError("Invalid event chronology")
        records={}
        for r in group:
            freeze=stamp(r["freeze_et"])
            avail=stamp(r["candidate_available_et"])
            if (stamp(r["decision_et"])!=decision or r["sweep_group_id"]!=c["sweep_group_id"]
                or r["candidate_direction"]!=c["candidate_trade_direction"]
                or freeze!=pen-timedelta(minutes=1)
                or not stamp(r["candidate_series_start_et"])<avail<=freeze):
                raise ValueError("Anchor event identity/chronology mismatch")
            if r["source_cisd_anchor_adjudication"] or r["eligible_for_trade_signal"]!="False":
                raise ValueError("Unexpected source adjudication")
            level=float(r["anchor_level"]) if r["anchor_level"] else None
            first=stamp(r["first_close_beyond_available_et"]) if r["first_close_beyond_available_et"] else None
            post=stamp(r["first_postfreeze_close_beyond_available_et"]) if r["first_postfreeze_close_beyond_available_et"] else None
            if level is not None and (not isfinite(level) or level<=0):
                raise ValueError("Invalid anchor price")
            if level is None and (first or post):
                raise ValueError("Unavailable anchor with close")
            if first and not avail<first<=decision:
                raise ValueError("Noncausal first close")
            if post and (first is None or not freeze<post<=decision or first>post):
                raise ValueError("Noncausal postfreeze close")
            if first and first>freeze and first!=post:
                raise ValueError("Inconsistent first postfreeze close")
            status=("level_unavailable" if level is None else "postfreeze_close_beyond" if post else "no_postfreeze_close_beyond_by_decision")
            if status!=r["anchor_status"]:
                raise ValueError("Inconsistent anchor status")
            phase=("unavailable" if level is None else "not_observed" if post is None
                   else "before_reclaim" if post<reclaim else "same_reclaim_availability" if post==reclaim else "after_reclaim")
            records[r["anchor_variant"]]={"level":level,"first_close":r["first_close_beyond_available_et"] or None,
                "first_postfreeze_close":r["first_postfreeze_close_beyond_available_et"] or None,
                "first_close_by_freeze":bool(first and first<=freeze),"postfreeze_phase":phase}
        close=records["last_opposite_close"]["level"]
        nextopen=records["next_completed_candle_open"]["level"]
        result.append({"event_id":eid,"sweep_group_id":c["sweep_group_id"],"review_tf_minutes":tf,
            "decision_et":c["ifvg_available_at_et"],"reclaim_et":c["reclaim_available_at_et"],
            "anchors":records,"next_open_minus_last_close":None if nextopen is None or close is None else nextopen-close,
            "different_postfreeze_observations":len({v["first_postfreeze_close"] for v in records.values() if v["level"] is not None})>1,
            "selected_anchor":None,"cisd_confirmed":False,"execution_authorized":False})
    return result

def build():
    rows,chron=read(ANCHORS),read(CHRON)
    cases=compare(rows,chron)
    flat=[x for c in cases for x in c["anchors"].values()]
    return {"source_hashes":{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (ANCHORS,CHRON)},
        "summary":{"anchor_rows":len(flat),"event_timeframe_groups":len(cases),
        "event_variants":len({c["event_id"] for c in cases}),"unique_sweeps":len({c["sweep_group_id"] for c in cases}),
        "close_next_open_differ":sum(c["next_open_minus_last_close"] not in (0,None) for c in cases),
        "close_next_open_unavailable":sum(c["next_open_minus_last_close"] is None for c in cases),
        "different_postfreeze_observations":sum(c["different_postfreeze_observations"] for c in cases),
        "first_close_by_freeze":sum(x["first_close_by_freeze"] for x in flat),
        "postfreeze_phase_counts":dict(Counter(x["postfreeze_phase"] for x in flat))},
        "cases":cases,"canonical_anchor_confirmed":False,"invalidation_expiry_confirmed":False,
        "definitive_2026_rule_confirmed":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    r=build()
    OUTPUT.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r["summary"]))
