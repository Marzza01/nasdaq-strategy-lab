"""Selected latest partial-journal revisions at a common declared scope and cutoff."""
from pathlib import Path
from fede_partial_journal_store import PartialJournal, decode
from fede_mnq_multi_order_risk import review
from fede_2026_bound_context_review import digest
from fede_2026_opportunity_ledger_review import clock, ident
from fede_local_journal_store import canonical
from fede_local_journal_backup import write_new


def from_store(*, journal, account_scope, scope_evidence_ref, as_of, selections):
    if not isinstance(journal, PartialJournal):
        raise ValueError("Verified partial journal required")
    scope, evidence = ident(account_scope), ident(scope_evidence_ref)
    cut = clock(as_of)
    if not isinstance(selections, list) or len(selections) < 2:
        raise ValueError("Select at least two independent positions")
    keys = {}
    for s in selections:
        if not isinstance(s, dict) or set(s) != {"trade_id", "row_hash"}:
            raise ValueError("Explicit revision selection required")
        tid, h = ident(s["trade_id"]), ident(s["row_hash"])
        if tid in keys:
            raise ValueError("Duplicate trade selection")
        keys[tid] = h
    with journal.transaction():
        orders, lineage = [], []
        grouping = None
        for tid, h in sorted(keys.items()):
            rows = journal._history(tid)
            if not rows or rows[-1]["row_hash"] != h:
                raise ValueError("Missing or stale partial revision")
            row = rows[-1]; raw = row["input"]; saved = row["review"]["fill_review"]
            if raw["trade_id"] != tid or digest(saved["payload"]) != saved["payload_sha256"]:
                raise ValueError("Saved accounting identity mismatch")
            q = decode(raw)
            if clock(q["as_of"]) != cut:
                raise ValueError("Common snapshot cutoff required")
            group = (raw["day"], raw["session"])
            if grouping is not None and group != grouping:
                raise ValueError("Common journal date and session required")
            grouping = group
            orders.append({k:q[k] for k in ("trade_id", "order_id", "side", "order", "events", "risk")})
            parent = journal.parent(raw)
            warnings = []
            if parent["row_hash"] != raw["parent_row_hash"]:
                warnings.append("parent_has_newer_revision")
            if parent["review"]["reported_status"] == "no_trade_reported":
                warnings.append("latest_parent_reports_no_trade")
            lineage.append(dict(trade_id=tid, order_id=raw["order_id"], revision=row["revision"], row_hash=h,
                parent_row_hash=raw["parent_row_hash"], parent_warnings=warnings,
                accounting_sha256=saved["payload_sha256"]))
        result = review(as_of=cut, account_scope=scope, orders=orders)
        expected = {r["trade_id"]:r["accounting_sha256"] for r in lineage}
        if {r["trade_id"]:r["accounting_sha256"] for r in result["orders"]} != expected:
            raise ValueError("Saved accounting reproduction mismatch")
        body = dict(format="fede_saved_multi_order_risk/v1", account_scope=scope, scope_evidence_ref=evidence,
            day=grouping[0], session=grouping[1], as_of=cut.isoformat(), revisions=lineage, risk_review=result,
            persisted_records_verified=True, selected_subset_only=True, legacy_positions_included=False,
            account_membership_authenticated=False, account_coverage_verified=False,
            ledger_mutated=False, remaining_account_risk_budget_usd=None,
            slot_released_by_exit=False, execution_authorized=False)
        return dict(body, attachment_sha256=digest(body))


def export(*, journal, account_scope, scope_evidence_ref, as_of, selections, destination):
    r = from_store(journal=journal, account_scope=account_scope, scope_evidence_ref=scope_evidence_ref,
                   as_of=as_of, selections=selections)
    write_new(Path(destination), canonical(r).encode("utf-8"))
    return r


def read_selection(path):
    """Read an explicit selection packet; the store revalidates all revisions."""
    from datetime import datetime
    from fede_local_journal_ui import strict_json
    with Path(path).open("rb") as f:
        data = f.read(2*1024*1024+1)
    if len(data)>2*1024*1024:
        raise ValueError("Selection packet too large")
    q = strict_json(data.decode("utf-8-sig"))
    if not isinstance(q, dict) or set(q)!={"account_scope","scope_evidence_ref","as_of","selections"} or not isinstance(q["as_of"],str):
        raise ValueError("Exact multi-order selection packet required")
    q["as_of"] = clock(datetime.fromisoformat(q["as_of"]))
    ident(q["account_scope"]); ident(q["scope_evidence_ref"])
    return q
