import unittest
from fede_m1_htf_source_review392 import build,read,PUBLIC,compare
class HTF392Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_report(self):
        self.assertEqual(self.r,read(PUBLIC))
        self.assertEqual(len(self.r["comparisons"]),256)
        self.assertEqual(self.r["synthetic_cases"],128)
    def test_mixed_and_insufficient(self):
        s={"15":"bearish","60":"bullish","240":"bullish"}
        b=compare(s,"bearish");a=compare(s,"bullish")
        self.assertTrue(b["gates"]["v2_15m_sufficient"])
        self.assertFalse(b["gates"]["majority_two_sufficient"])
        self.assertEqual(b["higher_conflicts"],[60,240])
        self.assertTrue(a["gates"]["majority_two_sufficient"])
        self.assertFalse(a["gates"]["v2_15m_sufficient"])
        s["240"]="insufficient"
        b=compare(s,"bearish")
        self.assertFalse(b["gates"]["v2_15m_sufficient"])
        self.assertTrue(b["gates"]["15m_without_higher_sufficiency"])
    def test_no_source_assignment(self):
        self.assertTrue(all(x["source_alignment"] is None for x in self.r["comparisons"]))
        self.assertIsNone(self.r["mandatory_daily_bias_2026"])
        with self.assertRaises(ValueError):compare({"15":"bearish"},"bearish")
