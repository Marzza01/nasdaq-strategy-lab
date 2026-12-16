"""Causal replay of explicit block selection, not a source block selector."""
import unittest
from copy import deepcopy
from datetime import datetime, timezone
from fede_structure_liquidity_poi_tool import inventory, MIN
from fede_block_geometry_tool import block_at
from fede_2026_bound_context_review import digest

ORIGIN = datetime(2026, 8, 17, 13, 30, tzinfo=timezone.utc)
PRICES = [(100,101,99,100),(101,105,100,104),(104,104,101,102),
          (102,104,100,101),(101,107,101,106),(106,107,99,99),(99,103,98,102)]


def fixture(tf, side):
    rows=[]
    for o,h,l,c in PRICES:
        if side==-1:o,h,l,c=200-o,200-l,200-h,200-c
        for _ in range(tf):
            rows.append(dict(timestamp=ORIGIN+len(rows)*MIN,open=o,high=h,low=l,close=c))
    rows=rows[:1500]
    out=inventory(bars=rows,cut=ORIGIN+len(rows)*MIN,timeframes=(tf,),widths=(1,))
    rid=next(x["reference_id"] for x in out["payload"]["liquidity"]
             if x["side"]==side and x["bar_start"]==(ORIGIN+tf*MIN).isoformat())
    return rows,out,rid


class BlockSelectionReplayTests(unittest.TestCase):
    def test_first_events_preserved_across_selection_cutoffs(self):
        for tf in (1,2,5,15,60,240):
            for side in (-1,1):
                rows,out,rid=fixture(tf,side)
                for k in (5,6,7):
                    with self.subTest(tf=tf,side=side,cut=k):
                        r=block_at(output=out,bars=rows,pivot_id=rid,selection_at=ORIGIN+min(k*tf,len(rows))*MIN)
                        self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))
                        self.assertEqual(len(r["at_selection"]["zones"]),3)
                        z=r["at_review"]["zones"][0]
                        events=r["first_observation_chronology"][z["reference_id"]]
                        close=events["first_native_close_beyond_at"]
                        retest=events["first_overlap_after_native_close_at"]
                        self.assertEqual(close["relation"],("after_selection" if k==5 else "at_selection" if k==6 else "before_selection"))
                        self.assertEqual(retest["relation"],("after_selection" if k<=6 else "at_selection" if tf==1 else "before_selection"))
                        self.assertEqual(close["first_available_at"],(ORIGIN+6*tf*MIN).isoformat())
                        self.assertEqual(retest["first_available_at"],(ORIGIN+(6*tf+1)*MIN).isoformat())
                        self.assertFalse(r["source_selection_confirmed"])
                        self.assertFalse(r["execution_authorized"])
                        self.assertIsNone(r["source_eligibility"])

    def test_rejects_early_future_and_tampered_selections(self):
        rows,out,rid=fixture(1,1)
        for k in (0,1,3,4,8):
            with self.subTest(cut=k):
                with self.assertRaises(ValueError):
                    block_at(output=out,bars=rows,pivot_id=rid,selection_at=ORIGIN+k*MIN)
        tampered=deepcopy(rows);tampered[0]["close"]=100.5
        with self.assertRaisesRegex(ValueError,"mismatch"):
            block_at(output=out,bars=tampered,pivot_id=rid,selection_at=ORIGIN+5*MIN)
        with self.assertRaisesRegex(ValueError,"Aware timestamp"):
            block_at(output=out,bars=rows,pivot_id=rid,selection_at=ORIGIN.replace(tzinfo=None))


if __name__=="__main__":unittest.main()
