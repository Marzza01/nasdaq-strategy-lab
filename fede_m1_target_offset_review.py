"""Read-only M1 TP-offset path delta; geometry, never an obstacle selector."""
from hashlib import sha256
import json

TFS = ("1", "2", "3", "5", "15")


def digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()


def review(attachment):
    """Compare reference vs declared TP at the same planned entry and cutoff."""
    if attachment.get("format") != "fede_m1_objective_path_attachment/v1":
        raise ValueError("M1 path attachment required")
    if digest({k: v for k, v in attachment.items() if k != "attachment_sha256"}) != attachment.get("attachment_sha256"):
        raise ValueError("Attachment integrity mismatch")
    if any(attachment.get(k) is not False for k in ("execution_authorized", "trade_signal", "backtest_trade", "live_order")):
        raise ValueError("Research attachment required")
    side = attachment["direction"]
    if type(side) is not int or side not in (-1, 1):
        raise ValueError("Invalid direction")
    a, b = (attachment["paths"][key] for key in ("entry_to_reference", "entry_to_declared_tp"))
    entry = a["anchor_ticks"]
    if type(entry) is not int or entry <= 0 or type(b["anchor_ticks"]) is not int or entry != b["anchor_ticks"]:
        raise ValueError("Path anchors differ")
    for path in (a, b):
        target = path["target_ticks"]
        if (type(target) is not int or target <= 0 or side * (target - entry) <= 0 or
                type(path["distance_ticks"]) is not int or path["distance_ticks"] != side * (target - entry) or
                path["status"] != "geometry_only" or set(path["timeframes"]) != set(TFS)):
            raise ValueError("Invalid forward path")
    offset = side * (b["target_ticks"] - a["target_ticks"])
    if type(attachment["directional_offset_ticks"]) is not int or offset != attachment["directional_offset_ticks"]:
        raise ValueError("Target offset mismatch")

    def overlap(z, target):
        lo, hi = sorted((entry, target))
        return max(0, min(hi, z["upper_ticks"]) - max(lo, z["lower_ticks"]))

    def zones(view, target):
        out = {}
        for z in view["zones"]:
            rid = z["reference_id"]
            if not isinstance(rid, str) or not rid.strip():
                raise ValueError("Invalid path reference")
            if rid in out:
                raise ValueError("Duplicate path reference")
            if (any(type(z[k]) is not int for k in ("lower_ticks", "upper_ticks", "path_overlap_ticks")) or
                    not 0 < z["lower_ticks"] < z["upper_ticks"]):
                raise ValueError("Invalid zone tick geometry")
            width = overlap(z, target)
            if width <= 0 or width != z["path_overlap_ticks"]:
                raise ValueError("Path overlap mismatch")
            out[rid] = z
        return out

    results = {}
    for tf in TFS:
        av, bv = a["timeframes"][tf], b["timeframes"][tf]
        n = av["complete_bars"]
        if (type(n) is not int or n < 0 or type(bv["complete_bars"]) is not int or n != bv["complete_bars"] or
                av["inventory_available"] is not (n >= 3) or bv["inventory_available"] is not (n >= 3)):
            raise ValueError("Path coverage mismatch")
        if av["inventory_available"] is False:
            if av["zones"] is not None or bv["zones"] is not None:
                raise ValueError("Unavailable inventory has zones")
            results[tf] = dict(complete_bars=av["complete_bars"], inventory_available=False,
                               added=None, removed=None, resized=None, unchanged=None)
            continue
        if av["inventory_available"] is not True:
            raise ValueError("Invalid coverage flag")
        x, y = zones(av, a["target_ticks"]), zones(bv, b["target_ticks"])
        added, removed = sorted(y.keys() - x.keys()), sorted(x.keys() - y.keys())
        if (offset >= 0 and removed) or (offset <= 0 and added):
            raise ValueError("Non-nested target paths")
        for rid in sorted(x.keys() | y.keys()):
            z = x[rid] if rid in x else y[rid]
            if (rid in x) != (overlap(z, a["target_ticks"]) > 0) or (rid in y) != (overlap(z, b["target_ticks"]) > 0):
                raise ValueError("Path membership mismatch")
        resized, unchanged = [], []
        for rid in sorted(x.keys() & y.keys()):
            before, after = x[rid], y[rid]
            if {k: v for k, v in before.items() if k != "path_overlap_ticks"} != {k: v for k, v in after.items() if k != "path_overlap_ticks"}:
                raise ValueError("Reference evidence changed")
            delta = after["path_overlap_ticks"] - before["path_overlap_ticks"]
            if (offset == 0 and delta) or delta * offset < 0:
                raise ValueError("Non-nested overlap widths")
            if delta:
                resized.append(dict(reference_id=rid, before_ticks=before["path_overlap_ticks"],
                                    after_ticks=after["path_overlap_ticks"], delta_ticks=delta))
            else:
                unchanged.append(rid)
        results[tf] = dict(complete_bars=av["complete_bars"], inventory_available=True,
                           added=[y[rid] for rid in added], removed=[x[rid] for rid in removed],
                           resized=resized, unchanged=unchanged)
    body = dict(format="fede_m1_target_offset_review/v1", attachment_sha256=attachment["attachment_sha256"],
                record_id=attachment["record_id"], cut=attachment["cut"], direction=side, entry_ticks=entry,
                reference_ticks=a["target_ticks"], declared_tp_ticks=b["target_ticks"], directional_offset_ticks=offset,
                timeframes=results, scope="same_completed_prefix_and_planned_entry_geometry_only",
                checksums_are_not_authentication=True, source_obstacle_rule_confirmed=False,
                source_target_rule_confirmed=False, execution_authorized=False, trade_signal=False,
                backtest_trade=False, live_order=False)
    return dict(body, review_sha256=digest(body))


def from_store(*, store, row_hash):
    """Reproduce the persisted objective attachment before comparing paths."""
    from fede_m1_objective_path_attachment import from_store as attachment_from_store

    attachment = attachment_from_store(store=store, row_hash=row_hash)
    if (attachment.get("evidence_row_hash") != row_hash or
            attachment.get("persisted_record_verified") is not True):
        raise ValueError("Persisted objective attachment identity mismatch")
    result = review(attachment)
    body = {k: v for k, v in result.items() if k != "review_sha256"}
    body.update(evidence_row_hash=row_hash, observer_row_hash=attachment["observer_row_hash"],
                observer_seq=attachment["observer_seq"],
                objective_declaration_sha256=attachment["objective_declaration_sha256"],
                persisted_record_verified=True)
    return dict(body, review_sha256=digest(body))


def export(*, store, row_hash, destination):
    from fede_local_journal_backup import write_new
    from pathlib import Path

    result = from_store(store=store, row_hash=row_hash)
    write_new(Path(destination), json.dumps(result, ensure_ascii=False, sort_keys=True,
              separators=(",", ":"), allow_nan=False).encode("utf-8"))
    return result
