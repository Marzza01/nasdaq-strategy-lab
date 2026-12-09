"""Join causal liquidity evidence without ranking or selecting trading targets."""
from collections import defaultdict
import csv
from datetime import datetime
import hashlib
import json
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
SOURCES = (
    "fede_b2026_target_inventory_2026-12-03.csv",
    "fede_b2026_daily_fvg_event_context_2026-12-03.csv",
    "fede_b2026_daily_fvg_event_summary_2026-12-03.csv",
    "fede_htf_swing_review_2026-12-03.json",
)
OUTPUT = REPORTS / "fede_b2026_liquidity_hierarchy_inventory_2026-12-08.json"


def timestamp(value):
    t = datetime.fromisoformat(value)
    if t.utcoffset() is None:
        raise ValueError("Timezone-aware timestamps required")
    return t


def price(value):
    n = float(value)
    if not isfinite(n) or n <= 0:
        raise ValueError("Invalid price")
    return n


def combine(targets, zones, daily_summary, swings):
    primary = [r for r in targets if r["is_primary_variant"] == "True" and r["selected_proxy"] == "True"]
    if len(primary) != 6 or len({r["sweep_group_id"] for r in primary}) != 6:
        raise ValueError("Expected six unique primary sweep events")
    result = []
    for base in sorted(primary, key=lambda r:r["decision_et"]):
        e = base["event_id"]
        cutoff = timestamp(base["decision_et"])
        current = price(base["ifvg_close"])
        proxy = price(base["target_price"])
        direction = base["direction"]
        if direction not in ("long","short"):
            raise ValueError("Unknown direction")
        sign = 1 if direction == "long" else -1
        def favorable(x):
            return sign * (x-current) > 0
        if not favorable(proxy):
            raise ValueError("Proxy outside direction")
        levels = defaultdict(list)
        for r in targets:
            if r["event_id"] != e:
                continue
            x = price(r["target_price"])
            if timestamp(r["decision_et"]) != cutoff or price(r["ifvg_close"]) != current or r["direction"] != direction or not favorable(x):
                raise ValueError("Prior-period target identity mismatch")
            levels[x].append({"kind":"prior_period_level","label":r["target_name"],
                              "touched_in_observed_session":r["target_touched_before_ifvg"]=="True"})
        htf = [r for r in swings if r["event_id"] == e]
        if len(htf)!=6 or {(r["timeframe_minutes"],r["pivot_width"]) for r in htf}!={(t,w) for t in (15,60,240) for w in (1,2)}:
            raise ValueError("Incomplete HTF inventory")
        for r in htf:
            if timestamp(r["decision_cutoff"]) != cutoff or r["sweep_group_id"] != base["sweep_group_id"]:
                raise ValueError("HTF event identity mismatch")
            side = "high" if sign == 1 else "low"
            for z in r["at_decision"][side]:
                x = price(z["price"])
                if not timestamp(z["pivot_et"]) < timestamp(z["available_et"]) <= cutoff:
                    raise ValueError("Future or invalid HTF pivot")
                if favorable(x):
                    levels[x].append({"kind":"htf_pivot_candidate","side":side,
                                      "tf_minutes":r["timeframe_minutes"],"pivot_width":r["pivot_width"],
                                      "pivot_et":z["pivot_et"],"available_et":z["available_et"],
                                      "touched_in_observed_session":None})
        ds = [r for r in daily_summary if r["event_id"]==e]
        if len(ds)!=1 or timestamp(ds[0]["decision_et"])!=cutoff:
            raise ValueError("Daily summary identity mismatch")
        mnq = [z for z in zones if z["event_id"]==e and z["symbol"]=="MNQ"]
        if len(mnq)!=int(ds[0]["candidate_daily_fvg_count_mnq"]) or len({z["daily_fvg_id"] for z in mnq})!=len(mnq):
            raise ValueError("Daily inventory count mismatch")
        intervals = []
        for z in sorted(mnq,key=lambda x:x["daily_fvg_id"]):
            if timestamp(z["decision_et"])!=cutoff or timestamp(z["formed_at_et"])>cutoff:
                raise ValueError("Future or mismatched Daily FVG")
            lo,hi=price(z["lower"]),price(z["upper"])
            if lo>=hi:
                raise ValueError("Invalid FVG interval")
            ahead=favorable(lo) and favorable(hi)
            pathlo,pathhi=sorted((current,proxy))
            intersection=max(0.0,min(hi,pathhi)-max(lo,pathlo))
            intervals.append({"id":z["daily_fvg_id"],"lower":lo,"upper":hi,
                "formed_at_et":z["formed_at_et"],"direction":z["direction"],
                "entirely_ahead":ahead,"positive_overlap_with_proxy_path":intersection>0,
                "overlap_points":intersection,"lifecycle_adjudicated":False})
        point_rows=[{"price":x,"distance_points":abs(x-current),
            "strictly_before_proxy":sign*(proxy-x)>0,"references":refs}
            for x,refs in sorted(levels.items())]
        result.append({"event_id":e,"sweep_group_id":base["sweep_group_id"],
            "decision_et":base["decision_et"],"direction":direction,"decision_close":current,
            "existing_proxy":base["target_name"],"existing_proxy_price":proxy,
            "proxy_previously_touched":base["target_touched_before_ifvg"]=="True",
            "daily_history_truncated":ds[0]["sample_history_truncated_before_start"]=="True",
            "daily_fvg_candidates":intervals,"directional_point_candidates":point_rows,
            "summary":{"daily_fvgs":len(intervals),"daily_fvgs_entirely_ahead":sum(z["entirely_ahead"] for z in intervals),
                "daily_fvgs_overlapping_proxy_path":sum(z["positive_overlap_with_proxy_path"] for z in intervals),
                "unique_directional_points":len(point_rows),
                "htf_points_before_proxy":sum(r["strictly_before_proxy"] and any(x["kind"]=="htf_pivot_candidate" for x in r["references"]) for r in point_rows)},
            "selected_target":None,"selected_external_range":None,"selected_protected_swing":None,
            "trade_authorized":False})
    return result


def build():
    data=[]
    for n in SOURCES:
        path=REPORTS/n
        if path.suffix==".json":
            data.append(json.loads(path.read_text(encoding="utf-8-sig")))
        else:
            with path.open(encoding="utf-8-sig",newline="") as f:
                data.append(list(csv.DictReader(f)))
    events=combine(*data)
    return {"sources":{n:hashlib.sha256((REPORTS/n).read_bytes()).hexdigest() for n in SOURCES},
        "events":events,"summary":{"unique_events":len(events),
        "events_with_daily_fvg_ahead":sum(e["summary"]["daily_fvgs_entirely_ahead"]>0 for e in events),
        "events_with_daily_fvg_on_proxy_path":sum(e["summary"]["daily_fvgs_overlapping_proxy_path"]>0 for e in events),
        "events_with_htf_point_before_proxy":sum(e["summary"]["htf_points_before_proxy"]>0 for e in events),
        "events_with_previously_touched_proxy":sum(e["proxy_previously_touched"] for e in events)},
        "daily_internal_external_definition_scope":"historical 2025 Day22/Day32; not definitive 2026 selection",
        "point_inventory_complete":False,"daily_lifecycle_verified":False,
        "automatic_ranking_authorized":False,"signals":0,"backtest_trades":0}


if __name__=="__main__":
    r=build()
    OUTPUT.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r["summary"]))
    for e in r["events"]:
        print(e["event_id"][:10],e["summary"])
