import unittest
from pathlib import Path
from fede_m1_liquidity_source_boundary import observe,review,verify_source
from test_fede_structure_liquidity_poi_tool import ORIGIN,MIN

def rows(prices):
    return [dict(timestamp=ORIGIN+i*MIN,open=o,high=h,low=l,close=c) for i,(o,h,l,c) in enumerate(prices)]

class BoundaryTests(unittest.TestCase):
    def test_inside_equal_outside(self):
        for close,state in ((99,"strict_inside_close"),(100,"equal_close"),(101,"outside_close")):
            b=rows([(99,102,98,close),(101,102,98,99)])
            r=observe(b,price=100,side=1,available=0)
            self.assertEqual(r["comparison_state"],state)
            self.assertEqual(r["later_strict_inside_close_end"],2 if close==101 else None)
    def test_gap_and_touch(self):
        b=rows([(101,103,101,102),(99,100,98,99)])
        r=observe(b,price=100,side=1,available=0)
        self.assertEqual(r["comparison_state"],"no_intersecting_penetration")
        self.assertTrue(r["nonintersecting_breach_before_first"])
    def test_reference_tf_and_no_future(self):
        b=rows([(99,102,98,101),(101,102,98,99),(99,102,98,101)])
        r=observe(b,price=100,side=1,available=0,tf=2)
        self.assertEqual(r["comparison_state"],"strict_inside_close")
        self.assertEqual(r["first_penetration"]["end"],2)
        self.assertEqual(observe(b[:1],price=100,side=1,available=0,tf=2)["comparison_state"],"no_intersecting_penetration")
    def test_low_symmetry_geometry_only(self):
        r=observe(rows([(101,102,98,101)]),price=100,side=-1,available=0)
        self.assertEqual(r["comparison_state"],"strict_inside_close")
        self.assertIsNone(r["source_classification"])
    def test_source_identity(self):
        p=Path("reports/_source_caption_temp/IzV6U0RjU7k.es.vtt")
        self.assertTrue(verify_source(p)["anchors_reopened"])
    def test_observer_binding(self):
        from test_fede_2026_m1_session_opening_context import ExpandedOpeningTests
        from fede_structure_liquidity_poi_tool import from_observer
        ExpandedOpeningTests.setUpClass();c=ExpandedOpeningTests
        args=dict(output=c.output,prefix_rows=c.rows,record_id=c.rid)
        inv=from_observer(**args)
        refs=inv["payload"]["liquidity"]
        ref=next(x for x in refs if x["side"]==1 and x["penetration_at"] is not None)
        result=review(**args,pivot_id=ref["reference_id"])
        self.assertEqual(result["reference"],ref)
        self.assertFalse(result["source_m1_liquidity_rule_certified"])
        with self.assertRaises(ValueError):review(**args,pivot_id="foreign")
