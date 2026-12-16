"""Read-only chronology of an explicitly bound M1 structural stop."""
from datetime import datetime, timedelta
from pathlib import Path
from fede_stop_reference_review import review as chronology, clock, digest


def project(*, bars, declaration, risk, scope, history_available_at=None):
    """The supplied prefix is already validated by the observer/history adapters."""
    stop = declaration.get("structural_stop")
    if stop is None:
        raise ValueError("Explicit structural stop required")
    if scope not in ("observer_prefix", "bound_current_session") or stop.get("scope", "observer_prefix") != scope:
        raise ValueError("Stop scope mismatch")
    ref = stop["reference"]
    cut = clock(datetime.fromisoformat(declaration["known_at"]))
    known = clock(datetime.fromisoformat(ref["available_at"]))
    if scope == "bound_current_session":
        if history_available_at is None or stop["history_sha256"] != declaration["history_sha256"]:
            raise ValueError("Bound history required")
        geometry = clock(datetime.fromisoformat(ref["geometry_available_at"]))
        if known != max(geometry, clock(history_available_at)):
            raise ValueError("Reference availability mismatch")
    else:
        if history_available_at is not None or "geometry_available_at" in ref:
            raise ValueError("Unexpected expanded reference")
        geometry = known
    if risk["initial_stop_ticks"] != stop["price_ticks"]:
        raise ValueError("Risk stop mismatch")
    args = dict(bars=bars, cut=cut, side=risk["side"], cadence_seconds=60,
                reference_id=ref["reference_id"], reference_ticks=ref["price_ticks"],
                selected_at=cut, entry_ticks=risk["entry_ticks"], buffer_ticks=stop["buffer_ticks"],
                stop_ticks=stop["price_ticks"])
    # A partially elapsed minute is not wholly observable after archive delivery.
    step = timedelta(minutes=1)
    remainder = (known-clock(bars[0]["timestamp"])) % step
    observation_start = known + (step-remainder if remainder else timedelta(0))
    observed = chronology(**args, reference_available_at=observation_start)
    if observed["risk_distance_ticks"] != stop["risk_distance_ticks"]:
        raise ValueError("Risk distance mismatch")
    historical = chronology(**args, reference_available_at=geometry) if geometry != known else observed
    return dict(scope=scope, geometry_available_at=geometry.isoformat(),
                reference_available_at=known.isoformat(), observation_start_at=observation_start.isoformat(), history_available_at=None if history_available_at is None else clock(history_available_at).isoformat(),
                retrospective_geometry=historical, after_declared_availability=observed,
                retrospective_events_are_not_timely_evidence=True)


def review(*, objective_binding_sha256, output, prefix_rows, record_id, context_packet, plan, selection, htf_history=None):
    from fede_2026_m1_objective_risk_binding import review_objective_risk
    from fede_2026_bound_context_review import digest as source_digest
    from fede_2026_model_review_contract import bound_minute_prefix, validate_htf_history
    from fede_day17_19_execution_review import ticks
    base = review_objective_risk(output=output, prefix_rows=prefix_rows, record_id=record_id,
        context_packet=context_packet, plan=plan, selection=selection, htf_history=htf_history)
    d = base["objective_declaration"]
    if source_digest(d) != objective_binding_sha256 or base["objective_declaration_sha256"] != objective_binding_sha256:
        raise ValueError("Objective declaration binding mismatch")
    if "structural_stop" not in d:
        raise ValueError("Explicit structural stop required")
    p = output["payload"]
    cut = clock(datetime.fromisoformat(p["cut"]))
    if clock(datetime.fromisoformat(d["known_at"])) != cut or d["record_id"] != record_id:
        raise ValueError("Decision identity mismatch")
    matches = [o for o in p["observations"] if o["cadence"] == 60 and any(c["record_id"] == record_id for c in o["candidate_geometry"])]
    if len(matches) != 1:
        raise ValueError("M1 observation absent or ambiguous")
    minute = bound_minute_prefix(p, prefix_rows, matches[0]["completed_bars"])
    raw = [dict(timestamp=b.start, open=b.open, high=b.high, low=b.low, close=b.close) for b in minute]
    scope = d["structural_stop"].get("scope", "observer_prefix")
    known = None
    if scope == "bound_current_session":
        if htf_history is None or htf_history["payload_sha256"] != d["history_sha256"]:
            raise ValueError("Bound history identity mismatch")
        parts, _ = validate_htf_history(htf_history, config_sha256=p["config_sha256"], input_kind=p["input_kind"],
            feed_id=prefix_rows[0]["feed_id"], contract=prefix_rows[0]["contract"], origin=minute[0].start, cut=cut)
        raw = parts[-1] + raw
        known = clock(datetime.fromisoformat(htf_history["payload"]["available_at"]))
    bars = [dict(timestamp=b["timestamp"], **{k:ticks(b[k]) for k in ("open", "high", "low", "close")}) for b in raw]
    analysis = project(bars=bars, declaration=d, risk=base["declared_risk_review"]["risk_plan"], scope=scope, history_available_at=known)
    body = dict(format="fede_m1_stop_attachment/v1", record_id=record_id, objective_declaration_sha256=objective_binding_sha256,
                observer_payload_sha256=output["payload_sha256"], observer_prefix_sha256=p["prefix_sha256"],
                history_sha256=d["history_sha256"], risk_plan_sha256=d["risk_plan_sha256"], stop_reference=d["structural_stop"],
                analysis=analysis, prior_complete_sessions_used_for_stop_observation=False, persisted_record_verified=False,
                source_stop_rule_confirmed=False, stop_fill_confirmed=False, execution_authorized=False,
                trade_signal=False, backtest_trade=False, live_order=False)
    return dict(body, attachment_sha256=digest(body))


def from_store(*, store, row_hash):
    from fede_m1_evidence_store import restore
    from fede_local_journal_ui import strict_json
    with store.transaction():
        matches = [r for r in store._history() if r["row_hash"] == row_hash and r["kind"] == "objective_risk"]
        if len(matches) != 1:
            raise ValueError("Persisted objective risk record absent")
        row = matches[0]; q = restore(row["input"])
        seq = q.pop("observer_seq"); anchor = q.pop("observer_row_hash")
        parent = store.observer.db.execute("SELECT output,row_hash FROM observer_events WHERE seq=?", (seq,)).fetchone()
        if parent is None or parent[1] != anchor:
            raise ValueError("Observer anchor mismatch")
        r = review(output=strict_json(parent[0]), prefix_rows=store.observer.observer.rows[:seq],
                   objective_binding_sha256=row["result"]["objective_declaration_sha256"], **q)
        body = {k:v for k,v in r.items() if k != "attachment_sha256"}
        body.update(evidence_row_hash=row_hash, observer_seq=seq, observer_row_hash=anchor, persisted_record_verified=True)
        return dict(body, attachment_sha256=digest(body))


def export(*, store, row_hash, destination):
    from fede_local_journal_backup import write_new
    from fede_local_journal_store import canonical
    r = from_store(store=store, row_hash=row_hash)
    write_new(Path(destination), canonical(r).encode("utf-8"))
    return r
