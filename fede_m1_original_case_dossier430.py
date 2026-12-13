"""Retrospective source case dossier; never a decision-time condition declaration.
The selected source illustrations are kept separate from arbitrary observer candidates.
"""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction
import json
from fede_2026_bound_context_review import digest
from fede_m1_source_acceptance429 import PUBLIC as CASE_REPORT,CAP,ROOT,bind_sources,build as rebuild
from fede_local_journal_backup import write_new
from fede_live_observer_store import canonical

DRAWING_SHA="c5e3d521e335eca7fe54f555158f828cf7134ddf87584e2aca5ce97eed6f3ede"
CASE_SHA="85039a780f25210e6ce819c4af917b84015680598db89f351d7ca209aa066830"
PUBLIC=ROOT/"reports/fede_m1_source_drawing_section430_2026-12-12.json"
SHEETS={"aug17_sheet.jpg":"b196c1b4e040af8a32179e854afbde882fcb8de35308130cc708acc05e3ee888",
        "aug20_sheet.jpg":"126c82f756ebc0909f07f1174cb21417dc3a9536bff9d64787cc3798cb2c033b"}
# Read from selected position-tool labels in the sampled sheets. Slot indices, not exact event times.
STATES=[(1,178,117),(4,101,194),(5,101,183),(6,101,137)]
def drawing_review(states):
    if not states or any(type(x) is not int or type(s) is not int or type(t) is not int or min(s,t)<=0 for x,s,t in states):
        raise ValueError("Positive tick drawing measurements required")
    if any(b[0]<=a[0] for a,b in zip(states,states[1:])):raise ValueError("Ordered sample slots required")
    rows=[dict(slot=i,stop_ticks=s,target_ticks=t,total_span_ticks=s+t,gross_rr=str(Fraction(t,s))) for i,s,t in states]
    changes=[]
    for a,b in zip(rows,rows[1:]):
        ds=b["stop_ticks"]-a["stop_ticks"];dt=b["target_ticks"]-a["target_ticks"]
        changes.append(dict(from_slot=a["slot"],to_slot=b["slot"],stop_distance_change_ticks=ds,
            target_distance_change_ticks=dt,total_span_change_ticks=ds+dt,
            compatible_with_entry_only_shift=ds!=0 and ds+dt==0,
            compatible_with_target_only_shift=ds==0 and dt!=0,
            exact_price_anchor_certified=False,actual_order_amendment_verified=False))
    return dict(states=rows,changes=changes,source_stop_rule_certified=False,actual_entry_verified=False,
        actual_fill_verified=False,retrospective_position_tool_only=True)

def build():
    v,p,f=bind_sources()
    for name,h in SHEETS.items():
        if sha256((ROOT/"reports/_source_video_temp/section430"/name).read_bytes()).hexdigest()!=h:
            raise ValueError("Contact sheet identity mismatch")
    return dict(section=430,source_video_id="IzV6U0RjU7k",caption_sha256=CAP,
       sheets=SHEETS,extraction=dict(video_start_seconds={"aug17":1177,"aug20":977},samples_per_second=1,
           columns=2,rows=4,crop="1450:900:0:90",scale="725:450",
           slots_zero_based=True,exact_cursor_event_time_certified=False),
       august17=drawing_review(STATES),august20=drawing_review([(0,255,324)]),
       source_case_report_sha256=CASE_SHA,source_framework_sha256=digest(f),
       manual_label_observations=True,raw_prices_published=False,source_fixed_rr=None,
       source_entry_stop_target_certified=False,actual_execution_verified=False,
       source_model_certified=False,official_results_changed=False,execution_authorized=False)

def read_cases():
    r=json.loads(CASE_REPORT.read_text(encoding="utf-8"))
    if digest(r)!=CASE_SHA:raise ValueError("Source case report identity mismatch")
    return r

def read_drawing():
    r=json.loads(PUBLIC.read_text(encoding="utf-8"))
    if digest(r)!=DRAWING_SHA:raise ValueError("Source drawing report identity mismatch")
    return r

def dossier(symbol,day,*,verify_local=False):
    if symbol not in ("NQ","MNQ") or type(day) is not int or day not in (17,20):raise ValueError("Explicit original illustration required")
    r=read_cases();d=read_drawing()
    if verify_local and (r!=rebuild() or d!=build()):raise ValueError("Original case reproduction mismatch")
    c=r["results"][symbol][str(day)]
    out=dict(format="fede_m1_original_case_dossier/v1",symbol=symbol,day="2026-08-"+str(day),
       cut=c["cut"],source_case_sha256=c["case_sha256"],prefix_sha256=c["prefix_sha256"],
       source_case_report_sha256=CASE_SHA,source_drawing_report_sha256=DRAWING_SHA,
       geometry=c,position_tool=d["august"+str(day)],local_inputs_reproduced=verify_local,
       evidence_scope="retrospective_original_illustration_only",observer_record_id=None,
       decision_time_condition_declarations={},source_execution_verified=False,
       source_selector_certified=False,source_model_certified=False,execution_authorized=False,
       trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,dossier_sha256=digest(out))

def teaching_evidence():
    r=read_cases();d=read_drawing()
    return dict(scope="teaching_examples_not_candidate_evidence",retrospective_only=True,
       source_case_report_sha256=CASE_SHA,source_drawing_report_sha256=DRAWING_SHA,
       case_refs={sym:{day:x["case_sha256"] for day,x in days.items()} for sym,days in r["results"].items()},
       condition_findings={
       "opening_manipulation":"opening_high_penetration_observed_in_both_examples_not_exact_source_reference",
       "liquidity_selection":"three_or_four_distinct_high_prices_aug17_six_aug20_not_fixed_narrated_count",
       "poi_reaction":"aug17_conditional_30m_match_aug20_multiple_parent_zones_unresolved",
       "ifvg_invalidation":"aug17_two_current_close_gaps_aug20_one_conditional_gap_reproduced",
       "path_clarity":"conditional_path_membership_not_universal",
       "target_selection":"aug17_reference_distinct_from_position_tool_target",
       "htf_context_reviewed":"source_hierarchy_unresolved"},
       drawing_transitions=d["august17"]["changes"],source_fixed_stop_or_rr_confirmed=False,
       actual_execution_verified=False,applicable_to_current_candidate=None,source_condition_states_changed=False)

def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--symbol",choices=("NQ","MNQ"),required=True)
    p.add_argument("--day",type=int,choices=(17,20),required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--verify-local",action="store_true")
    a=p.parse_args()
    r=dossier(a.symbol,a.day,verify_local=a.verify_local)
    write_new(a.output,canonical(r).encode("utf-8"));print(r["dossier_sha256"])
if __name__=="__main__":main()
