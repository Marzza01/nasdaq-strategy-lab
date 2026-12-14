"""Focused panel export acceptance tests; replay and widgets are mocked."""
import json
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from fede_august_session_panel423 import AugustSessionPanel
from fede_local_journal_store import canonical, digest


class CompleteExportGateTests(unittest.TestCase):
    def fixture(self, directory, complete):
        path = directory / "manifest.json"
        request = dict(ledger={}, dossiers=dict(M1=None, M2=None, M3=None))
        if complete:
            request["scenario_adjudications"] = {"synthetic": True}
        path.write_text(canonical(request), encoding="utf-8")
        panel = AugustSessionPanel.__new__(AugustSessionPanel)
        panel.path = path
        panel.result = dict(review_sha256="fixture-parent", execution_authorized=False)
        result = dict(session_review=deepcopy(panel.result), selected_model=None,
                      execution_authorized=False)
        if complete:
            result["scenario_precedence"] = {"status": "manual_review_only"}
        panel.complete_result = deepcopy(result) if complete else None
        panel.request_digest = digest(request)
        panel.diagnostic = panel.m1_diagnostic = panel.m3_diagnostic = {"fixture": True}
        panel.status = Mock()
        panel.ui = Mock()
        panel.output = object()
        return panel, request, result

    def assert_invalidated(self, panel, destination):
        for field in ("result", "complete_result", "request_digest", "diagnostic",
                      "m1_diagnostic", "m3_diagnostic"):
            self.assertIsNone(getattr(panel, field), field)
        panel.ui.put.assert_called_once_with(panel.output, "")
        panel.status.set.assert_called_once()
        self.assertFalse(destination.exists())
        with self.assertRaisesRegex(ValueError, "No hay revision conjunta vigente"):
            panel.export_complete_path(destination)

    def test_missing_digest_blocks_both_export_modes(self):
        for complete in (False, True):
            for method in ("export_path", "export_complete_path"):
                with self.subTest(complete=complete, method=method), TemporaryDirectory() as tmp:
                    p = Path(tmp)
                    panel, _, result = self.fixture(p, complete)
                    panel.request_digest = None
                    dest = p / "export.json"
                    # A matching replay must not substitute for missing request identity.
                    with patch("fede_august_session_panel423.run_request", return_value=result) as replay:
                        with self.assertRaisesRegex(ValueError, "solicitud cambio"):
                            getattr(panel, method)(dest)
                        replay.assert_not_called()
                    self.assert_invalidated(panel, dest)

    def test_complete_export_rejects_stale_or_invalid_review(self):
        for failure in ("changed", "missing", "malformed", "duplicate_key", "base_changed",
                        "complete_changed", "replay_failure"):
            with self.subTest(failure=failure), TemporaryDirectory() as tmp:
                p = Path(tmp)
                panel, request, result = self.fixture(p, True)
                dest = p / "export.json"
                if failure == "changed":
                    altered = deepcopy(request)
                    altered["scenario_adjudications"]["synthetic"] = False
                    panel.path.write_text(canonical(altered), encoding="utf-8")
                elif failure == "missing":
                    panel.path.unlink()
                elif failure == "malformed":
                    panel.path.write_text("{", encoding="utf-8")
                elif failure == "duplicate_key":
                    panel.path.write_text('{"ledger":{},"ledger":{}}', encoding="utf-8")
                elif failure == "base_changed":
                    result["session_review"]["review_sha256"] = "other"
                elif failure == "complete_changed":
                    result["scenario_precedence"]["status"] = "other"
                with patch("fede_august_session_panel423.run_request", return_value=result,
                           side_effect=ValueError("fixture replay failure") if failure == "replay_failure" else None) as replay:
                    with self.assertRaises(FileNotFoundError if failure == "missing" else ValueError):
                        panel.export_complete_path(dest)
                    if failure in ("changed", "missing", "malformed", "duplicate_key"):
                        replay.assert_not_called()
                    else:
                        replay.assert_called_once_with(request, base_dir=p, include_complete=True)
                self.assert_invalidated(panel, dest)

    def test_complete_export_retains_review_on_destination_collision(self):
        for complete in (False, True):
            with self.subTest(complete=complete), TemporaryDirectory() as tmp:
                p = Path(tmp)
                panel, request, result = self.fixture(p, complete)
                dest = p / "export.json"
                with patch("fede_august_session_panel423.run_request", return_value=result) as replay:
                    self.assertEqual(panel.export_complete_path(dest), result)
                    before = dest.read_bytes()
                    self.assertEqual(json.loads(before), result)
                    with self.assertRaises(FileExistsError):
                        panel.export_complete_path(dest)
                    self.assertEqual(replay.call_count, 2)
                    replay.assert_called_with(request, base_dir=p, include_complete=True)
                self.assertEqual(dest.read_bytes(), before)
                self.assertEqual(panel.result, result["session_review"])
                self.assertEqual(panel.complete_result, result if complete else None)
                self.assertEqual(panel.request_digest, digest(request))
                self.assertEqual(panel.diagnostic, {"fixture": True})
                panel.status.set.assert_not_called()
                panel.ui.put.assert_not_called()
