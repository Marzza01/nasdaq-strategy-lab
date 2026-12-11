import unittest
from fede_m1_offline_htf_diagnostic import diagnose

def state(highs,lows):
    return dict(state="insufficient" if min(highs,lows)<2 else "mixed_or_equal",confirmed_highs=highs,confirmed_lows=lows)

class HTFDiagnosticTests(unittest.TestCase):
    def test_pivot_deficit_and_recovery(self):
        base={"15":state(4,4),"60":state(3,3),"240":state(1,2)}
        good=dict(base,**{"240":state(2,2)})
        r=diagnose(base,{10:good,20:None})
        self.assertEqual(r["missing_timeframes"],["240"])
        self.assertEqual(r["missing_pivot_types"],{"240":["highs"]})
        self.assertEqual(r["recovered"],{"10":True,"20":None})

    def test_missing_history_distinct_from_insufficient_pivots(self):
        base={"240":state(1,1)}
        self.assertEqual(diagnose(base,{10:base,20:None})["recovered"],{"10":False,"20":None})
        base["240"]["state"]="mixed_or_equal"
        with self.assertRaises(ValueError):diagnose(base,{})
