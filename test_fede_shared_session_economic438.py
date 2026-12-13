import unittest
from fede_shared_session_economic438 import run,math_summary
from fede_local_journal_store import digest
class ScreenTests(unittest.TestCase):
    def test_actual_sample(self):
        r=run()
        self.assertEqual(r["counts"]["observer_bars"],420)
        self.assertEqual(r["stats"]["M1"]["fixtures"],4)
        self.assertEqual(r["counts"]["M2_cutoffs_screened"],90)
        self.assertEqual(r["counts"]["M3_cutoffs_screened"],90)
        for m in ("M1","M2","M3"):
            s=r["stats"][m]
            self.assertGreater(s["fixtures"],0)
            self.assertEqual(s["fixtures"],s["economic_reviews"]+s["missing_economic"])
            self.assertLessEqual(s["both"],s["within_cap"])
        self.assertFalse(r["execution_authorized"])
        self.assertEqual(r["screen_sha256"],digest({k:v for k,v in r.items() if k!="screen_sha256"}))
        print("RESULT",r["stats"],r["screen_sha256"],flush=True)
    def test_exact_costs(self):
        r=math_summary(1000,980,1040,1)
        self.assertEqual(r["risk_usd"],"25/2")
        self.assertEqual(r["net_reward_usd"],"35/2")
        self.assertEqual(r["net_rr"],"7/5")
