"""M1 end-to-end archive workflow: replay, immutable case dossiers, frozen research scenario.
Private outputs only; the historical V2 hypothesis and source review remain separate.
"""
import argparse,json
from pathlib import Path
from datetime import timedelta
from hashlib import sha256
from collections import Counter
from tempfile import TemporaryDirectory
from fede_m1_offline_session import MANIFEST,TAPES,COVERAGE,DATA,load,restore,history_for,ticks,MIN,ResearchBudget,POLICY
from fede_m1_offline_cohort import SPEC
from fede_live_observer_store import ObserverStore,canonical
from fede_m1_evidence_store import M1EvidenceStore
from fede_m1_review_workflow import save_review
from fede_m1_source_checklist import from_store
from fede_m1_offline_bracket import run
from fede_2026_bound_context_review import digest
from fede_local_journal_backup import write_new

FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def source_inputs(day,session):
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes();c=json.loads(cov)
    h=sha256(DATA.read_bytes()).hexdigest()
    if sha256(cov).hexdigest()!=m["coverage_sha256"] or digest(m["rows"])!=m["manifest_sha256"] or h!=c["baseline_sha256"]:
        raise ValueError("Archive identity mismatch")
    pairs=[(i,x) for i,x in enumerate(m["rows"]) if (x["day"],x["session"])==(day,session)]
    if len(pairs)!=1:raise ValueError("Explicit archived session required")
    i,meta=pairs[0];private=json.loads(TAPES.read_text(encoding="utf-8"))
    return restore(private[i],meta),load(DATA),dict(manifest_sha256=m["manifest_sha256"],baseline_sha256=h)

def workflow(day,session,destination):
    t,raw,identity=source_inputs(day,session)
    root=Path(destination)
    root.mkdir(parents=False,exist_ok=False)
    op=root/"observer.sqlite3";ep=root/"evidence.sqlite3"
    cfg=dict(day=t.day,session=t.session,feed_id="historical_archive_fixture",contract=SPEC["contract"],input_kind="offline_replay")
    counts=Counter();cases=[];decisions=[];head=None;budget=ResearchBudget("one_each_session")
    with ObserverStore(op,**cfg) as s,M1EvidenceStore(ep,s) as e:
        o=s.observer
        if (o.prefix_start,o.start,o.end)!=(t.prefix_start,t.start,t.end):raise ValueError("Window identity mismatch")
        h=history_for(o,raw,5)
        if h is None:raise ValueError("Required five-day history unavailable")
        write_new(root/"config.json",canonical(o.config).encode("utf-8"))
        for b,v in zip(t.half,t.volume_half):
            cut=b.start+timedelta(seconds=30)
            receipt=s.ingest(dict(start=b.start,received_at=cut,feed_id=cfg["feed_id"],contract=cfg["contract"],
                **{k+"_ticks":ticks(getattr(b,k)) for k in ("open","high","low","close")},volume=v))
            out=receipt["output"]
            all_c=[c for x in out["payload"]["observations"] if x["cadence"]==60 for c in x["candidate_geometry"]]
            counts["candidate_observations"]+=len(all_c)
            candidates=[c for c in all_c if "ifvg_first_strict_close" in c["comparators"]]
            counts["strict_close_observations"]+=len(candidates)
            if not candidates:continue
            if not t.start<=cut<t.start+timedelta(minutes=POLICY["opening_window_minutes"]):
                counts["outside_frozen_experimental_window"]+=len(candidates);continue
            bound=[]
            # Save only the completed prefix and known prehistory, before computing future outcomes.
            for c in candidates:
                rid=c["record_id"]
                r=save_review(e,dict(observer_seq=s.count,observer_row_hash=s.head,expected_head=head,
                    review_inputs=dict(record_id=rid,htf_history=h)))
                head=r["row_hash"];p=r["result"];a=p["sections"]["abstention"]
                if any(p[k] is not False for k in FLAGS) or p["source_model_certified"]:raise ValueError("Unexpected promotion")
                row=dict(cut=cut.isoformat(),record_id=rid,row_hash=head,review_sha256=p["review_sha256"],
                    source_conditions=p["source_conditions"],missing_declarations=a["missing_declarations"],
                    geometry_diagnostics=a["geometry_diagnostics"])
                cases.append(row);bound.append(row)
                counts["saved_reviews"]+=1
            def simulate():
                return run(output=out,prefix_rows=o.rows,htf_history=h,
                    bars=list(t.minute[(cut-t.prefix_start)//MIN:]),management="fixed",policy_version="v2",**SPEC["economics"])
            scenario=budget.step(cut,simulate)
            if any(scenario[k] is not False for k in FLAGS):raise ValueError("Unexpected authorization")
            counts[scenario["status"]]+=1
            rid=scenario.get("record_id")
            matches=[x for x in bound if x["record_id"]==rid]
            if rid is not None and len(matches)!=1:raise ValueError("Scenario lacks matching dossier")
            decisions.append(dict(cut=cut.isoformat(),status=scenario["status"],result_sha256=digest(scenario),
                case_row_hashes=[x["row_hash"] for x in bound],scenario_case_row_hash=matches[0]["row_hash"] if matches else None,
                scenario_net_usd=scenario.get("scenario",{}).get("net_usd")))
        if len(o.rows)!=len(t.half) or len(t.half)!=420:raise ValueError("Incomplete session")
        observer_head=s.head
        if len(e.history())!=len(cases):raise ValueError("Case coverage mismatch")
    print("REPLAY COMPLETE",dict(counts),flush=True)
    with ObserverStore(op,**cfg) as s,M1EvidenceStore(ep,s) as e:
        rows=e.history()
        if s.head!=observer_head or [r["row_hash"] for r in rows]!=[c["row_hash"] for c in cases]:raise ValueError("Reopened chain mismatch")
        # Produce a checklist for the first chronological saved case, not the most profitable case.
        if rows:
            ck=from_store(e,rows[0]["row_hash"])
            write_new(root/"first_source_checklist.json",canonical(ck).encode("utf-8"))
            checklist_hash=ck["checklist_sha256"]
        else:checklist_hash=None
    result=dict(format="fede_m1_archive_to_dossiers/v1",day=day,session=session,**identity,
        observer_bars=420,observer_head=observer_head,history_sha256=h["payload_sha256"],
        counts=dict(counts),cases=cases,decisions=decisions,first_checklist_sha256=checklist_hash,
        revalidated_after_reopen=True,scope="frozen_v2_experimental_opening_window_strict_close_only",
        future_suffix_used_only_by_frozen_simulator=True,source_conditions_not_inferred=True,
        source_model_certified=False,independent_holdout=False,provider_authenticated=False,**FLAGS)
    result=dict(result,workflow_sha256=digest(result))
    write_new(root/"workflow.json",canonical(result).encode("utf-8"))
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--day",required=True);p.add_argument("--session",choices=("NY_AM","ASIA_PM"),required=True);p.add_argument("--destination",required=True);a=p.parse_args()
    r=workflow(a.day,a.session,a.destination)
    print("VERIFIED",r["workflow_sha256"],r["counts"],flush=True)
if __name__=="__main__":main()
