import unittest,json
from fede_2026_target_drawing_reconciliation import relation,snapshot,build,PUBLIC

class TargetDrawingTests(unittest.TestCase):
    def test_direction_and_tolerance(self):
        self.assertEqual(relation(-1,100,105),"beyond_line")
        self.assertEqual(relation(-1,100,95),"before_line")
        self.assertEqual(relation(1,100,95),"beyond_line")
        self.assertEqual(relation(1,100,105),"before_line")
        self.assertEqual(relation(1,100,102),"approximately_aligned")
        for side,y,t in ((True,100,2),(0,100,2),(1,float("nan"),2),(1,100,-1)):
            with self.assertRaises(ValueError):relation(side,100,y,t)
    def test_bracket_label_consistency(self):
        with self.assertRaises(ValueError):snapshot((1,1,100,90,20,20,2))
        with self.assertRaises(ValueError):snapshot((1,1,100,90,20,None,None))
    def test_source_drawings_mutable(self):
        r=build();x=r["drawing_states"]
        self.assertEqual([v["tool_target_relation"] for v in x["M1"]],["beyond_line","beyond_line","before_line"])
        self.assertEqual([v["rrr_displayed"] for v in x["M2"]],[2.37,2.55])
        self.assertEqual([v["tool_target_relation"] for v in x["M3"]],["before_line","beyond_line"])
        self.assertTrue(all(v["native_chart_seconds"]==30 for v in x["M3"]))
        self.assertTrue(all(v["actual_order"] is None and v["actual_fill"] is None for seq in x.values() for v in seq))
    def test_local_clocks_and_no_adjudication(self):
        r=build()
        self.assertEqual(r["local_touch_available_at_ny"],{"M1":"09:39","M2_final":"09:50","M2_intermediate":"09:49","M3_upper":"09:56"})
        self.assertFalse(r["local_touch_is_tool_target_fill"])
        self.assertTrue(all(v["contextual_dol"] is None and v["exact_selected_tp_at_decision"] is None for v in r["role_review"].values()))
        self.assertIsNone(r["role_review"]["M3"]["upper_line_equals_selected_native_fvg"])
        self.assertIsNone(r["role_review"]["M2"]["break_even_acknowledged"])
        self.assertFalse(r["execution_authorized"])
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
