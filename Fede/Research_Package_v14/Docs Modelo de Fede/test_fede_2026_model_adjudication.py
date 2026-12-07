import unittest
from copy import deepcopy

from fede_2026_model_adjudication import can_confirm, route_model_candidate, validate_adjudication


def valid_record(model="M1"):
    common = {
        "event_id": "2026-09-25|ny_am|candidate-0931",
        "strategy_version": "DEFINITIVE_2026",
        "instrument": "MNQ",
        "model": model,
        "session": "NY_AM",
        "reviewer": "manual-reviewer",
        "decision": "CONFIRMED",
        "decision_notes": "Adjudicación manual con evidencia primaria y gráfica.",
        "source_evidence": {
            "source_id": "descript:7ed08016-2e15-4725-b320-2f77bd61776f/a06d31bf-1ca0-4a8e-a6c7-0d893480d6f0",
            "source_ref": "https://web.descript.com/7ed08016-2e15-4725-b320-2f77bd61776f/a06d31bf-1ca0-4a8e-a6c7-0d893480d6f0",
            "timecode_start": "09:32",
            "timecode_end": "10:43",
            "notes": "Tramo de fuente correspondiente al modelo revisado.",
        },
        "chart_evidence": {
            "reference": "charts/2026-09-25-review.png",
            "captured_at": "2026-09-25T09:31:00-04:00",
            "notes": "Gráfico de MNQ con temporalidad y hora visibles.",
        },
        "htf_context": {
            "1H": {"reviewed": True, "notes": "Estructura 1H revisada.", "evidence_ref": "chart-1h"},
            "4H": {"reviewed": True, "notes": "Estructura 4H revisada.", "evidence_ref": "chart-4h"},
            "15m": {"reviewed": True, "notes": "Contexto 15m revisado.", "evidence_ref": "chart-15m"},
        },
        "liquidity_take": {
            "confirmed": True,
            "timestamp": "2026-09-25T09:29:00-04:00",
            "evidence_ref": "chart-liquidity",
            "notes": "Toma de liquidez adjudicada manualmente.",
        },
        "poi_reaction": {
            "confirmed": True,
            "timestamp": "2026-09-25T09:30:30-04:00",
            "timeframe": "4H",
            "poi_description": "POI de 4H seleccionado manualmente.",
            "evidence_ref": "chart-poi",
            "notes": "Reacción visual revisada.",
        },
        "ifvg": {
            "confirmed": True,
            "timestamp": "2026-09-25T09:31:00-04:00",
            "timeframe": "1m",
            "invalidation_evidence": "La invalidación se describe con evidencia gráfica; no se presupone regla cuerpo/mecha.",
            "evidence_ref": "chart-ifvg",
            "notes": "IFVG confirmado manualmente.",
        },
        "target": {
            "clear": True,
            "description": "Objetivo de liquidez pendiente, identificado manualmente.",
            "evidence_ref": "chart-target",
            "notes": "Objetivo visible y claro antes de la entrada.",
        },
        "entry": {
            "timestamp": "2026-09-25T09:31:10-04:00",
            "evidence_ref": "chart-entry",
            "notes": "Entrada posterior a disponibilidad del IFVG.",
        },
        "trend_alignment": {"status": "ALIGNED", "notes": "Relación con contexto HTF documentada; no es un filtro automático universal."},
        "model_specific": {"notes": "Secuencia del modelo documentada manualmente."},
    }
    if model == "M1":
        common["model_specific"].update({
            "opening_manipulation_confirmed": True,
            "early_entry_opportunity_confirmed": True,
        })
    elif model == "M2":
        common["model_specific"].update({
            "expansion_confirmed": True,
            "early_m1_opportunity_present": False,
            "pullback_to_poi_confirmed": True,
            "continuation_confirmed": True,
            "expansion_timestamp": "2026-09-25T09:20:00-04:00",
            "pullback_timestamp": "2026-09-25T09:29:30-04:00",
        })
    elif model == "M3":
        common["model_specific"].update({
            "early_m1_opportunity_present": False,
            "expansion_confirmed": True,
            "good_continuation_entry_present": False,
            "pullback_to_interest_area_confirmed": True,
            "expansion_timestamp": "2026-09-25T09:20:00-04:00",
            "pullback_timestamp": "2026-09-25T09:29:30-04:00",
        })
    return common


class ValidModelRecords(unittest.TestCase):
    def test_valid_m1_can_be_confirmed(self):
        self.assertTrue(can_confirm(valid_record("M1")))

    def test_valid_m2_can_be_confirmed(self):
        self.assertTrue(can_confirm(valid_record("M2")))

    def test_valid_m3_can_be_confirmed(self):
        self.assertTrue(can_confirm(valid_record("M3")))

    def test_pending_record_is_not_confirmable(self):
        record = valid_record()
        record["decision"] = "PENDING"
        self.assertFalse(can_confirm(record))

    def test_rejected_record_can_document_absent_ifvg(self):
        record = valid_record("M1")
        record["decision"] = "REJECTED"
        record["decision_notes"] = "No se observó un IFVG válido en el gráfico revisado."
        record["ifvg"]["confirmed"] = False
        self.assertEqual(validate_adjudication(record), [])
        self.assertFalse(can_confirm(record))


class MissingEvidenceTests(unittest.TestCase):
    def assert_invalid(self, record, fragment):
        errors = validate_adjudication(record)
        self.assertTrue(any(fragment in error for error in errors), errors)

    def test_non_object_is_rejected(self):
        self.assert_invalid([], "record: debe ser un objeto")

    def test_unknown_model_is_rejected(self):
        record = valid_record()
        record["model"] = "M4"
        self.assert_invalid(record, "model: debe ser M1, M2 o M3")

    def test_historical_strategy_version_is_rejected(self):
        record = valid_record()
        record["strategy_version"] = "BOOTCAMP_2025"
        self.assert_invalid(record, "strategy_version: debe ser DEFINITIVE_2026")

    def test_missing_strategy_version_is_rejected(self):
        record = valid_record()
        record.pop("strategy_version")
        self.assert_invalid(record, "strategy_version: debe ser DEFINITIVE_2026")

    def test_missing_source_reference_is_rejected(self):
        record = valid_record()
        record["source_evidence"]["source_ref"] = ""
        self.assert_invalid(record, "source_evidence.source_ref")

    def test_noncanonical_source_reference_is_rejected(self):
        record = valid_record()
        record["source_evidence"]["source_ref"] = "https://example.com/unrelated-audio"
        self.assert_invalid(record, "source_evidence.source_ref: debe coincidir con la composición primaria canónica")

    def test_unhashable_model_value_is_rejected_without_exception(self):
        record = valid_record()
        record["model"] = ["M1"]
        self.assert_invalid(record, "model: debe ser M1, M2 o M3")

    def test_unhashable_session_value_is_rejected_without_exception(self):
        record = valid_record()
        record["session"] = {"name": "NY_AM"}
        self.assert_invalid(record, "session: debe ser ASIA o NY_AM")

    def test_unhashable_decision_value_is_rejected_without_exception(self):
        record = valid_record()
        record["decision"] = ["CONFIRMED"]
        self.assert_invalid(record, "decision: debe ser PENDING, CONFIRMED o REJECTED")

    def test_unhashable_trend_alignment_is_rejected_without_exception(self):
        record = valid_record()
        record["trend_alignment"]["status"] = ["ALIGNED"]
        self.assert_invalid(record, "trend_alignment.status: valor no válido")

    def test_invalid_timecode_is_rejected(self):
        record = valid_record()
        record["source_evidence"]["timecode_start"] = "9:99"
        self.assert_invalid(record, "timecode_start")

    def test_inverted_source_timecodes_are_rejected(self):
        record = valid_record()
        record["source_evidence"]["timecode_start"] = "10:00"
        record["source_evidence"]["timecode_end"] = "09:59"
        self.assert_invalid(record, "timecode_start no puede ser posterior")

    def test_source_timecode_beyond_primary_audio_duration_is_rejected(self):
        record = valid_record()
        record["source_evidence"]["timecode_end"] = "22:26"
        self.assert_invalid(record, "excede la duración del audio primario")

    def test_last_whole_second_of_primary_audio_is_accepted(self):
        record = valid_record()
        record["source_evidence"]["timecode_start"] = "22:25"
        record["source_evidence"]["timecode_end"] = "22:25"
        self.assertFalse(any("excede la duración del audio primario" in e for e in validate_adjudication(record)))

    def test_canonical_primary_source_id_is_required(self):
        record = valid_record()
        record["source_evidence"]["source_id"] = "another-video-id"
        self.assert_invalid(record, "debe identificar el audio primario definitivo 2026")

    def test_naive_chart_timestamp_is_rejected(self):
        record = valid_record()
        record["chart_evidence"]["captured_at"] = "2026-09-25T09:31:00"
        self.assert_invalid(record, "captured_at: se requiere timestamp ISO-8601 con zona")

    def test_missing_reviewer_is_rejected(self):
        record = valid_record()
        record["reviewer"] = ""
        self.assert_invalid(record, "record.reviewer")

    def test_htf_1h_review_is_required(self):
        record = valid_record()
        record["htf_context"]["1H"]["reviewed"] = False
        self.assert_invalid(record, "htf_context.1H.reviewed")

    def test_htf_4h_review_is_required(self):
        record = valid_record()
        record["htf_context"]["4H"]["reviewed"] = False
        self.assert_invalid(record, "htf_context.4H.reviewed")

    def test_htf_15m_review_is_required(self):
        record = valid_record()
        record["htf_context"]["15m"]["reviewed"] = False
        self.assert_invalid(record, "htf_context.15m.reviewed")

    def test_htf_review_must_be_explicit_boolean(self):
        record = valid_record()
        record["htf_context"]["15m"]["reviewed"] = "yes"
        self.assert_invalid(record, "htf_context.15m.reviewed: debe ser un booleano")

    def test_liquidity_take_is_required(self):
        record = valid_record()
        record["liquidity_take"]["confirmed"] = False
        self.assert_invalid(record, "liquidity_take.confirmed")

    def test_poi_reaction_is_required(self):
        record = valid_record()
        record["poi_reaction"]["confirmed"] = False
        self.assert_invalid(record, "poi_reaction.confirmed")

    def test_ifvg_is_required(self):
        record = valid_record()
        record["ifvg"]["confirmed"] = False
        self.assert_invalid(record, "ifvg.confirmed")

    def test_ifvg_requires_invalidation_evidence(self):
        record = valid_record()
        record["ifvg"]["invalidation_evidence"] = ""
        self.assert_invalid(record, "ifvg.invalidation_evidence")

    def test_clear_target_is_required(self):
        record = valid_record()
        record["target"]["clear"] = False
        self.assert_invalid(record, "target.clear")

    def test_entry_cannot_precede_ifvg(self):
        record = valid_record()
        record["entry"]["timestamp"] = "2026-09-25T09:30:50-04:00"
        self.assert_invalid(record, "IFVG debe estar disponible antes")

    def test_liquidity_must_precede_poi_reaction(self):
        record = valid_record()
        record["liquidity_take"]["timestamp"] = "2026-09-25T09:31:30-04:00"
        self.assert_invalid(record, "toma de liquidez debe preceder")

    def test_poi_must_precede_ifvg(self):
        record = valid_record()
        record["poi_reaction"]["timestamp"] = "2026-09-25T09:31:05-04:00"
        self.assert_invalid(record, "reacción POI debe preceder")

    def test_invalid_trend_alignment_is_rejected(self):
        record = valid_record()
        record["trend_alignment"]["status"] = "MAYBE"
        self.assert_invalid(record, "trend_alignment.status")


class ModelSpecificTests(unittest.TestCase):
    def assert_invalid(self, record, fragment):
        errors = validate_adjudication(record)
        self.assertTrue(any(fragment in error for error in errors), errors)

    def test_m1_requires_opening_manipulation(self):
        record = valid_record("M1")
        record["model_specific"]["opening_manipulation_confirmed"] = False
        self.assert_invalid(record, "opening_manipulation_confirmed")

    def test_m1_requires_early_entry_opportunity(self):
        record = valid_record("M1")
        record["model_specific"]["early_entry_opportunity_confirmed"] = False
        self.assert_invalid(record, "early_entry_opportunity_confirmed")

    def test_m2_requires_no_early_m1_opportunity(self):
        record = valid_record("M2")
        record["model_specific"]["early_m1_opportunity_present"] = True
        self.assert_invalid(record, "early_m1_opportunity_present")

    def test_m2_requires_expansion_and_pullback(self):
        record = valid_record("M2")
        record["model_specific"]["pullback_to_poi_confirmed"] = False
        self.assert_invalid(record, "pullback_to_poi_confirmed")

    def test_m2_expansion_must_precede_pullback(self):
        record = valid_record("M2")
        record["model_specific"]["expansion_timestamp"] = "2026-09-25T09:30:00-04:00"
        self.assert_invalid(record, "expansión debe preceder")

    def test_m3_requires_no_good_continuation_entry(self):
        record = valid_record("M3")
        record["model_specific"]["good_continuation_entry_present"] = True
        self.assert_invalid(record, "good_continuation_entry_present")

    def test_m3_requires_no_early_m1_opportunity(self):
        record = valid_record("M3")
        record["model_specific"]["early_m1_opportunity_present"] = True
        self.assert_invalid(record, "early_m1_opportunity_present")

    def test_m3_requires_pullback_to_interest_area(self):
        record = valid_record("M3")
        record["model_specific"]["pullback_to_interest_area_confirmed"] = False
        self.assert_invalid(record, "pullback_to_interest_area_confirmed")

    def test_m3_expansion_must_precede_pullback(self):
        record = valid_record("M3")
        record["model_specific"]["expansion_timestamp"] = "2026-09-25T09:30:00-04:00"
        self.assert_invalid(record, "expansión debe preceder")


if __name__ == "__main__":
    unittest.main()


class ModelRoutingTests(unittest.TestCase):
    def test_m1_has_priority_when_opening_manipulation_and_early_opportunity_exist(self):
        evidence = {
            "opening_manipulation_confirmed": True,
            "early_m1_opportunity_present": True,
        }
        result = route_model_candidate(evidence)
        self.assertEqual((result.candidate_model, result.status), ("M1", "CANDIDATE"))

    def test_m2_requires_no_early_m1_and_continuation_after_poi_pullback(self):
        evidence = {
            "early_m1_opportunity_present": False,
            "expansion_confirmed": True,
            "pullback_to_poi_confirmed": True,
            "continuation_confirmed": True,
            "good_continuation_entry_present": True,
        }
        result = route_model_candidate(evidence)
        self.assertEqual((result.candidate_model, result.status), ("M2", "CANDIDATE"))

    def test_m3_requires_no_early_m1_or_good_continuation_and_interest_pullback(self):
        evidence = {
            "early_m1_opportunity_present": False,
            "expansion_confirmed": True,
            "continuation_confirmed": False,
            "good_continuation_entry_present": False,
            "pullback_to_interest_area_confirmed": True,
        }
        result = route_model_candidate(evidence)
        self.assertEqual((result.candidate_model, result.status), ("M3", "CANDIDATE"))

    def test_early_m1_opportunity_without_opening_manipulation_is_conflicting(self):
        evidence = {
            "opening_manipulation_confirmed": False,
            "early_m1_opportunity_present": True,
        }
        result = route_model_candidate(evidence)
        self.assertEqual(result.status, "CONFLICTING_EVIDENCE")

    def test_m3_can_follow_price_continuation_without_a_good_continuation_entry(self):
        evidence = {
            "early_m1_opportunity_present": False,
            "expansion_confirmed": True,
            "continuation_confirmed": True,
            "good_continuation_entry_present": False,
            "pullback_to_interest_area_confirmed": True,
        }
        result = route_model_candidate(evidence)
        self.assertEqual((result.candidate_model, result.status), ("M3", "CANDIDATE"))

    def test_m3_without_good_continuation_still_requires_interest_pullback(self):
        evidence = {
            "early_m1_opportunity_present": False,
            "expansion_confirmed": True,
            "pullback_to_poi_confirmed": True,
            "continuation_confirmed": True,
            "good_continuation_entry_present": False,
            "pullback_to_interest_area_confirmed": False,
        }
        result = route_model_candidate(evidence)
        self.assertEqual(result.status, "NO_CONFIRMED_PATH")

    def test_missing_manual_flag_is_incomplete_not_guessed(self):
        result = route_model_candidate({"expansion_confirmed": True})
        self.assertEqual(result.status, "INCOMPLETE_EVIDENCE")

    def test_no_complete_path_returns_no_confirmed_path(self):
        evidence = {
            "early_m1_opportunity_present": False,
            "expansion_confirmed": False,
        }
        result = route_model_candidate(evidence)
        self.assertEqual(result.status, "NO_CONFIRMED_PATH")

