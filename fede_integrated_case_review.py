"""Decision-time dossier, preserving neutral descriptors and unknown manual fields."""
from pathlib import Path
import json
from collections import Counter
import pandas as pd
from fede_b2026_candidate import B2026Evidence, evaluate_b2026_candidate, REVIEW_FIELDS

ROOT=Path(__file__).resolve().parent
R=ROOT/"reports"
OUT=R/"fede_integrated_case_review_2026-12-03.json"


def stamp(x):
    t=pd.Timestamp(x)
    if t.tzinfo is None:raise ValueError("aware timestamps required")
    return t


def unique(rows,key):
    d={}
    for r in rows:
        k=r[key]
        if k in d:raise ValueError("duplicate key "+str(k))
        d[k]=r
    return d


def build(events,bias,poi,smt,zones,structure,targets,entry):
    by_event=unique(events,"event_id")
    b=unique(bias,"event_id")
    if set(b)!=set(by_event):raise ValueError("exact bias cohort mismatch")
    t=unique(targets,"event_id")
    e=unique(entry,"event_id")
    if set(t)!=set(by_event) or set(e)!=set(by_event):
        raise ValueError("event cohort mismatch")
    for collection in (poi,smt,zones,structure):
        if {r["event_id"] for r in collection}!=set(by_event):
            raise ValueError("context cohort mismatch")
    output=[]
    for event_id,a in by_event.items():
        cut=stamp(a["ifvg_available_at_et"])
        ctx=b[event_id]
        if ctx["sweep_group_id"]!=a["sweep_group_id"]:raise ValueError("sweep mismatch")
        target=t[event_id]; boundary=e[event_id]
        if stamp(target["decision"])!=cut or stamp(boundary["candidate_timestamp"])!=cut:
            raise ValueError("decision mismatch")
        if stamp(ctx["decision_at"])!=cut:
            raise ValueError("exact decision context required")
        if any(stamp(x["decision_end"])>cut for x in ctx["timeframes"].values()):
            raise ValueError("future HTF candle")
        obs={}
        for name,collection,k in (("poi",poi,"decision_et"),("smt",smt,"decision"),("zones",zones,"decision"),("structure",structure,"decision_et")):
            rows=[r for r in collection if r["event_id"]==event_id]
            if not rows or any(stamp(r[k])!=cut for r in rows):
                raise ValueError(name+" cutoff mismatch")
            obs[name]=rows
        # Only previously published observations at the decision. No candidate/open-next or path results.
        manual={name:None for name in REVIEW_FIELDS}
        gate=evaluate_b2026_candidate(B2026Evidence(timestamp=cut.to_pydatetime()))
        output.append(dict(event_id=event_id,sweep_group_id=a["sweep_group_id"],decision_et=cut.isoformat(),
          chronology={k:a[k] for k in ("candidate_window","penetration_available_at_et","reclaim_available_at_et","fvg_created_available_at_et","ifvg_timeframe_minutes","level_name","level_price","ifvg_body_close_confirmed")},
          context_reference_et=ctx["decision_at"],context_event_id=ctx["event_id"],context_is_exact_decision=stamp(ctx["decision_at"])==cut,
          prior_day=ctx["prior_day"],prior_week=ctx["prior_week"],htf_observations=ctx["timeframes"],
          poi_descriptors=obs["poi"],smt_descriptors=obs["smt"],zone_descriptors=obs["zones"],structure_descriptors=obs["structure"],
          target_candidates=target["levels"],original_target_geometry=target["original_path"],
          original_target_proxy=target["original"],original_target_prior_reached=target["original_reached"],
          inversion_close=boundary["ifvg_inversion_close_source"],
          inversion_matches_prior_1m_close=boundary["inversion_close_matches_prior_1m_close"],
          manual_review=manual,management=dict(entry_mode=None,entry_price=None,stop_reference=None,stop_price=None,target_reference=None,target_price=None,break_even_reference=None,risk_percent=None),
          model_priority=["manipulation","continuation","pullback"],
          preliminary_gate=dict(status=gate.status,reason=gate.reason,blockers=list(gate.blockers)),
          eligible_for_trade_signal=False,eligible_for_backtest=False,live_authorized=False))
    return output


def main():
    def csv(name):return pd.read_csv(R/name,keep_default_na=False).to_dict("records")
    def read(name):return json.loads((R/name).read_text(encoding="utf-8"))
    rows=build(csv("fede_b2026_priority_chronology_audit_2026-11-30.csv"),
        read("fede_exact_variant_context_2026-12-03.json"),csv("fede_b2026_poi_contact_summary_2026-12-03.csv"),
        read("fede_smt_event_context_review_2026-12-03.json")["rows"],read("fede_zone_anchor_review_2026-12-03.json"),
        read("fede_structure_range_review_2026-12-03.json")["rows"],read("fede_b2026_decision_target_review/evidence.json"),
        csv("fede_b2026_priority_entry_boundary_audit_2026-11-29.csv"))
    result=dict(summary=dict(variants=len(rows),sweeps=len({x["sweep_group_id"] for x in rows}),
        exact_htf_context=sum(x["context_is_exact_decision"] for x in rows),
        gate_status=dict(Counter(x["preliminary_gate"]["status"] for x in rows)),
        eligible=0),rows=rows)
    OUT.write_text(json.dumps(result,indent=2)+chr(10),encoding="utf-8")
    print("Fede integrated",result["summary"])
if __name__=="__main__":main()
