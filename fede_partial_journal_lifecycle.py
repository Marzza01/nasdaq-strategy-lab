"""Explicit retrospective bridge from saved partial journal to session ledger."""
from datetime import date,datetime
from pathlib import Path
from fede_local_journal_store import encode
from fede_2026_partial_budget_review import review,decimal_text
from fede_partial_journal_store import PartialJournal
from fede_local_journal_ui import strict_json

MAX_INPUT=2*1024*1024
CLOCKS={"as_of","known_at","available_at","event_at","requested_at","at","start","end"}
def decode_packet(raw):
    def convert(x,k=None):
        if isinstance(x,dict):return {a:convert(b,a) for a,b in x.items()}
        if isinstance(x,list):return [convert(a) for a in x]
        if isinstance(x,str) and k in CLOCKS:return datetime.fromisoformat(x)
        if isinstance(x,str) and k=="day":return date.fromisoformat(x)
        return x
    return convert(raw)

def read_packet(path):
    with Path(path).open("rb") as f:b=f.read(MAX_INPUT+1)
    if len(b)>MAX_INPUT:raise ValueError("Lifecycle input too large")
    return decode_packet(strict_json(b.decode("utf-8-sig")))

def reconcile_saved(*,journal,packet):
    if set(packet)!={"trade_id","row_hash","review_inputs"}:raise ValueError("Exact lifecycle packet required")
    tid=packet["trade_id"];q=packet["review_inputs"]
    if set(q)!={"position_inputs","ledger_inputs","binding"}:raise ValueError("Exact review inputs required")
    with journal.transaction():
        h=journal._history(tid)
        if not h or h[-1]["row_hash"]!=packet["row_hash"]:raise ValueError("Missing or stale partial revision")
        row=h[-1];raw=row["input"];p=q["position_inputs"];ctx=p["context_packet"]["context"];plan=p["plan"]
        actual=encode(dict(day=ctx["day"],session=ctx["session"],trade_id=p["trade_id"],order_id=p["order_id"],as_of=p["as_of"],side=plan["side"],order=p["order"],events=p["events"]))
        if actual!={k:raw[k] for k in actual}:raise ValueError("Saved position inputs mismatch")
        result=review(**q)
        prepared=result["prepared"];risk=prepared["pre_entry_review"]
        expected=encode(dict(initial_stop=plan["initial_stop"],budget_usd=decimal_text(risk["risk_budget_usd_exact"]),estimated_exit_fee_per_contract=plan["exit_fee_per_contract"],estimated_exit_slippage_ticks=plan["exit_slippage_ticks"],known_at=plan["known_at"],evidence_ref=plan["evidence_ref"]))
        # Economic equality uses the canonical computed payload; provenance and
        # declared risk assumptions must also match (not merely final P&L).
        from fractions import Fraction
        r=raw["risk"]
        if any(Fraction(str(expected[k]))!=Fraction(str(r[k])) for k in ("initial_stop","budget_usd","estimated_exit_fee_per_contract")) or any(expected[k]!=r[k] for k in ("known_at","evidence_ref","estimated_exit_slippage_ticks")):
            raise ValueError("Saved risk inputs mismatch")
        if prepared["fill_review"]!=row["review"]["fill_review"]:raise ValueError("Saved fill review mismatch")
        latest=journal.parent(raw)
        warnings=[]
        if latest["row_hash"]!=raw["parent_row_hash"]:warnings.append("parent_has_newer_revision")
        if latest["review"]["reported_status"]=="no_trade_reported":warnings.append("latest_parent_reports_no_trade")
        return dict(format="fede_saved_partial_lifecycle/v1",trade_id=tid,revision=row["revision"],row_hash=row["row_hash"],parent_warnings=warnings,
                    review=result,account_scope_authenticated=False,ledger_mutated=False,execution_authorized=False)

