"""Section 546: exact shared-price comparison independent of source selection."""
import unittest
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from fede_august_session_market_consistency import normalize,minute_projection,reconcile,compare_overlap,MIN,HALF
from fede_local_journal_store import digest

T=datetime(2026,8,20,13,30,tzinfo=timezone.utc)

def bars(start,n,step=MIN):
    return [dict(timestamp=start+i*step,open="100.25",high="101",low="100",close="100.50") for i in range(n)]

def cases():
    return {m:dict(instrument="MNQ",feed_id="synthetic",row_hash=m) for m in ("M1","M2","M3")}

class MarketConsistencyTests(unittest.TestCase):
    def test_matching_overlap_different_origins_and_hashes(self):
        a=normalize(bars(T,4),T+4*MIN,MIN)
        b=normalize(bars(T+MIN,3),T+4*MIN,MIN)
        r=reconcile(cases(),dict(M1={"60":a,"contract":"MNQU2026"},M2={"60":b,"contract":"MNQU2026"},M3={"60":a,"contract":"MNQU2026"}))
        self.assertEqual(r["status"],"overlap_matches")
        self.assertEqual(r["blockers"],[])
        p=r["pairs"][0]["cadences"]["60"]
        self.assertEqual(p["compared_bars"],3);self.assertEqual(p["left_only_bars"],1)
        self.assertNotEqual(p["left_prefix_sha256"],p["right_prefix_sha256"])
        self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))
        self.assertFalse(r["provider_authenticated"])

    def test_exact_difference_field_and_no_raw_prices(self):
        a=bars(T,2);b=deepcopy(a);b[1]["high"]="101.25"
        r=compare_overlap(normalize(a,T+2*MIN,MIN),normalize(b,T+2*MIN,MIN))
        self.assertEqual(r["differences"],[dict(bar_start=(T+MIN).isoformat(),fields=["high"])])
        self.assertEqual(r["mismatch_bars"],1)
        self.assertEqual(r["matched_bars"],1)

    def test_same_minute_different_native_halves(self):
        a=bars(T,4,HALF);b=deepcopy(a);b[0]["high"]="100.75"
        x=normalize(a,T+2*MIN,HALF);y=normalize(b,T+2*MIN,HALF)
        self.assertEqual(minute_projection(x),minute_projection(y))
        c=cases();c["M2"]=None
        r=reconcile(c,dict(M1={"60":minute_projection(x),"30":x,"contract":"MNQU2026"},M3={"60":minute_projection(y),"30":y,"contract":"MNQU2026"}))
        self.assertEqual(r["pairs"][0]["cadences"]["60"]["status"],"match")
        self.assertEqual(r["pairs"][0]["cadences"]["30"]["status"],"conflict")
        self.assertEqual(r["blockers"],["market_ohlc_conflict:M1:M3:30"])

    def test_unmatched_identity_no_overlap_and_invalid_prices(self):
        a=normalize(bars(T,1),T+MIN,MIN);b=normalize(bars(T+MIN,1),T+2*MIN,MIN)
        self.assertEqual(compare_overlap(a,b)["status"],"no_overlap")
        c=cases();c["M2"]=None;c["M3"]["feed_id"]="foreign"
        r=reconcile(c,dict(M1={"60":a,"contract":"MNQU2026"},M3={"60":b,"contract":"MNQU2026"}))
        self.assertEqual(r["status"],"not_comparable")
        self.assertEqual(r["pairs"][0]["cadences"],{})
        q=bars(T,1);q[0]["high"]="101.00000000000000000001"
        with self.assertRaises(ValueError):normalize(q,T+MIN,MIN)

    def test_manual_precedence_blocked_by_actual_comparison(self):
        from test_fede_scenario_budget_gate import ScenarioBudgetGateTests
        from fede_august_session_complete516 import project_scenario_precedence
        fixture=ScenarioBudgetGateTests()
        for model in ("M1","M2","M3"):
            base,q,block=fixture.fixture(model=model)
            other=next(m for m in base["cases"] if m!=model)
            base["cases"][other]=dict(base["cases"][model],model=other,row_hash="other")
            a=normalize(bars(T,1),T+MIN,MIN)
            b=normalize(bars(T+MIN,1),T+2*MIN,MIN)
            bad=deepcopy(a);bad[next(iter(bad))]=(401,405,400,402)
            for right,status in ((a,"manual_review_in_source_order"),(b,"market_prefix_consistency_unresolved"),(bad,"market_prefix_consistency_unresolved")):
                with self.subTest(model=model,status=status,right=right):
                    base["market_consistency"]=reconcile(base["cases"],{model:{"60":a,"contract":"MNQU2026"},other:{"60":right,"contract":"MNQU2026"}})
                    r=project_scenario_precedence(base,q,block)
                    self.assertEqual(r["review"]["status"],status)
                    self.assertEqual(r["review"]["selected_scenario_for_manual_review"],model if right==a else None)
                    fixture.assert_safe(r)

    def test_trailing_half_never_forms_minute_and_clock_normalization(self):
        a=bars(T,3,HALF)
        for b in a:b["timestamp"]=b["timestamp"].astimezone(timezone(timedelta(hours=-4)))
        x=normalize(a,T+3*HALF,HALF)
        self.assertEqual(len(minute_projection(x)),1)
        self.assertEqual(len(x),3)
        a[1]["timestamp"]+=HALF
        with self.assertRaises(ValueError):normalize(a,T+3*HALF,HALF)

if __name__=="__main__":unittest.main()
