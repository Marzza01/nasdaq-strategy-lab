"""Reproduce a saved partial position and compare break-even, without ledger writes."""
from pathlib import Path
from fede_mnq_fifo_break_even import review
from fede_2026_bound_context_review import digest
from fede_2026_opportunity_ledger_review import ident
from fede_partial_journal_store import PartialJournal, decode
from fede_local_journal_store import canonical
from fede_local_journal_backup import write_new


def from_store(*, journal, trade_id, row_hash):
    if not isinstance(journal, PartialJournal):
        raise ValueError("Verified partial journal required")
    ident(trade_id); ident(row_hash)
    with journal.transaction():
        rows = journal._history(trade_id)
        if not rows or rows[-1]["row_hash"] != row_hash:
            raise ValueError("Missing or stale partial revision")
        row = rows[-1]
        raw = row["input"]
        saved = row["review"]["fill_review"]
        p = saved["payload"]
        if raw["trade_id"] != trade_id or digest(p) != saved["payload_sha256"]:
            raise ValueError("Saved accounting identity mismatch")
        q = decode(raw)
        stop = p["initial_stop_ticks"] if p["remaining_contracts"] else None
        comparison = review(**{k:q[k] for k in ("as_of", "side", "order", "events", "risk")}, reported_stop_ticks=stop)
        if comparison["accounting_sha256"] != saved["payload_sha256"]:
            raise ValueError("Saved accounting reproduction mismatch")
        parent = journal.parent(raw)
        warnings = []
        if parent["row_hash"] != raw["parent_row_hash"]:
            warnings.append("parent_has_newer_revision")
        if parent["review"]["reported_status"] == "no_trade_reported":
            warnings.append("latest_parent_reports_no_trade")
        body = dict(format="fede_saved_fifo_break_even/v1", trade_id=trade_id,
                    order_id=raw["order_id"], revision=row["revision"], row_hash=row_hash,
                    as_of=raw["as_of"], parent_row_hash=raw["parent_row_hash"], parent_warnings=warnings,
                    fill_accounting_sha256=saved["payload_sha256"],
                    projection_stop_basis="declared_initial_stop_scenario" if stop is not None else "flat_no_stop",
                    current_broker_stop_ticks=None, comparison=comparison,
                    persisted_record_verified=True, broker_protection_authenticated=False,
                    ledger_mutated=False, slot_released_by_exit=False, realized_profit_releases_budget=False,
                    stop_amendment_authorized=False, execution_authorized=False)
        return dict(body, attachment_sha256=digest(body))


def export(*, journal, trade_id, row_hash, destination):
    result = from_store(journal=journal, trade_id=trade_id, row_hash=row_hash)
    write_new(Path(destination), canonical(result).encode("utf-8"))
    return result
