import unittest,json
from fede_2026_m2_ifvg_annotation_sequence import build, classify, summarize, PUBLIC

class M2AnnotationSequenceTests(unittest.TestCase):
    def test_geometry(self):
        self.assertEqual(classify(628,563,649),"wick_beyond_body_above")
        self.assertEqual(classify(596,570,None),"body_above_wick_obscured")
        self.assertEqual(classify(596,599,622),"body_beyond_visible")
        self.assertEqual(classify(596,598,622),"edge_ambiguous")
        self.assertEqual(classify(596,570,591),"no_visible_far_edge_crossing")
        self.assertEqual(classify(None,570,604),"unmeasured")
        with self.assertRaises(ValueError):classify(596,570,560)
        with self.assertRaises(ValueError):classify(596,570,604,-1)

    def test_source_reproduction_and_boundaries(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        q=r["summary"]
        self.assertEqual(tuple(q[k] for k in ("first_sample_with_measured_wick_beyond","first_sample_with_ifvg_label",
          "first_sample_with_position_drawing","first_sample_with_visible_body_beyond")),(1060,1063,1070,1072))
        self.assertTrue(q["drawing_visible_before_body_beyond"])
        self.assertTrue(q["ifvg_label_visible_before_body_beyond"])
        for k in ("actual_first_label_or_drawing_time_known","first_accepted_trigger_known",
                  "wick_only_execution_confirmed","universal_body_close_confirmed"):
            self.assertFalse(q[k])
        self.assertEqual(r["source_status"],"unresolved_body_vs_wick")
        self.assertFalse(r["execution_authorized"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))

    def test_order_and_incomplete_review(self):
        a=build()["samples"]
        for b in (a[::-1],a[:-2],a+[a[-1]],[]):
            with self.assertRaises(ValueError):summarize(b)
        b=[dict(x) for x in a]
        for x in b:
            if x["video_offset"] in (1070,1071):x["position_drawing_visible"]=False
        with self.assertRaises(ValueError):summarize(b)
