#!/usr/bin/env python3
"""Human-evidence validator for Fede's 2026 M1/M2/M3 model adjudications.

It validates a reviewer-authored record. It does not detect sweeps, POIs,
FVG/IFVG, trend, targets, or classify a chart into M1/M2/M3.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import re
from typing import Any

STRATEGY_VERSION = "DEFINITIVE_2026"
CANONICAL_SOURCE_ID = "descript:7ed08016-2e15-4725-b320-2f77bd61776f/a06d31bf-1ca0-4a8e-a6c7-0d893480d6f0"
CANONICAL_SOURCE_REF = "https://web.descript.com/7ed08016-2e15-4725-b320-2f77bd61776f/a06d31bf-1ca0-4a8e-a6c7-0d893480d6f0"
SOURCE_DURATION_SECONDS = 1345.944671
MODELS = {"M1", "M2", "M3"}
SESSIONS = {"ASIA", "NY_AM"}
DECISIONS = {"PENDING", "CONFIRMED", "REJECTED"}
TREND_ALIGNMENT = {"ALIGNED", "COUNTERTREND", "UNCLEAR", "NOT_ASSESSED"}
_TIMECODE_RE = re.compile(r"^\d{2}:\d{2}(?::\d{2})?$")


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _mapping(value: Any) -> bool:
    return isinstance(value, dict)


def _timecode_seconds(value: Any) -> int | None:
    if not isinstance(value, str) or not _TIMECODE_RE.fullmatch(value):
        return None
    parts = [int(part) for part in value.split(":")]
    if len(parts) == 2:
        minutes, seconds = parts
        if seconds >= 60:
            return None
        return minutes * 60 + seconds
    hours, minutes, seconds = parts
    if minutes >= 60 or seconds >= 60:
        return None
    return hours * 3600 + minutes * 60 + seconds


def _aware_timestamp(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed


def _section(record: dict, key: str, errors: list[str]) -> dict:
    value = record.get(key)
    if not _mapping(value):
        errors.append(f"{key}: debe ser un objeto")
        return {}
    return value


def _require_text(obj: dict, key: str, path: str, errors: list[str]) -> None:
    if not _nonempty(obj.get(key)):
        errors.append(f"{path}.{key}: falta texto/evidencia")


def _require_bool(obj: dict, key: str, path: str, errors: list[str]) -> None:
    if not isinstance(obj.get(key), bool):
        errors.append(f"{path}.{key}: debe ser un booleano explícito")


def _require_true(obj: dict, key: str, path: str, errors: list[str]) -> None:
    _require_bool(obj, key, path, errors)
    if obj.get(key) is not True:
        errors.append(f"{path}.{key}: debe ser true para confirmar el modelo")


def _require_false(obj: dict, key: str, path: str, errors: list[str]) -> None:
    _require_bool(obj, key, path, errors)
    if obj.get(key) is not False:
        errors.append(f"{path}.{key}: debe ser false para confirmar este modelo")


def _require_timestamp(obj: dict, key: str, path: str, errors: list[str]) -> datetime | None:
    parsed = _aware_timestamp(obj.get(key))
    if parsed is None:
        errors.append(f"{path}.{key}: se requiere timestamp ISO-8601 con zona horaria")
    return parsed


def validate_adjudication(record: Any) -> list[str]:
    """Return validation errors; an empty list means the manual record is complete.

    An empty list does not mean the model is automatically true: all evidence
    and boolean adjudications are supplied by a human reviewer.
    """
    errors: list[str] = []
    if not _mapping(record):
        return ["record: debe ser un objeto JSON"]

    for key in ("event_id", "instrument", "reviewer"):
        _require_text(record, key, "record", errors)

    if record.get("strategy_version") != STRATEGY_VERSION:
        errors.append(f"strategy_version: debe ser {STRATEGY_VERSION}; no se aceptan reglas históricas como evidencia de la estrategia 2026")

    model = record.get("model")
    if not isinstance(model, str) or model not in MODELS:
        errors.append("model: debe ser M1, M2 o M3 (selección manual)")
    session = record.get("session")
    if not isinstance(session, str) or session not in SESSIONS:
        errors.append("session: debe ser ASIA o NY_AM")
    decision = record.get("decision")
    if not isinstance(decision, str) or decision not in DECISIONS:
        errors.append("decision: debe ser PENDING, CONFIRMED o REJECTED")
    elif decision != "PENDING":
        _require_text(record, "decision_notes", "record", errors)

    source = _section(record, "source_evidence", errors)
    _require_text(source, "source_id", "source_evidence", errors)
    if source.get("source_id") != CANONICAL_SOURCE_ID:
        errors.append("source_evidence.source_id: debe identificar el audio primario definitivo 2026 registrado")
    _require_text(source, "source_ref", "source_evidence", errors)
    if source.get("source_ref") != CANONICAL_SOURCE_REF:
        errors.append("source_evidence.source_ref: debe coincidir con la composición primaria canónica")
    _require_text(source, "notes", "source_evidence", errors)
    start = _timecode_seconds(source.get("timecode_start"))
    end = _timecode_seconds(source.get("timecode_end"))
    if start is None:
        errors.append("source_evidence.timecode_start: formato MM:SS o HH:MM:SS requerido")
    if end is None:
        errors.append("source_evidence.timecode_end: formato MM:SS o HH:MM:SS requerido")
    if start is not None and start > SOURCE_DURATION_SECONDS:
        errors.append("source_evidence.timecode_start: excede la duración del audio primario (22:25.94)")
    if end is not None and end > SOURCE_DURATION_SECONDS:
        errors.append("source_evidence.timecode_end: excede la duración del audio primario (22:25.94)")
    if start is not None and end is not None and start > end:
        errors.append("source_evidence: timecode_start no puede ser posterior a timecode_end")

    chart = _section(record, "chart_evidence", errors)
    _require_text(chart, "reference", "chart_evidence", errors)
    _require_text(chart, "notes", "chart_evidence", errors)
    _require_timestamp(chart, "captured_at", "chart_evidence", errors)

    is_confirmed = decision == "CONFIRMED"

    htf = _section(record, "htf_context", errors)
    for timeframe in ("1H", "4H", "15m"):
        item = htf.get(timeframe)
        if not _mapping(item):
            errors.append(f"htf_context.{timeframe}: revisión manual requerida")
            continue
        if is_confirmed:
            _require_true(item, "reviewed", f"htf_context.{timeframe}", errors)
        else:
            _require_bool(item, "reviewed", f"htf_context.{timeframe}", errors)
        _require_text(item, "notes", f"htf_context.{timeframe}", errors)
        _require_text(item, "evidence_ref", f"htf_context.{timeframe}", errors)

    liquidity = _section(record, "liquidity_take", errors)
    if is_confirmed:
        _require_true(liquidity, "confirmed", "liquidity_take", errors)
    else:
        _require_bool(liquidity, "confirmed", "liquidity_take", errors)
    liquidity_ts = _require_timestamp(liquidity, "timestamp", "liquidity_take", errors)
    _require_text(liquidity, "evidence_ref", "liquidity_take", errors)
    _require_text(liquidity, "notes", "liquidity_take", errors)

    poi = _section(record, "poi_reaction", errors)
    if is_confirmed:
        _require_true(poi, "confirmed", "poi_reaction", errors)
    else:
        _require_bool(poi, "confirmed", "poi_reaction", errors)
    poi_ts = _require_timestamp(poi, "timestamp", "poi_reaction", errors)
    _require_text(poi, "timeframe", "poi_reaction", errors)
    _require_text(poi, "poi_description", "poi_reaction", errors)
    _require_text(poi, "evidence_ref", "poi_reaction", errors)
    _require_text(poi, "notes", "poi_reaction", errors)

    ifvg = _section(record, "ifvg", errors)
    if is_confirmed:
        _require_true(ifvg, "confirmed", "ifvg", errors)
    else:
        _require_bool(ifvg, "confirmed", "ifvg", errors)
    ifvg_ts = _require_timestamp(ifvg, "timestamp", "ifvg", errors)
    _require_text(ifvg, "timeframe", "ifvg", errors)
    _require_text(ifvg, "invalidation_evidence", "ifvg", errors)
    _require_text(ifvg, "evidence_ref", "ifvg", errors)
    _require_text(ifvg, "notes", "ifvg", errors)

    target = _section(record, "target", errors)
    if is_confirmed:
        _require_true(target, "clear", "target", errors)
    else:
        _require_bool(target, "clear", "target", errors)
    _require_text(target, "description", "target", errors)
    _require_text(target, "evidence_ref", "target", errors)
    _require_text(target, "notes", "target", errors)

    entry = _section(record, "entry", errors)
    entry_ts = _require_timestamp(entry, "timestamp", "entry", errors)
    _require_text(entry, "evidence_ref", "entry", errors)
    _require_text(entry, "notes", "entry", errors)

    alignment = _section(record, "trend_alignment", errors)
    alignment_status = alignment.get("status")
    if not isinstance(alignment_status, str) or alignment_status not in TREND_ALIGNMENT:
        errors.append("trend_alignment.status: valor no válido")
    elif is_confirmed and alignment.get("status") == "NOT_ASSESSED":
        errors.append("trend_alignment.status: debe documentarse antes de confirmar")
    _require_text(alignment, "notes", "trend_alignment", errors)

    model_data = _section(record, "model_specific", errors)
    _require_text(model_data, "notes", "model_specific", errors)
    if model == "M1":
        if is_confirmed:
            _require_true(model_data, "opening_manipulation_confirmed", "model_specific", errors)
            _require_true(model_data, "early_entry_opportunity_confirmed", "model_specific", errors)
        else:
            _require_bool(model_data, "opening_manipulation_confirmed", "model_specific", errors)
            _require_bool(model_data, "early_entry_opportunity_confirmed", "model_specific", errors)
    elif model == "M2":
        if is_confirmed:
            _require_true(model_data, "expansion_confirmed", "model_specific", errors)
            _require_false(model_data, "early_m1_opportunity_present", "model_specific", errors)
            _require_true(model_data, "pullback_to_poi_confirmed", "model_specific", errors)
            _require_true(model_data, "continuation_confirmed", "model_specific", errors)
        else:
            for key in ("expansion_confirmed", "early_m1_opportunity_present", "pullback_to_poi_confirmed", "continuation_confirmed"):
                _require_bool(model_data, key, "model_specific", errors)
        expansion_ts = _require_timestamp(model_data, "expansion_timestamp", "model_specific", errors)
        pullback_ts = _require_timestamp(model_data, "pullback_timestamp", "model_specific", errors)
        if expansion_ts and pullback_ts and expansion_ts > pullback_ts:
            errors.append("model_specific: expansión debe preceder o coincidir con el retroceso")
        if pullback_ts and poi_ts and pullback_ts > poi_ts:
            errors.append("model_specific: el retroceso a POI no puede ser posterior a la reacción documentada")
    elif model == "M3":
        if is_confirmed:
            _require_false(model_data, "early_m1_opportunity_present", "model_specific", errors)
            _require_true(model_data, "expansion_confirmed", "model_specific", errors)
            _require_false(model_data, "good_continuation_entry_present", "model_specific", errors)
            _require_true(model_data, "pullback_to_interest_area_confirmed", "model_specific", errors)
        else:
            _require_bool(model_data, "early_m1_opportunity_present", "model_specific", errors)
            _require_bool(model_data, "expansion_confirmed", "model_specific", errors)
            _require_bool(model_data, "good_continuation_entry_present", "model_specific", errors)
            _require_bool(model_data, "pullback_to_interest_area_confirmed", "model_specific", errors)
        expansion_ts = _require_timestamp(model_data, "expansion_timestamp", "model_specific", errors)
        pullback_ts = _require_timestamp(model_data, "pullback_timestamp", "model_specific", errors)
        if expansion_ts and pullback_ts and expansion_ts > pullback_ts:
            errors.append("model_specific: expansión debe preceder o coincidir con el retroceso")
        if pullback_ts and poi_ts and pullback_ts > poi_ts:
            errors.append("model_specific: el retroceso a área de interés no puede ser posterior a la reacción documentada")

    if is_confirmed:
        # Route only from manually reviewed model-specific flags. This checks
        # the M1-first, then M2, then M3 selection order; it never reads a chart.
        if model == "M1":
            route_evidence = {
                "opening_manipulation_confirmed": model_data.get("opening_manipulation_confirmed"),
                "early_m1_opportunity_present": model_data.get("early_entry_opportunity_confirmed"),
            }
        elif model == "M2":
            route_evidence = {
                "early_m1_opportunity_present": model_data.get("early_m1_opportunity_present"),
                "expansion_confirmed": model_data.get("expansion_confirmed"),
                "pullback_to_poi_confirmed": model_data.get("pullback_to_poi_confirmed"),
                "continuation_confirmed": model_data.get("continuation_confirmed"),
                "good_continuation_entry_present": model_data.get("continuation_confirmed"),
            }
        else:  # M3
            route_evidence = {
                "early_m1_opportunity_present": model_data.get("early_m1_opportunity_present"),
                "expansion_confirmed": model_data.get("expansion_confirmed"),
                "continuation_confirmed": model_data.get("good_continuation_entry_present"),
                "good_continuation_entry_present": model_data.get("good_continuation_entry_present"),
                "pullback_to_interest_area_confirmed": model_data.get("pullback_to_interest_area_confirmed"),
            }
        route = route_model_candidate(route_evidence)
        if route.candidate_model != model:
            errors.append(f"model_selection: la secuencia de prioridad M1→M2→M3 no respalda {model} ({route.status}: {route.message})")

    # Common causal order: liquidity take -> POI reaction -> IFVG -> entry.
    if liquidity_ts and poi_ts and liquidity_ts > poi_ts:
        errors.append("secuencia: la toma de liquidez debe preceder o coincidir con la reacción POI")
    if poi_ts and ifvg_ts and poi_ts > ifvg_ts:
        errors.append("secuencia: la reacción POI debe preceder o coincidir con el IFVG")
    if ifvg_ts and entry_ts and ifvg_ts > entry_ts:
        errors.append("secuencia: el IFVG debe estar disponible antes o al momento de la entrada")

    return errors


@dataclass(frozen=True)
class ModelRoute:
    """Transparent routing result from manually adjudicated model facts."""

    candidate_model: str | None
    status: str
    message: str


def route_model_candidate(evidence: Any) -> ModelRoute:
    """Route manually reviewed facts through Fede's M1 -> M2 -> M3 sequence.

    This is NOT a chart detector. Every input must be supplied by a human
    reviewer after inspecting the source/chart. The result is only a candidate
    route; validate_adjudication() is still required before a record can pass.
    Evidence is requested in stages so M1 does not need later-model fields.
    """
    if not _mapping(evidence):
        return ModelRoute(None, "INCOMPLETE_EVIDENCE", "Model-routing evidence must be an object.")

    def required_bool(key: str) -> bool | None:
        value = evidence.get(key)
        return value if isinstance(value, bool) else None

    early_m1 = required_bool("early_m1_opportunity_present")
    if early_m1 is None:
        return ModelRoute(None, "INCOMPLETE_EVIDENCE", "Explicit human-reviewed early_m1_opportunity_present boolean required.")

    if early_m1:
        opening_manipulation = required_bool("opening_manipulation_confirmed")
        if opening_manipulation is None:
            return ModelRoute(None, "INCOMPLETE_EVIDENCE", "opening_manipulation_confirmed boolean required for M1.")
        if not opening_manipulation:
            return ModelRoute(None, "CONFLICTING_EVIDENCE", "An early M1 opportunity was marked present without opening manipulation.")
        return ModelRoute("M1", "CANDIDATE", "M1 has priority: opening manipulation and an early entry opportunity were manually confirmed.")

    expansion = required_bool("expansion_confirmed")
    if expansion is None:
        return ModelRoute(None, "INCOMPLETE_EVIDENCE", "expansion_confirmed boolean required after no early M1 opportunity.")
    if not expansion:
        return ModelRoute(None, "NO_CONFIRMED_PATH", "No early M1 opportunity and no expansion were manually confirmed.")

    good_continuation = required_bool("good_continuation_entry_present")
    if good_continuation is None:
        return ModelRoute(None, "INCOMPLETE_EVIDENCE", "Explicit good_continuation_entry_present boolean required.")

    if good_continuation:
        # For M2, continuation means continuation after the POI pullback.
        # A continuation movement without a usable entry is not M2; it can
        # still lead to M3 after a later pullback to an interest area.
        continuation = required_bool("continuation_confirmed")
        if continuation is None:
            return ModelRoute(None, "INCOMPLETE_EVIDENCE", "continuation_confirmed boolean required when a good continuation entry is present.")
        if not continuation:
            return ModelRoute(None, "CONFLICTING_EVIDENCE", "A good continuation entry was marked present without confirming continuation after the POI pullback.")
        pullback_to_poi = required_bool("pullback_to_poi_confirmed")
        if pullback_to_poi is None:
            return ModelRoute(None, "INCOMPLETE_EVIDENCE", "pullback_to_poi_confirmed boolean required to confirm M2.")
        if pullback_to_poi:
            return ModelRoute("M2", "CANDIDATE", "No early M1 opportunity; expansion, pullback to POI and continuation entry were manually confirmed.")
        return ModelRoute(None, "NO_CONFIRMED_PATH", "A continuation entry was marked present, but no pullback to POI was confirmed for M2.")

    # M3 is defined by the absence of a good continuation entry, not by the
    # absence of all directional price movement after the initial expansion.
    pullback_to_interest = required_bool("pullback_to_interest_area_confirmed")
    if pullback_to_interest is None:
        return ModelRoute(None, "INCOMPLETE_EVIDENCE", "pullback_to_interest_area_confirmed boolean required to confirm M3.")
    if pullback_to_interest:
        return ModelRoute("M3", "CANDIDATE", "No early M1 or good continuation entry; expansion and pullback to an interest area were manually confirmed.")
    return ModelRoute(None, "NO_CONFIRMED_PATH", "Expansion occurred without a good continuation entry, but no pullback to an interest area was confirmed.")


def can_confirm(record: Any) -> bool:
    """True only if the reviewer marked CONFIRMED and all required evidence validates."""
    return _mapping(record) and record.get("decision") == "CONFIRMED" and not validate_adjudication(record)
