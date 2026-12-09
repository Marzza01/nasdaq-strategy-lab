"""Compare existing causal FVG path counts; never select a target or a trade."""
from collections import defaultdict
from datetime import datetime
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "reports/fede_b2026_target_fvg_path_audit_2026-12-03.csv"
OUTPUT = ROOT / "reports/fede_b2026_fvg_selection_sensitivity_2026-12-08.json"
POLICIES = ("geometric_count", "untouched_count", "not_fully_filled_count")
TIMEFRAMES = {1, 2, 3, 5, 15}


def stamp(text):
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("Timezone-aware decision/availability required")
    return dt


def compare(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["event_id"], row["target_name"])].append(row)
    cases = []
    for (event, target), group in sorted(grouped.items()):
        timeframes = {int(r["path_timeframe_minutes"]) for r in group}
        if timeframes != TIMEFRAMES or len(group) != len(TIMEFRAMES):
            raise ValueError("Incomplete or duplicate timeframe observations")
        for field in ("decision_et", "target_price", "ifvg_timeframe_minutes",
                      "sweep_group_id", "selected_proxy", "target_touched_before_ifvg"):
            if len({r[field] for r in group}) != 1:
                raise ValueError(f"Inconsistent case field: {field}")
        first = group[0]
        decision = stamp(first["decision_et"])
        source_tf = int(first["ifvg_timeframe_minutes"])
        if source_tf not in TIMEFRAMES:
            raise ValueError("Missing original candidate timeframe")
        for r in group:
            if stamp(r["last_complete_bar_end"]) > decision:
                raise ValueError("Future closed bar in path inventory")
            counts = [int(r[k]) for k in POLICIES]
            if not 0 <= counts[1] <= counts[2] <= counts[0]:
                raise ValueError("Inconsistent lifecycle counts")
            if r["source_rule_pass"] != "False" or r["visual_clarity_adjudicated"] != "False":
                raise ValueError("Expected non-adjudicated research inventory")
        single = {k:sorted(int(r["path_timeframe_minutes"]) for r in group if int(r[k])==1)
                  for k in POLICIES}
        same = {k:source_tf in tfs for k,tfs in single.items()}
        sets = {tuple(v) for v in single.values()}
        cases.append({
            "event_id":event,"sweep_group_id":first["sweep_group_id"],"target_name":target,
            "decision_et":first["decision_et"],"target_price":float(first["target_price"]),
            "selected_proxy":first["selected_proxy"]=="True",
            "target_previously_touched":first["target_touched_before_ifvg"]=="True",
            "original_ifvg_timeframe_minutes":source_tf,
            "single_gap_timeframes_by_count_definition":single,
            "same_timeframe_single_gap_by_count_definition":same,
            "count_definition_changes_timeframe_set":len(sets)>1,
            "requires_new_same_timeframe_confirmation_review":any(
                any(tf != source_tf for tf in tfs) for tfs in single.values()),
            "visual_clarity_adjudicated":False,
            "target_adjudicated":False,"selected_timeframe":None,
            "definitive_2026_eligibility":False,
        })
    return cases


def build():
    raw = INPUT.read_bytes()
    with INPUT.open(encoding="utf-8-sig",newline="") as f:
        rows = list(csv.DictReader(f))
    cases = compare(rows)
    proxies = [r for r in cases if r["selected_proxy"]]
    def summary(group):
        return {
            "case_count":len(group),
            "unique_sweeps":len({r["sweep_group_id"] for r in group}),
            "definition_changes_timeframe_set":sum(r["count_definition_changes_timeframe_set"] for r in group),
            "same_timeframe_single_gap_cases":{k:sum(r["same_timeframe_single_gap_by_count_definition"][k] for r in group) for k in POLICIES},
            "no_single_gap_timeframes_by_definition":{k:sum(not r["single_gap_timeframes_by_count_definition"][k] for r in group) for k in POLICIES},
            "multiple_single_gap_timeframes_by_definition":{k:sum(len(r["single_gap_timeframes_by_count_definition"][k])>1 for r in group) for k in POLICIES},
            "requires_new_same_timeframe_confirmation_review":sum(r["requires_new_same_timeframe_confirmation_review"] for r in group),
            "previously_touched_target_cases":sum(r["target_previously_touched"] for r in group),
        }
    return {"source":INPUT.relative_to(ROOT).as_posix(),"source_sha256":hashlib.sha256(raw).hexdigest(),
        "input_rows":len(rows),"all_targets":summary(cases),"proxy_targets":summary(proxies),
        "cases":cases,"historical_same_timeframe_rule_source":"8S2r0eqPt4g 04:08-04:23",
        "same_timeframe_rule_confirmed_for_definitive_2026":False,
        "count_definitions_are_engineering_sensitivities":True,
        "automatic_ranking_authorized":False,"signals":0,"backtest_trades":0}


if __name__ == "__main__":
    report=build()
    OUTPUT.write_text(json.dumps(report,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:report[k] for k in ("input_rows","all_targets","proxy_targets")},indent=2))
