import unittest,json
from fede_2026_m1_bracket_visual_sequence import build,compare,READINGS,PUBLIC

class VisualBracketTests(unittest.TestCase):
    def test_reproduced_sequence(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual([f["stop_ticks"] for f in r["frames"]],[178,135,101,101])
        self.assertEqual([f["target_ticks"] for f in r["frames"]],[117,160,194,137])
        self.assertEqual(r["frames"][-1]["target_distance_delta_ticks"],-57)
        self.assertEqual(r["frames"][-1]["stop_distance_delta_ticks"],0)
        self.assertEqual(r["frames"][-1]["target_relative_to_horizontal_low"],"above_horizontal_low")
        self.assertIsNone(r["source_fixed_ratio"])
        self.assertIsNone(r["source_fixed_stop_ticks"])
        self.assertFalse(r["real_fill_verified"])
        self.assertFalse(r["execution_authorized"])
    def test_invalid_labels_and_chronology(self):
        for rows in ([(1180,178,117,"1.3","below_horizontal_low")],
                     [(1180,0,117,"0.66","below_horizontal_low")],
                     list(reversed(READINGS))):
            with self.assertRaises(ValueError):compare(rows)
