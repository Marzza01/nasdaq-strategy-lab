import unittest,json
from fede_historical_coexistence import chronology,proxies,build,PUBLIC,POLICIES,M1_KEYS,M2_KEYS
class CoexistenceTests(unittest.TestCase):
    def test_union_not_double_counted(self):
        f={k:True for k in M1_KEYS+M2_KEYS}
        self.assertEqual(set(proxies(f,60)),{"M1","M2"})
        self.assertEqual(len(proxies(f,60)["M1"]),3)
    def test_chronology_earlier_m3_and_ties(self):
        a,b=POLICIES
        r=[dict(cut="1",side=1,comparators=[a],proxies={"M3":("a",)}),
           dict(cut="2",side=1,comparators=[a,b],proxies={"M1":("b",),"M2":("c",)}),
           dict(cut="2",side=-1,comparators=[a,b],proxies={"M3":("d",)})]
        x=chronology(r,a);self.assertTrue(x["m3_before_any_m1_m2"])
        self.assertEqual(x["first_models"],["M3"]);self.assertEqual(x["multi_model_same_cut"],1)
        self.assertEqual(x["same_side_multi_model_cuts"],1);self.assertEqual(x["opposite_side_multi_model_cuts"],1)
        self.assertEqual(chronology(r,b)["first_models"],["M1","M2","M3"])
    def test_empty_not_no_entry(self):
        x=chronology([],POLICIES[0]);self.assertEqual(x["first_models"],[])
        self.assertFalse(x["all_three_present"])
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["reviewed_records"],6351);self.assertEqual(r["windows"],86)
        self.assertTrue(r["all_records_abstain"]);self.assertFalse(r["execution_authorized"])
        self.assertIsNone(r["source_filter_selected"])
