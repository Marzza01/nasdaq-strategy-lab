"""Section 574: separate declared execution costs, synthetic controls only."""
import unittest
from copy import deepcopy
from fractions import Fraction
from fede_2026_risk_position_review import review_plan
from fede_2026_synthetic_pipeline import _prepare_for_cadence
from fede_2026_managed_synthetic import prepare as managed_prepare,run as managed_run
from fede_2026_m3_synthetic_bridge import prepare as native_prepare,run as native_run
import test_fede_2026_managed_synthetic as managed_fixture
import test_fede_2026_m3_synthetic_bridge as native_fixture

def change(a,native):
    a["plan"].update(entry_slippage_ticks=0,exit_slippage_ticks=2)
    base={k:a[k] for k in ("context_packet","plan","target")}
    r=review_plan(context_packet=a["context_packet"],plan=a["plan"])
    a["target"]["risk_plan_sha256"]=r["risk_plan_sha256"]
    b=_prepare_for_cadence(**base,seconds=30 if native else 60)
    a["management"]["base_frozen_sha256"]=b["frozen_sha256"]
    if native:
        p=native_prepare(**base,**{k:a[k] for k in ("prefix","trigger","management")})
        a["native_sha256"]=a["path_binding"]["native_sha256"]=p["native_sha256"]
    else:
        p=managed_prepare(**base,management=a["management"])
        a["managed_sha256"]=p["managed_sha256"]
        a["frozen_sha256"]=a["path_binding"]["frozen_sha256"]=b["frozen_sha256"]
    return a

class AsymmetricCostsTests(unittest.TestCase):
    def test_managed_partials_and_target_both_directions(self):
        for side in (-1,1):
            a=change(managed_fixture.case(side),False);before=deepcopy(a)
            r=managed_run(**a);self.assertEqual(a,before)
            self.assertEqual(r["status"],"synthetic_scenario_complete")
            n=r["numerical_result"]
            self.assertEqual(n["entry_ticks"],400)
            self.assertEqual([x["price_ticks"] for x in n["fills"]],[400+side*10,400+side*22,400+side*38])
            self.assertEqual(n["net_usd_exact"],"48")
            self.assertFalse(r["execution_authorized"])
    def test_native_break_even_exit_cost_separate_both_directions(self):
        for session in ("NY_AM","ASIA_PM"):
            for side in (-1,1):
                a=change(native_fixture.case(side,session),True);before=deepcopy(a)
                r=native_run(**a);self.assertEqual(a,before)
                self.assertEqual(r["status"],"synthetic_scenario_complete")
                n=r["numerical_result"]
                self.assertEqual(n["entry_ticks"],400)
                self.assertEqual([x["price_ticks"] for x in n["fills"]],[400+side*10,400-side*2])
                self.assertEqual(n["net_usd_exact"],"-4")
                self.assertEqual(n["be_activation_at"],a["bars"][2].start.isoformat())
                self.assertEqual(n["bar_seconds"],30)
                self.assertFalse(r["source_trigger_adjudicated"])
                self.assertFalse(r["execution_authorized"])
    def test_historical_paths_still_blocked(self):
        for native,fn,f in ((False,managed_run,managed_fixture.case),(True,native_run,native_fixture.case)):
            a=change(f(),native);a["path_binding"]["kind"]="historical"
            self.assertIsNone(fn(**a)["numerical_result"])

if __name__=="__main__":unittest.main()
