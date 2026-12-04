import json
import unittest
import pandas as pd
from fede_ifvg_geometry_verification import verify, OUT
from fede_full_session_data import session_open_for
from fede_exact_variant_context import OUT as CTX
from fede_integrated_case_review import OUT as INTEGRATED


class ExactGeometryTests(unittest.TestCase):
    def test_all_geometry_verified(self):
        rows=json.loads(OUT.read_text())
        self.assertEqual(len(rows),7)
        self.assertTrue(all(r["first_strict_close_verified"] and r["strict_beyond_ticks"]>0 for r in rows))
        self.assertEqual(sum(r["earlier_closes_checked"] for r in rows),156)
        self.assertFalse(any(r["eligible_for_backtest"] for r in rows))

    def test_exact_alternate_context(self):
        rows=json.loads(CTX.read_text())
        self.assertEqual(len(rows),7)
        alt=next(r for r in rows if "2026-09-25" in r["event_id"] and "|15m|" in r["event_id"])
        self.assertEqual(alt["timeframes"]["15"]["decision_ohlc"],[30899.5,30906.0,30735.0,30741.25])
        self.assertEqual(alt["timeframes"]["15"]["decision_end"],alt["decision_at"])
        self.assertTrue(all(r["context_is_exact_decision"] for r in json.loads(INTEGRATED.read_text())["rows"]))

    def test_first_strict_crossing_and_future_exclusion(self):
        start=session_open_for(pd.Timestamp("2026-06-03").date())
        ix=pd.date_range(start,periods=6,freq="min")
        bars=pd.DataFrame(dict(open=[100,103,105,104,103,99],high=[101,104,106,105,104,100],
           low=[99,102,104,103,100,98],close=[100,103,105,104,100,99]),index=ix)
        event=dict(event_id="test",candidate_timeframe_minutes=1,ifvg_available_at=ix[5].isoformat(),ifvg_created_index=2,ifvg_inverted_index=4,fvg_lower=101,fvg_upper=104,inversion_close=100)
        ch=dict(event_id="test",sweep_group_id="s",trading_date="2026-06-03",ifvg_available_at_et=ix[5].isoformat(),ifvg_timeframe_minutes=1,candidate_trade_direction="short",fvg_created_available_at_et=ix[3].isoformat())
        r=verify(bars,event,ch)
        self.assertEqual(r,verify(bars.iloc[:5],event,ch))
        self.assertEqual(r["strict_beyond_ticks"],4)
        bars.loc[ix[3],"close"]=100
        with self.assertRaises(ValueError):verify(bars,event,ch)
        with self.assertRaises(ValueError):verify(bars.drop(ix[1]),event,ch)
