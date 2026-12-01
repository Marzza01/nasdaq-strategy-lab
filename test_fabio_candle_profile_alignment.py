import unittest
import pandas as pd
from fabio_candle_profile_alignment import audit
class FabioAlignmentTests(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame({"bucket":pd.date_range("2026-11-09T14:30:00Z",periods=4,freq="min"),
            "open":[100,100,101,100],"close":[100,101,102,101],
            "delta":[0,5,4,-5],"poc":[100,100.25,100.5,100.25],
            "val":[99.5,99.75,100,99.75],"vah":[100.5,100.75,101,100.75],
            "complete_minute_coverage":[True]*4})
    def test_three_way_alignment_and_conflict(self):
        out,s=audit(self.fixture(),1)
        self.assertEqual(out.three_way_alignment.tolist(),[False,True,True,False])
        self.assertEqual(out.source_example_conflict.tolist(),[False,False,False,True])
        self.assertEqual(s["three_way_alignment"],2)
        self.assertEqual(s["value_candle_conflicts"],1)
    def test_prefix_causality(self):
        x=self.fixture()
        a,_=audit(x.iloc[:3],1); b,_=audit(x,1)
        pd.testing.assert_frame_equal(a,b.iloc[:3].reset_index(drop=True))
    def test_missing_fields_rejected(self):
        with self.assertRaises(ValueError): audit(pd.DataFrame({"open":[1]}),1)
if __name__=="__main__":unittest.main()


