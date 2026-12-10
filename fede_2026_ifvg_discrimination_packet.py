"""Decision-time IFVG discrimination worksheet; never emits signals or source assertions."""
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
GEOMETRY = "fede_2026_m1_m2_joint_geometry_2026-12-10.json"
ANNOTATION = "fede_2026_m2_ifvg_annotation_sequence_2026-12-09.json"
CASES = "fede_2026_source_case_review_matrix_2026-12-08.json"
OUTPUT = "fede_2026_ifvg_discrimination_packet_2026-12-10.json"
SOURCE_ID = "IzV6U0RjU7k"
CAPTION_SHA = "d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"

def clock(value):
    t = datetime.fromisoformat(value)
    if t.utcoffset() is None:
        raise ValueError("Offset-aware clock required")
    return t

def discriminate(row):
    """Compare completed-bar observation clocks, not actual fills."""
    formed = clock(row["formation_available_at"])
    wick = clock(row["first_wick_beyond_available_at"])
    close = clock(row["first_strict_close_beyond_available_at"])
    if not formed < wick <= close or row["source_selected"] is not None:
        raise ValueError("Unresolved chronological comparator required")
    return {
        "formation_bar": row["formation_bar"],
        "formation_available_at": formed.isoformat(),
        "first_wick_observed_at_close": wick.isoformat(),
        "first_strict_body_close": close.isoformat(),
        "discrimination_interval_start_inclusive": wick.isoformat() if wick < close else None,
        "discrimination_interval_end_exclusive": close.isoformat() if wick < close else None,
        "interval_seconds": int((close-wick).total_seconds()),
        "completed_bar_policies_distinguishable": wick < close,
        "source_gap_identity": None,
        "source_acceptance_time": None,
        "source_rejection_time": None,
        "source_decision_time_assertion": None,
    }

def build(geometry, annotation, cases):
    if any(x["source_id"] != SOURCE_ID for x in (geometry, annotation, cases)):
        raise ValueError("Source mismatch")
    if geometry["source_2026_trigger_rule_confirmed"] or geometry["source_assertions_added"] or geometry["execution_authorized"]:
        raise ValueError("Unexpected source promotion")
    if cases["decision_time_assertions"] or cases["ready_cases"] or cases["execution_authorized"]:
        raise ValueError("Expected unresolved source cases")
    nq, mnq = (geometry["symbols"][s] for s in ("NQ", "MNQ"))
    if nq != mnq or not geometry["cross_feed_chronology_identical"]:
        raise ValueError("Cross-feed comparator disagreement")
    result = {}
    for model in ("M1","M2"):
        if any(nq[model][k] is not None for k in ("source_sweep_selected","source_trigger_selected","source_target_selected")):
            raise ValueError("Unresolved source identity required")
        rows = [discriminate(r) for r in nq[model]["triggers"]]
        result[model] = {
            "date":cases["cases"][model]["date"],
            "comparator_rows":rows,
            "feed_scope":"NQ and MNQ correlated local comparators; source feed unverified",
            "required_evidence":["exact original feed and gap boundaries","first accepted or explicitly rejected trigger at known chart time","complete prior opportunity chronology"],
            "actual_entry":None,
        }
    s=annotation["summary"]
    if s["first_accepted_trigger_known"] or annotation["source_order_records_available"] or s["wick_only_execution_confirmed"] or s["universal_body_close_confirmed"]:
        raise ValueError("Annotation is not acceptance evidence")
    offsets=[s[k] for k in ("first_sample_with_measured_wick_beyond","first_sample_with_ifvg_label","first_sample_with_position_drawing","first_sample_with_visible_body_beyond")]
    if offsets != sorted(set(offsets)):
        raise ValueError("Expected sampled annotation order")
    result["M2"]["video_observations_seconds"] = dict(zip(("wick","label","drawing","later_body"),offsets))
    result["M2"]["video_clock_is_not_market_clock"] = True
    result["M2"]["caption_entry_description_window_seconds"] = [1072,1074]
    result["M2"]["annotation_before_visible_body_is_not_accepted_entry"] = True
    result["M3"] = {
        "date":cases["cases"]["M3"]["date"],
        "comparator_rows":[],
        "native_resolution_seconds":30,
        "required_evidence":["original dated contract 30s or finer OHLC","exact source gap identity","first accepted or explicitly rejected trigger","prior M1/M2 eligibility history"],
        "actual_entry":None,
    }
    return {
        "source_id":SOURCE_ID,
        "caption_sha256":CAPTION_SHA,
        "caption_scope":"automatic captions, not independent audio or visual verification",
        "caption_review":[
            {"model":"M3","seconds":[872,900],"meaning":"wick non-overlap defines formation; invalidation used for entry; threshold unspecified"},
            {"model":"M3","seconds":[911,929],"meaning":"alternative hypothetical entries and stop adjustments, not verified execution"},
            {"model":"M2","seconds":[1049,1074],"meaning":"POI, single one-minute IFVG and continuation; entry description at 1072-1074, threshold unspecified"},
            {"model":"M1","seconds":[1170,1190],"meaning":"two swept highs, single path FVG invalidated, entry on candle close in example; gap-edge criterion unspecified"},
        ],
        "hypotheses":["wick observed at completed candle","strict close beyond gap","model/context-specific confirmation not yet defined"],
        "cases":result,
        "source_rule_confirmed":False,
        "source_assertions_added":0,
        "execution_authorized":False,
        "signals":0,
        "backtest_trades":0,
    }

def from_reports(directory=REPORTS):
    data, hashes = {}, {}
    for name in (GEOMETRY, ANNOTATION, CASES):
        b=(directory/name).read_bytes()
        data[name]=json.loads(b.decode("utf-8-sig"))
        hashes[name]=sha256(b).hexdigest()
    result=build(data[GEOMETRY],data[ANNOTATION],data[CASES])
    result["input_hashes"]=hashes
    return result

if __name__ == "__main__":
    print(json.dumps(from_reports(),indent=2,ensure_ascii=False))
