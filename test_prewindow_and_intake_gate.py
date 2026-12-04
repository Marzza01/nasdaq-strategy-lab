import json
import tempfile
import unittest
from pathlib import Path
import pandas as pd
from fede_prewindow_blind_review import choose,OUT,R
from fabio_multiday_intake import build_inventory


def write(root,symbol,date,n=390):
    t=pd.date_range(date+" 09:30",periods=n,freq="min",tz="America/New_York").tz_convert("UTC")
    pd.DataFrame(dict(ts=t,price=[100.]*n,volume=[1]*n,bid_sz=[0]*n,ask_sz=[1]*n,
        trade_count=[1]*n,symbol=[symbol]*n)).to_parquet(root/f"{symbol}_{date}_ticks.parquet",index=False)


class ReviewGateTests(unittest.TestCase):
    def test_selection_ignores_future_metadata(self):
        f=pd.read_csv(R/"fede_daily_bias_review_264.csv",keep_default_na=False)
        a=choose(f)
        self.assertEqual(a,choose(f.assign(future_ifvg=True,profit=999).iloc[::-1]))
        self.assertEqual(len(a),6)
        self.assertTrue(all(x["prewindow_context_status"]=="complete" for x in a))
        self.assertEqual(pd.DataFrame(a).window.value_counts().tolist(),[3,3])

    def test_pages_no_event_identity_or_future_bars(self):
        d=json.loads((OUT/"evidence.json").read_text())
        self.assertEqual(d["eligible"],256)
        self.assertEqual(len(d["rows"]),6)
        for r in d["rows"]:
            self.assertIsNone(r["manual_bias"])
            self.assertFalse(r["source_validated"])
            for panel in r["panels"].values():
                self.assertTrue(all(pd.Timestamp(x["end"])<=pd.Timestamp(r["cutoff"]) for x in panel))
            s=(OUT/(r["case"]+".html")).read_text()
            self.assertNotIn("prev_day_high|",s)
            self.assertNotIn("prev_week_low|",s)
            self.assertNotIn("ifvg_available",s)

    def test_unpaired_second_week_and_duplicate_contract_pairs_do_not_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for symbol in ("NQZ6","ESZ6","NQH7","ESH7"):
                write(root,symbol,"2026-11-09")
            write(root,"NQZ6","2026-11-16")
            r=build_inventory(root)
            self.assertEqual(r["valid_same_contract_pairs"],2)
            self.assertFalse(r["multiweek_orderflow_research_ready"])
            self.assertEqual(r["full_observed_rth_pair_dates"],["2026-11-09"])
            write(root,"ESZ6","2026-11-16",n=1)
            self.assertFalse(build_inventory(root)["multiweek_orderflow_research_ready"])
            write(root,"ESZ6","2026-11-16")
            r=build_inventory(root)
            self.assertTrue(r["multiweek_orderflow_research_ready"])
            self.assertEqual(r["full_observed_rth_pair_dates"],["2026-11-09","2026-11-16"])
