import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "reports" / "fede_f01_2026_visual_crosscheck_2026-12-04.json"

class FedeF01VisualCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))

    def test_audio_asset_is_present_but_not_claimed_reviewed(self):
        source = self.data["source"]
        audio = ROOT / source["audio_path"]
        self.assertTrue(audio.is_file())
        self.assertEqual(audio.stat().st_size, source["audio_bytes"])
        self.assertEqual(hashlib.sha256(audio.read_bytes()).hexdigest(), source["audio_sha256"])
        self.assertEqual(source["audio_review_status"], "Descript automatic Spanish ASR transcript available; not human-verified")

    def test_video_and_caption_hashes(self):
        for key in ("video_path", "captions_path"):
            path = ROOT / self.data["source"][key]
            self.assertTrue(path.is_file(), key)
        video = ROOT / self.data["source"]["video_path"]
        captions = ROOT / self.data["source"]["captions_path"]
        self.assertEqual(hashlib.sha256(video.read_bytes()).hexdigest(), self.data["source"]["video_sha256"])
        self.assertEqual(hashlib.sha256(captions.read_bytes()).hexdigest(), self.data["source"]["captions_sha256"])

    def test_all_visual_frames_exist_and_match_hashes(self):
        self.assertEqual(len(self.data["visual_checks"]), 4)
        for frame in self.data["visual_checks"]:
            path = ROOT / frame["path"]
            self.assertTrue(path.is_file(), frame["path"])
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), frame["sha256"])

    def test_does_not_promote_unverified_daily_bias_to_signal(self):
        decision = self.data["decision"]
        self.assertEqual(decision["daily_bias_2026_formula"], "not_established")
        self.assertFalse(decision["mandatory_pdh_pdl_filter_2026"])
        self.assertFalse(decision["eligible_for_trade_signal"])
        self.assertFalse(decision["live_execution_authorized"])

if __name__ == "__main__":
    unittest.main()
