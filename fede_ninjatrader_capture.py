"""Explicitly invoked bounded local capture loop, no accounts or orders."""
import argparse,json,time
from datetime import date,datetime,timezone
from pathlib import Path
from fede_live_observer_store import ObserverStore
from fede_live_transport_supervisor import Supervisor
from fede_ninjatrader_spool import NinjaTraderSpool,FEED
from fede_local_journal_ui import strict_json
from fede_2026_model_review_contract import observer_m1_review
from fede_2026_bound_context_review import digest
from fede_2026_opportunity_ledger_review import clock

def review_step(result,*,prefix_rows,history=None,expanded=False):
    """Project only ordinary accepted observations, never retroactive recovery decisions."""
    if type(expanded) is not bool:raise ValueError("Explicit boolean expanded option required")
    if result["status"]!="accepted":return [],False
    observation=result["observation"]
    cut=clock(datetime.fromisoformat(observation["payload"]["cut"]))
    available=history is not None and clock(datetime.fromisoformat(history["payload"]["available_at"]))<=cut
    reviews=observer_m1_review(observation,prefix_rows=prefix_rows,htf_history=history if available else None,
        include_trigger_context=expanded and available)
    if any(r["status"]!="abstain_or_review" or r["source_model"] is not None or r["execution_authorized"] or r["trade_signal"] for r in reviews):
        raise ValueError("Unexpected M1 authorization")
    return reviews,available


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("db","spool","permission"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--day",type=date.fromisoformat,required=True);p.add_argument("--session",choices=("NY_AM","ASIA_PM"),required=True)
    p.add_argument("--htf-history",type=Path);p.add_argument("--contract",required=True);p.add_argument("--steps",type=int)
    p.add_argument("--preflight",action="store_true",help="Read-only local startup checks; no capture or database creation")
    p.add_argument("--opening-crossings", action="store_true",
                   help="Include experimental NY opening wick/close snapshots in local output")
    p.add_argument("--expanded-m1",action="store_true",help="Include private detailed M1 reviews in local stdout; requires bound history")
    p.add_argument("--review-dir",type=Path,help="Store full expanded reviews in a separate existing local directory; stdout contains digest and filename only")
    a=p.parse_args()
    if a.opening_crossings and (a.preflight or a.session != "NY_AM"):
        p.error("Opening comparison requires NY_AM capture")
    if a.review_dir is not None and not a.expanded_m1:p.error("review directory requires expanded M1")
    if a.expanded_m1 and (a.preflight or a.htf_history is None):p.error("expanded M1 requires capture with HTF history")
    if not a.preflight and (a.steps is None or not 1<=a.steps<=10000):p.error("steps must be 1..10000")
    if a.preflight and a.steps is not None:p.error("preflight must not specify steps")
    now=lambda:datetime.now(timezone.utc)
    permission=strict_json(a.permission.read_text(encoding="utf-8"))
    from fede_ninjatrader_preflight import inspect
    checked=inspect(day=a.day,session=a.session,contract=a.contract,db=a.db,spool=a.spool,
        permission_path=a.permission,permission=permission,now=now(),history_path=a.htf_history)
    if a.preflight:
        print(json.dumps(checked,indent=2))
        return 0 if checked["local_startup_checks_passed"] else 2
    if not checked["local_startup_checks_passed"]:raise ValueError("Local startup blocked: "+",".join(checked["blockers"]))
    history=strict_json(a.htf_history.read_text(encoding="utf-8")) if a.htf_history else None
    if a.htf_history is not None and (not isinstance(history,dict) or set(history)!={"payload","payload_sha256"}
            or digest(history["payload"])!=checked["history_sha256"] or history["payload_sha256"]!=checked["history_sha256"]):
        raise ValueError("HTF history changed after preflight")
    from fede_m1_review_output import validate_directory,publish
    review_dir=validate_directory(a.review_dir,db=a.db,spool=a.spool,permission=a.permission,history=a.htf_history) if a.review_dir is not None else None
    expected=checked["database_snapshot"]
    if a.db.exists()!=(expected is not None):raise ValueError("Database existence changed after preflight")
    with ObserverStore(a.db,day=a.day,session=a.session,feed_id=FEED,contract=a.contract,input_kind="external_unverified") as s:
        if expected is not None and s.resume_snapshot()!=expected:
            raise ValueError("Database checkpoint changed after preflight")
        transport=NinjaTraderSpool(s,a.spool,permission=permission,now=now)
        q=Supervisor(s,transport,now=now)
        for _ in range(a.steps):
            r=q.step()
            # Only ordinary accepted observations; recovered intervals are not timely decisions.
            reviews,history_at_cut=review_step(r,prefix_rows=s.observer.rows,history=history,expanded=a.expanded_m1)
            report=dict(status=r["status"],accepted_bars=s.count,halt=s.halt,
                m1_review_candidates=len(reviews),m1_source_selected=0,history_declared_available_at_cut=history_at_cut,
                live_feed_authenticated=False,execution_authorized=False)
            if a.opening_crossings:
                from fede_m1_opening_crossings import capture_snapshot
                report["opening_crossings"] = capture_snapshot(s.observer, r)
            if a.expanded_m1:
                report["expanded_context_available"]=history_at_cut
                if review_dir is not None:report.update(publish(review_dir,reviews))
                else:report.update(m1_reviews_sha256=digest(reviews),m1_reviews=reviews)
            print(json.dumps(report,allow_nan=False),flush=True)
            if r["status"] in ("complete","calendar_blocked","manual_reconciliation_required","restart_required","session_ended_without_capture"):break
            time.sleep(.25)
if __name__=="__main__":raise SystemExit(main())
