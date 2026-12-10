"""Explicit retrospective actual/ideal journal comparison; never an execution link."""
from datetime import date,datetime
from pathlib import Path
import argparse,json
from fede_local_journal_store import JournalStore,verified_payload as journal_payload,decode as journal_decode,digest
from fede_local_opportunity_store import OpportunityStore,verified_payload as opportunity_payload,decode as opportunity_decode
from fede_2026_opportunity_ledger_review import clock,ident
from fede_2026_source_schedule import NY

ORIGINS=("personal_report","simulation")
FORMAT="fede_actual_ideal_review_v1"

def _revision(history,revision):
    if type(revision) is not int or revision<1 or revision>len(history):
        raise ValueError("Explicit existing revision required")
    row=history[revision-1]
    if row["revision"]!=revision:raise ValueError("Revision identity")
    return row

def _snapshots(journal,opportunities,actual,ideal):
    if set(actual)!={"day","session","revision","row_hash","trade_id"} or set(ideal)!={"origin","opportunity_id","revision","row_hash"}:
        raise ValueError("Exact snapshot reference required")
    day=date.fromisoformat(actual["day"]);session=ident(actual["session"])
    if ideal["origin"] not in ORIGINS:raise ValueError("Only local personal or simulation ideal records")
    a=_revision(journal.history(day=day,session=session),actual["revision"])
    b=_revision(opportunities.history(origin=ideal["origin"],opportunity_id=ident(ideal["opportunity_id"])),ideal["revision"])
    if a["row_hash"]!=actual["row_hash"] or b["row_hash"]!=ideal["row_hash"]:
        raise ValueError("Snapshot hash mismatch")
    ar,ra=journal_payload(journal_decode(a["input"]))
    br,rb=opportunity_payload(opportunity_decode(b["input"]))
    if ar!=a["input"] or br!=b["input"] or ra!=a["review"] or rb!=b["review"]:
        raise ValueError("Snapshot review no longer reproduces")
    if rb["disposition"]!="ideal_counterfactual" or rb["origin"]!=ideal["origin"]:
        raise ValueError("Explicit ideal counterfactual required")
    if rb["source_date"]!=day.isoformat() or rb["session"]!=session:
        raise ValueError("Different declared date or session")
    # Date matching is a conservative local convention, not proof of a shared setup.
    event=rb["fields"]["event_at"]
    if event is not None and clock(datetime.fromisoformat(event)).astimezone(NY).date()!=day:
        raise ValueError("Ideal aware clock differs from journal NY date")
    trades=[t for t in ra["supplied_trade_reviews"] if t["trade_id"]==ident(actual["trade_id"])]
    if len(trades)!=1:raise ValueError("Selected supplied trade absent")
    return a,b,trades[0],rb

def bind(journal,opportunities,*,day,session,trade_id,journal_revision,origin,opportunity_id,ideal_revision,known_at,evidence_ref,reason):
    if type(day) is not date:raise ValueError("Civil journal date required")
    if origin not in ORIGINS:raise ValueError("Only local personal or simulation ideal records")
    a=_revision(journal.history(day=day,session=ident(session)),journal_revision)
    b=_revision(opportunities.history(origin=origin,opportunity_id=ident(opportunity_id)),ideal_revision)
    payload=dict(format=FORMAT,actual=dict(day=day.isoformat(),session=session,trade_id=ident(trade_id),
        revision=journal_revision,row_hash=a["row_hash"]),ideal=dict(origin=origin,opportunity_id=opportunity_id,
        revision=ideal_revision,row_hash=b["row_hash"]),known_at=clock(known_at).isoformat(),
        evidence_ref=ident(evidence_ref),reason=ident(reason))
    link=dict(payload=payload,link_sha256=digest(payload))
    compare(journal,opportunities,link=link,as_of=known_at)
    return link

def compare(journal,opportunities,*,link,as_of):
    if not isinstance(link,dict) or set(link)!={"payload","link_sha256"}:raise ValueError("Exact link required")
    p=link["payload"]
    if (not isinstance(p,dict) or set(p)!={"format","actual","ideal","known_at","evidence_ref","reason"}
        or p["format"]!=FORMAT or digest(p)!=link["link_sha256"]):
        raise ValueError("Link identity mismatch")
    known=clock(datetime.fromisoformat(p["known_at"]));cut=clock(as_of)
    if p["known_at"]!=known.isoformat() or known>cut:raise ValueError("Link unavailable at review cutoff")
    ident(p["evidence_ref"]);ident(p["reason"])
    a,b,t,r=_snapshots(journal,opportunities,p["actual"],p["ideal"])
    if any(clock(datetime.fromisoformat(v))>known for row in (a,b) for v in (row["written_at"],row["input"]["as_of"])):
        raise ValueError("Link precedes stored revision or review")
    fields=r["fields"]
    # Compare side-by-side only; planned reward/risk is not realized R or a hypothetical P&L.
    result=dict(link=link,review_as_of=cut.isoformat(),retrospective_only=True,
        actual_supplied=dict(reference=p["actual"],entry_at=t["entry_at"],final_exit_at=t["final_exit_at"],
            remaining_contracts=t["remaining_contracts"],setup_rating=t["setup_rating"],
            closed_net_usd=t["closed_net_usd"],realized_net_R_on_supplied_initial_risk=t["realized_net_R_on_supplied_initial_risk"],
            fills_authenticated=False),
        ideal_counterfactual=dict(reference=p["ideal"],declared_grade=fields["grade"],
            planned_rrr=fields["planned_rrr"],reported_rrr=fields["reported_rrr"],
            rrr_interpretation=fields["rrr_interpretation"],event_at=fields["event_at"],
            notes=fields["ideal_trade_notes"],chart_refs=fields["ideal_chart_refs"],
            realized_net_R=None,pnl_usd=None,actual_fill=None),
        comparison=dict(declared_date_session_match=True,aware_ideal_event_clock_available=fields["event_at"] is not None,
            link_is_reviewer_assertion=True,same_setup_independently_verified=False,
            outcome_difference=None,profit_improvement=None),
        source_fidelity_certified=False,execution_authorized=False,backtest_trades=0)
    return dict(payload=result,payload_sha256=digest(result))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--journal",type=Path,required=True);p.add_argument("--opportunities",type=Path,required=True)
    p.add_argument("--as-of",type=datetime.fromisoformat,required=True)
    sub=p.add_subparsers(dest="cmd",required=True)
    new=sub.add_parser("bind")
    for arg in ("session","trade-id","opportunity-id","evidence-ref","reason"):new.add_argument("--"+arg,required=True)
    new.add_argument("--day",type=date.fromisoformat,required=True)
    new.add_argument("--origin",choices=ORIGINS,required=True)
    new.add_argument("--journal-revision",type=int,required=True);new.add_argument("--ideal-revision",type=int,required=True)
    old=sub.add_parser("review");old.add_argument("--link",type=Path,required=True)
    a=p.parse_args()
    if not a.journal.is_file() or not a.opportunities.is_file():p.error("Existing local databases required")
    with JournalStore(a.journal) as j,OpportunityStore(a.opportunities) as o:
        if a.cmd=="bind":
            link=bind(j,o,day=a.day,session=a.session,trade_id=a.trade_id,journal_revision=a.journal_revision,
                origin=a.origin,opportunity_id=a.opportunity_id,ideal_revision=a.ideal_revision,known_at=a.as_of,
                evidence_ref=a.evidence_ref,reason=a.reason)
            print(json.dumps(link,ensure_ascii=True,indent=2))
        else:
            print(json.dumps(compare(j,o,link=json.loads(a.link.read_text(encoding="utf-8")),as_of=a.as_of),ensure_ascii=True,indent=2))

if __name__=="__main__":main()
