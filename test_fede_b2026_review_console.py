import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from fede_b2026_review_console import FIELDS, GROUPS, SCHEMA, build_console_html, build_evidence_brief, load_context_assets, load_event_evidence, load_template, validate_context_row


class FedeB2026ReviewConsoleTests(unittest.TestCase):
    def test_real_template_has_seven_unique_events_and_35_blank_fields(self):
        rows, headers = load_template()
        self.assertEqual(len(rows), 7)
        self.assertEqual(len({row["event_id"] for row in rows}), 7)
        self.assertEqual(len(FIELDS), 35)
        self.assertTrue(all(not (row.get(field) or "").strip() for row in rows for field in FIELDS))
        self.assertTrue(all(row.get("candidate_timestamp") for row in rows))
        self.assertIn("review_status", headers)

    def test_review_groups_cover_every_field_exactly_once(self):
        grouped = [field for _, group_fields in GROUPS for field in group_fields]
        self.assertEqual(len(grouped), len(FIELDS))
        self.assertEqual(set(grouped), set(FIELDS))
        self.assertEqual(len(grouped), len(set(grouped)))

    def test_console_embeds_every_case_and_chart(self):
        rows, headers = load_template()
        page = build_console_html(rows, headers)
        self.assertEqual(page.count('class="case"'), 7)
        self.assertEqual(page.count('class="chart"'), 7)
        for row in rows:
            self.assertIn(row["event_id"], page)
            self.assertIn(row["candidate_timestamp"], page)
        self.assertIn(SCHEMA, page)

    def test_priority_context_assets_match_exact_timestamp_and_are_causal(self):
        rows, _ = load_template()
        contexts, charts = load_context_assets(Path(__file__).resolve().parent, rows)
        self.assertEqual(len(contexts), 7)
        self.assertEqual(len(charts), 7)
        for row in rows:
            context = contexts[row["event_id"]]
            self.assertEqual(context["context_as_of_ifvg_available_at"], row["candidate_timestamp"])
            self.assertTrue(charts[row["event_id"]].is_file())
            event_time = datetime.fromisoformat(row["candidate_timestamp"])
            for tf in ("4h", "1h", "15m"):
                count = int(context[f"{tf}_completed_bars_available"])
                for index in range(1, count + 1):
                    close_time = datetime.fromisoformat(context[f"{tf}_bar_{index}_end"])
                    self.assertLessEqual(close_time, event_time)

    def test_objective_evidence_joins_all_seven_cases_and_reconciles_timestamps(self):
        rows, _ = load_template()
        evidence = load_event_evidence(Path(__file__).resolve().parent, rows)
        self.assertEqual(len(evidence), 7)
        for row in rows:
            joined = evidence[row["event_id"]]
            self.assertEqual(joined["candidate"]["ifvg_available_at"], row["candidate_timestamp"])
            self.assertEqual(joined["path"]["ifvg_available_at"], row["candidate_timestamp"])
            self.assertAlmostEqual(
                float(joined["candidate"]["inversion_close"]),
                float(joined["path"]["entry_proxy_inversion_close"]),
            )

    def test_console_shows_target_families_separately_without_auto_labels(self):
        rows, headers = load_template()
        page = build_console_html(rows, headers)
        self.assertEqual(page.count('class="evidence-card"'), 7)
        self.assertIn("Objetivo diario/semanal provisional", page)
        self.assertIn("Pivote de sesion alternativo", page)
        self.assertIn("no representan P&amp;L", page)
        self.assertIn("No se han inferido Daily Bias, modelo, entrada, stop o salida", page)
        self.assertTrue(all(not (row.get(field) or "").strip() for row in rows for field in FIELDS))

    def test_evidence_brief_flags_same_window_duplicate_candidates(self):
        rows, _ = load_template()
        evidence = load_event_evidence(Path(__file__).resolve().parent, rows)
        brief = build_evidence_brief(rows, evidence)
        self.assertIn("Grupos fecha/ventana duplicados: 2026-09-25", brief)
        self.assertIn("Pivote de sesion alternativo tocado: 4/7", brief)
        self.assertIn("no se presenta como objetivo oficial de Fede", brief)

    def test_primary_video_rule_anchors_are_linked_without_prefilling_adjudication(self):
        rows, headers = load_template()
        page = build_console_html(rows, headers)
        self.assertEqual(page.count('class="source-anchor-details"'), 7)
        self.assertEqual(page.count('class="source-anchor"'), 12 * 7)
        self.assertIn('href="https://www.youtube.com/watch?v=IzV6U0RjU7k&amp;t=596s"', page)
        self.assertIn('href="https://www.youtube.com/watch?v=IzV6U0RjU7k&amp;t=1205s"', page)
        self.assertIn("no timestamps del mercado", page)
        self.assertIn("subtítulos son automáticos", page)
        self.assertTrue(all(not (row.get("source_video_timestamp") or "").strip() for row in rows))
        self.assertTrue(all(not (row.get("review_status") or "").strip() for row in rows))

    def test_duplicate_date_window_candidates_show_one_trade_conflict_on_both_cards(self):
        rows, headers = load_template()
        page = build_console_html(rows, headers)
        self.assertEqual(page.count('class="conflict-banner"'), 2)
        self.assertIn("No marques ambos como operaciones válidas independientes", page)
        self.assertIn("2026-09-25|ny_am_0930_1100|prev_day_high|5m|192", page)
        self.assertIn("2026-09-25|ny_am_0930_1100|prev_day_high|15m|64", page)

    def test_context_validator_rejects_future_higher_timeframe_bar(self):
        rows, _ = load_template()
        contexts, _ = load_context_assets(Path(__file__).resolve().parent, rows)
        context = dict(contexts[rows[0]["event_id"]])
        context["15m_bar_3_end"] = "2026-06-03T10:00:00-04:00"
        with self.assertRaisesRegex(ValueError, "future 15m bar"):
            validate_context_row(context, rows[0])

    def test_context_validator_rejects_mismatched_snapshot_timestamp(self):
        rows, _ = load_template()
        contexts, _ = load_context_assets(Path(__file__).resolve().parent, rows)
        context = dict(contexts[rows[0]["event_id"]])
        context["context_as_of_ifvg_available_at"] = "2026-06-03T09:56:00-04:00"
        with self.assertRaisesRegex(ValueError, "timestamp differs"):
            validate_context_row(context, rows[0])

    def test_console_embeds_all_seven_topdown_charts_and_readonly_context(self):
        rows, headers = load_template()
        page = build_console_html(rows, headers)
        self.assertEqual(page.count('class="context-details"'), 7)
        self.assertEqual(page.count('class="context-chart"'), 7)
        self.assertIn("../fede_b2026_visual_review/charts/", page)
        self.assertIn("Daily Bias y claridad HTF siguen sin adjudicar", page)
        self.assertIn("Coincidencias del mismo barrido entre temporalidades IFVG", page)
        self.assertIn("contexto HTF causal integrado", page)
        self.assertIn("Motivo de inclusion", page)
        self.assertIn("no es una clasificacion automatica de Daily Bias", page)

    def test_console_contains_all_manual_fields_without_prefilled_decisions(self):
        rows, headers = load_template()
        page = build_console_html(rows, headers)
        for field in FIELDS:
            self.assertIn('data-field="' + field + '"', page)
        self.assertIn("Sin decidir", page)
        self.assertIn("Sin etiquetas automaticas", page)

    def test_console_uses_relative_svg_paths(self):
        rows, headers = load_template()
        page = build_console_html(rows, headers)
        self.assertIn("../fede_b2026_chart_review_v2/", page)
        self.assertNotIn('src="C:\\\\\\\\Users', page)

    def test_missing_chart_fails_closed(self):
        rows, headers = load_template()
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(FileNotFoundError):
                build_console_html(rows, headers, root=Path(temp), output_dir=Path(temp) / "out")

    def test_duplicate_event_ids_are_rejected(self):
        rows, headers = load_template()
        rows[1]["event_id"] = rows[0]["event_id"]
        with self.assertRaisesRegex(ValueError, "unique"):
            build_console_html(rows, headers)

    def test_embedded_json_escapes_html_script_delimiters(self):
        rows, headers = load_template()
        rows[0]["reviewer_notes"] = "</script><script>alert(1)</script>"
        page = build_console_html(rows, headers)
        self.assertNotIn("</script><script>alert(1)</script>", page)
        self.assertIn(r"\u003c/script\u003e", page)


if __name__ == "__main__":
    unittest.main()
