"""Read-only M2/M3 target-path comparison. No target selection or execution."""
import json
from hashlib import sha256

M2_TFS = ("1", "2", "3", "5", "15")
M3_TFS = ("60", "120", "180", "300", "900", "1800", "3600")


def digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()


def compare(a, b, side, tfs, id_key):
    entry = a["anchor_ticks"]
    if type(entry) is not int or entry <= 0 or type(b["anchor_ticks"]) is not int or b["anchor_ticks"] != entry:
        raise ValueError("Path anchors differ")
    for p in (a, b):
        t = p["target_ticks"]
        if (type(t) is not int or t <= 0 or side * (t-entry) <= 0 or
                type(p["distance_ticks"]) is not int or p["distance_ticks"] != side * (t-entry) or
                p["status"] != "geometry_only" or set(p["timeframes"]) != set(tfs)):
            raise ValueError("Invalid forward path or timeframe inventory")
    offset = side * (b["target_ticks"]-a["target_ticks"])
    def width(z, target):
        lo, hi = sorted((entry, target))
        return max(0, min(hi, z["upper_ticks"])-max(lo, z["lower_ticks"]))
    def index(v, target):
        out = {}
        for z in v["zones"]:
            key = z[id_key]
            if not isinstance(key, str) or not key.strip():
                raise ValueError("Invalid zone identity")
            if (any(type(z[k]) is not int for k in ("lower_ticks", "upper_ticks", "path_overlap_ticks")) or
                    not 0 < z["lower_ticks"] < z["upper_ticks"]):
                raise ValueError("Invalid zone tick geometry")
            if key in out or width(z, target) <= 0 or width(z, target) != z["path_overlap_ticks"]:
                raise ValueError("Invalid or duplicate zone overlap")
            out[key] = z
        return out
    result = {}
    for tf in tfs:
        x, y = a["timeframes"][tf], b["timeframes"][tf]
        n = x["complete_bars"]
        if (type(n) is not int or n < 0 or type(y["complete_bars"]) is not int or n != y["complete_bars"] or
                x["inventory_available"] is not (n >= 3) or y["inventory_available"] is not (n >= 3)):
            raise ValueError("Path coverage mismatch")
        if n < 3:
            if x["zones"] is not None or y["zones"] is not None:
                raise ValueError("Unavailable inventory has zones")
            result[tf] = dict(complete_bars=n, inventory_available=False,
                              added=None, removed=None, resized=None, unchanged=None)
            continue
        xx, yy = index(x, a["target_ticks"]), index(y, b["target_ticks"])
        added, removed, resized, unchanged = [], [], [], []
        for key in sorted(xx.keys() | yy.keys()):
            before, after = xx.get(key), yy.get(key)
            z = before if before is not None else after
            wa, wb = width(z, a["target_ticks"]), width(z, b["target_ticks"])
            if (before is not None) != (wa > 0) or (after is not None) != (wb > 0):
                raise ValueError("Path membership mismatch")
            if before is None: added.append(after)
            elif after is None: removed.append(before)
            else:
                if {k:v for k,v in before.items() if k!="path_overlap_ticks"} != {k:v for k,v in after.items() if k!="path_overlap_ticks"}:
                    raise ValueError("Zone evidence changed")
                if wa != wb: resized.append({id_key:key, "before_ticks":wa, "after_ticks":wb, "delta_ticks":wb-wa})
                else: unchanged.append(key)
        result[tf] = dict(complete_bars=n, inventory_available=True, added=added,
                          removed=removed, resized=resized, unchanged=unchanged)
    return dict(entry_ticks=entry, reference_ticks=a["target_ticks"], tp_ticks=b["target_ticks"],
                directional_offset_ticks=offset, timeframes=result)


def review(attachment):
    model = {"fede_m2_objective_path_attachment/v1":"M2", "fede_m3_objective_path_attachment/v1":"M3"}.get(attachment.get("format"))
    if model is None: raise ValueError("M2 or M3 attachment required")
    if digest({k:v for k,v in attachment.items() if k!="attachment_sha256"}) != attachment.get("attachment_sha256"):
        raise ValueError("Attachment integrity mismatch")
    if any(attachment.get(k) is not False for k in ("execution_authorized","trade_signal","backtest_trade","live_order")):
        raise ValueError("Research attachment required")
    side = attachment["direction"]
    if type(side) is not int or side not in (-1,1): raise ValueError("Invalid direction")
    paths = attachment["paths"]
    tp = paths["entry_to_declared_tp"]
    if model == "M2":
        comparisons = {"final_reference":compare(paths["entry_to_reference"],tp,side,M2_TFS,"reference_id")}
        if type(attachment["directional_offset_ticks"]) is not int or comparisons["final_reference"]["directional_offset_ticks"] != attachment["directional_offset_ticks"]:
            raise ValueError("Declared offset mismatch")
        unit, native = "minutes", None
    else:
        native = attachment["native_30s_available"]
        if type(native) is not bool or type(attachment["observation_cadence_seconds"]) is not int or attachment["observation_cadence_seconds"] != (30 if native else 60):
            raise ValueError("Observation cadence mismatch")
        if (attachment["native_prefix_sha256"] is not None) != native or attachment["partial_minute_used_for_formation"] is not False:
            raise ValueError("Invalid native prefix or formation scope")
        tfs = (("30",)+M3_TFS) if native else M3_TFS
        near, far = paths["entry_to_destination_near"], paths["entry_to_destination_far"]
        if side*(far["target_ticks"]-near["target_ticks"]) <= 0: raise ValueError("Invalid destination edge order")
        comparisons = {"destination_near":compare(near,tp,side,tfs,"zone_id"),
                       "destination_far":compare(far,tp,side,tfs,"zone_id")}
        # The TP can end before both edges. Check those two paths directly as well.
        compare(near,far,side,tfs,"zone_id")
        unit = "seconds"
    body = dict(format="fede_m23_target_offset_review/v1",model=model,attachment_sha256=attachment["attachment_sha256"],
                request_sha256=attachment["request_sha256"],economic_sha256=attachment["economic_sha256"],
                cut=attachment["cut"],direction=side,timeframe_unit=unit,native_30s_available=native,
                comparisons=comparisons,checksums_are_not_authentication=True,
                source_target_rule_confirmed=False,source_obstacle_rule_confirmed=False,
                execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    if model == "M3":
        body.update(destination_id=attachment["destination_id"],native_prefix_sha256=attachment["native_prefix_sha256"],
                    native_provenance=attachment["native_provenance"],completed_minute_cut=attachment["completed_minute_cut"],
                    trailing_half_used=attachment["trailing_half_used"],
                    trailing_half_independently_reconciled=attachment["trailing_half_independently_reconciled"])
    else:
        body.update(final_reference_id=attachment["final_reference_id"],intermediate_reference_id=attachment["intermediate_reference_id"])
    return dict(body,review_sha256=digest(body))


def from_store(*, model, store, row_hash):
    """Reproduce the explicitly chosen M2 or M3 dossier before comparing."""
    if model == "M2":
        from fede_m2_objective_path_attachment import from_store as reproduce
    elif model == "M3":
        from fede_m3_objective_path_attachment import from_store as reproduce
    else:
        raise ValueError("Explicit M2 or M3 model required")
    attachment = reproduce(store=store, row_hash=row_hash)
    if (attachment.get("format") != f"fede_{model.lower()}_objective_path_attachment/v1" or
            attachment.get("evidence_row_hash") != row_hash or
            attachment.get("persisted_record_verified") is not True):
        raise ValueError("Persisted dossier identity mismatch")
    result = review(attachment)
    body = {k: v for k, v in result.items() if k != "review_sha256"}
    body.update(evidence_row_hash=row_hash, dossier_id=attachment["dossier_id"],
                dossier_revision=attachment["dossier_revision"],
                persisted_record_verified=True)
    return dict(body, review_sha256=digest(body))


def export(*, model, store, row_hash, destination):
    from pathlib import Path
    from fede_local_journal_backup import write_new

    result = from_store(model=model, store=store, row_hash=row_hash)
    write_new(Path(destination), json.dumps(result, ensure_ascii=False, sort_keys=True,
              separators=(",", ":"), allow_nan=False).encode("utf-8"))
    return result
