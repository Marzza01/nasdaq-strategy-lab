"""Explicitly invoked bounded local capture loop, no accounts or orders."""
import argparse,json,time
from datetime import date,datetime,timezone
from pathlib import Path
from fede_live_observer_store import ObserverStore
from fede_live_transport_supervisor import Supervisor
from fede_ninjatrader_spool import NinjaTraderSpool,FEED
from fede_local_journal_ui import strict_json
from fede_2026_model_review_contract import observer_m1_review

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("db","spool","permission"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--day",type=date.fromisoformat,required=True);p.add_argument("--session",choices=("NY_AM","ASIA_PM"),required=True)
    p.add_argument("--htf-history",type=Path);p.add_argument("--contract",required=True);p.add_argument("--steps",type=int)
    p.add_argument("--preflight",action="store_true",help="Read-only local startup checks; no capture or database creation")
    a=p.parse_args()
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
    with ObserverStore(a.db,day=a.day,session=a.session,feed_id=FEED,contract=a.contract,input_kind="external_unverified") as s:
        transport=NinjaTraderSpool(s,a.spool,permission=permission,now=now)
        q=Supervisor(s,transport,now=now)
        for _ in range(a.steps):
            r=q.step()
            # Only ordinary accepted observations; recovered intervals are not timely decisions.
            reviews=observer_m1_review(r["observation"],prefix_rows=s.observer.rows,htf_history=history) if r["status"]=="accepted" else []
            print(json.dumps(dict(status=r["status"],accepted_bars=s.count,halt=s.halt,
                m1_review_candidates=len(reviews),m1_source_selected=0,
                live_feed_authenticated=False,execution_authorized=False)),flush=True)
            if r["status"] in ("complete","calendar_blocked","manual_reconciliation_required","restart_required","session_ended_without_capture"):break
            time.sleep(.25)
if __name__=="__main__":raise SystemExit(main())
