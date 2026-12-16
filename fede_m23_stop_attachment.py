"""Read-only stop chronology from replay-verified M2/M3 dossier snapshots."""
from datetime import datetime, timedelta
from pathlib import Path
from fede_stop_reference_review import review, clock, digest
from fede_day17_19_execution_review import ticks



def native_binding(request, sequence, economic, decision, basecut):
    """Reconcile the complete native prefix even for a minute-based stop."""
    q = request["review"]
    tape = q.get("tape")
    if not isinstance(tape, dict) or set(tape) != {"feed_id", "provenance", "bars"}:
        raise ValueError("Half-minute decision requires supplied native tape")
    if (not isinstance(tape["feed_id"], str) or not tape["feed_id"].strip() or
            tape["feed_id"] != request.get("feed_id") or
            tape["provenance"] not in ("declared_observed_30s", "synthetic_test")):
        raise ValueError("Native tape identity mismatch")
    if (sequence.get("format") != "fede_august_m3_sequence/v2" or
            sequence.get("cut") != decision.isoformat() or sequence.get("completed_minute_cut") != basecut.isoformat()):
        raise ValueError("Half-minute sequence cutoff mismatch")
    minute, rows = q["bars"], tape["bars"]
    if not isinstance(minute, list) or not minute or not isinstance(rows, list) or len(rows) != 2*len(minute)+1:
        raise ValueError("Native prefix length mismatch")
    origin = clock(datetime.fromisoformat(minute[0]["timestamp"]))
    step = timedelta(seconds=30)
    if origin.microsecond or origin.second or origin + len(rows)*step != decision:
        raise ValueError("Native prefix cutoff mismatch")
    def normalize(row, expected):
        if set(row) != {"timestamp", "open", "high", "low", "close"} or clock(datetime.fromisoformat(row["timestamp"])) != expected:
            raise ValueError("Native prefix chronology or schema mismatch")
        b = {k:ticks(row[k]) for k in ("open","high","low","close")}
        if not b["low"] <= min(b["open"],b["close"]) <= max(b["open"],b["close"]) <= b["high"]:
            raise ValueError("Native prefix OHLC mismatch")
        return b
    native = [normalize(b, origin+i*step) for i,b in enumerate(rows)]
    for i,b in enumerate(minute):
        m = normalize(b, origin+2*i*step)
        a,z = native[2*i:2*i+2]
        if m != dict(open=a["open"], high=max(a["high"],z["high"]), low=min(a["low"],z["low"]), close=z["close"]):
            raise ValueError("Native prefix does not reconcile to completed minutes")
    from fede_2026_bound_context_review import digest as source_digest
    if source_digest({k:v for k,v in sequence.items() if k != "review_sha256"}) != sequence.get("review_sha256"):
        raise ValueError("Native sequence hash mismatch")
    # The sequence producer hashes UTC clocks and integer OHLC ticks.
    h = source_digest(dict(origin=origin.isoformat(),cut=decision.isoformat(),bars=native))
    trigger = sequence.get("trigger")
    if (not isinstance(trigger, dict) or trigger.get("prefix_sha256") != h or economic.get("trigger_prefix_sha256") != h or
            trigger.get("feed_id") != tape["feed_id"] or trigger.get("provenance") != tape["provenance"]):
        raise ValueError("Native prefix binding mismatch")
    if (trigger.get("minute_ohlc_reconciled") is not True or type(trigger.get("reconciled_complete_minutes")) is not int or
            trigger.get("reconciled_complete_minutes") != len(minute) or
            trigger.get("trailing_half_independently_reconciled") is not False or economic.get("trailing_half_independently_reconciled") is not False or
            economic.get("stop_cadence_is_reviewer_choice") is not True):
        raise ValueError("Native reconciliation status mismatch")
    return dict(native_prefix_sha256=h, native_feed_id=tape["feed_id"], native_provenance=tape["provenance"],
                reconciled_complete_minutes=len(minute), trailing_half_independently_reconciled=False,
                stop_cadence_is_reviewer_choice=True)


def project(*, model, request, result):
    """Diagnostic on supplied snapshot; only from_store verifies replay."""
    if model not in ("M2", "M3"):
        raise ValueError("Explicit M2 or M3 required")
    q = request["review"]
    e = result.get("economic")
    if e is None:
        raise ValueError("Persisted economics required")
    v2 = model == "M3" and request.get("review_version") == 2
    if e["format"] != f"fede_august_{model.lower()}_economic/v{2 if v2 else 1}":
        raise ValueError("Economic model mismatch")
    if (digest({k:v for k,v in e.items() if k != "economic_sha256"}) != e["economic_sha256"] or
            digest(request["economic_plan"]) != e["plan_sha256"] or
            result["sequence"]["review_sha256"] != e["sequence_sha256"]):
        raise ValueError("Economic binding mismatch")
    if any(e.get(k) is not False for k in ("execution_authorized", "trade_signal", "backtest_trade", "live_order")):
        raise ValueError("Research snapshot required")
    decision = clock(datetime.fromisoformat(q["cut"]))
    if clock(datetime.fromisoformat(e["known_at"])) != decision:
        raise ValueError("Decision cutoff mismatch")
    basecut = clock(datetime.fromisoformat(e["completed_minute_cut"])) if v2 else decision
    if v2 and basecut != decision-timedelta(seconds=30):
        raise ValueError("Completed minute cutoff mismatch")
    ref = e["stop_reference"]
    plan = request["economic_plan"]
    if (clock(datetime.fromisoformat(plan["stop_bar"])) != clock(datetime.fromisoformat(ref["bar"])) or
            plan["stop_buffer_ticks"] != ref["buffer_ticks"] or ticks(plan["entry_reference"]) != e["entry_ticks"]):
        raise ValueError("Declared stop plan mismatch")
    cadence = ref["cadence_seconds"] if v2 else 60
    if type(cadence) is not int or cadence not in (30,60) or (v2 and cadence != plan["stop_cadence_seconds"]):
        raise ValueError("Invalid stop cadence")
    if cadence == 30 and (not v2 or q.get("tape") is None):
        raise ValueError("30s stop requires supplied native tape")
    native = native_binding(request, result["sequence"], e, decision, basecut) if v2 else None
    raw = q["tape"]["bars"] if cadence == 30 else q["bars"]
    bars = [dict(timestamp=clock(datetime.fromisoformat(b["timestamp"])),
                 **{k:ticks(b[k]) for k in ("open","high","low","close")}) for b in raw]
    anchor = clock(datetime.fromisoformat(ref["bar"]))
    step = timedelta(seconds=cadence)
    selected = decision if cadence == 30 else basecut
    matches = [b for b in bars if b["timestamp"] == anchor]
    side = q["side"]
    if (type(side) is not int or side not in (-1,1) or len(matches) != 1 or
            matches[0]["low" if side == 1 else "high"] != ref["extreme_ticks"]):
        raise ValueError("Stop candle extreme mismatch")
    h = digest(dict(model=model, economic_sha256=e["economic_sha256"], reference=ref))
    chronology = review(bars=bars, cut=selected, side=side, cadence_seconds=cadence,
        reference_id=h, reference_ticks=ref["extreme_ticks"], reference_available_at=anchor+step,
        selected_at=selected, entry_ticks=e["entry_ticks"], buffer_ticks=ref["buffer_ticks"],
        stop_ticks=e["initial_stop_ticks"])
    body = dict(format="fede_m23_stop_attachment/v1", model=model, request_sha256=digest(request),
        economic_sha256=e["economic_sha256"], sequence_sha256=e["sequence_sha256"],
        decision_cut=decision.isoformat(), observation_cut=selected.isoformat(),
        completed_minute_cut=basecut.isoformat(), stop_reference=ref, chronology=chronology,
        trailing_half_excluded_from_stop_observation=v2 and cadence==60,
        tape_provenance=q["tape"]["provenance"] if cadence==30 else None,
        persisted_record_verified=False, provider_authenticated=False,
        source_stop_rule_confirmed=False, stop_fill_confirmed=False, execution_authorized=False)
    if v2:
        body.update(native_decision_evidence=native, chronology_selection_is_observation_boundary=selected!=decision)
    return dict(body, attachment_sha256=digest(body))


def from_store(*, model, store, row_hash):
    if model == "M2":
        from fede_m2_dossier417 import M2Store as Store
    elif model == "M3":
        from fede_m3_dossier420 import M3Store as Store
    else:
        raise ValueError("Explicit M2 or M3 required")
    if not isinstance(store, Store):
        raise ValueError("Wrong dossier store")
    rows = [r for r in store.history() if r["row_hash"] == row_hash]
    if len(rows) != 1:
        raise ValueError("Unknown dossier revision")
    row = rows[0]
    result = project(model=model, request=row["request"], result=row["result"])
    body = {k:v for k,v in result.items() if k != "attachment_sha256"}
    body.update(evidence_row_hash=row_hash, dossier_id=row["dossier_id"],
                dossier_revision=row["revision"], persisted_record_verified=True)
    return dict(body, attachment_sha256=digest(body))


def export(*, model, store, row_hash, destination):
    from fede_local_journal_backup import write_new
    from fede_local_journal_store import canonical
    result = from_store(model=model, store=store, row_hash=row_hash)
    write_new(Path(destination), canonical(result).encode("utf-8"))
    return result
