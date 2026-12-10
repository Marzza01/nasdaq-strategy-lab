import unittest
from copy import deepcopy
from datetime import timedelta
from fractions import Fraction
from fede_2026_managed_synthetic import prepare,run
from fede_2026_synthetic_pipeline import path_digest
from fede_b2026_bracket_replay import Bar
from test_fede_2026_synthetic_pipeline import fixture

def case(side=1,session="NY_AM",model="M1"):
    a=fixture(model,session,side);cut=a["context_packet"]["context"]["as_of"]
    m=dict(base_frozen_sha256=a["frozen_sha256"],known_at=cut,evidence_ref="synthetic",
           partials=[dict(price=100+side*3,contracts=1),dict(price=100+side*6,contracts=1)],
           be_trigger=100+side*3)
    a["management"]=m;freeze(a);return a

def freeze(a):
    p=prepare(**{k:a[k] for k in ("context_packet","plan","target","management")})
    a["managed_sha256"]=p["managed_sha256"]

def setbar(a,i,o,h,l,c):
    b=a["bars"][i];a["bars"][i]=Bar(b.start,o,h,l,c)
    a["path_binding"]["path_sha256"]=path_digest(a["bars"])

class ManagedTests(unittest.TestCase):
    def test_partial_and_final_target_both_sides_sessions(self):
        for side in (-1,1):
            for session in ("NY_AM","ASIA_PM"):
                a=case(side,session);r=run(**a);n=r["numerical_result"]
                self.assertEqual([x["contracts"] for x in n["fills"]],[1,1,2])
                self.assertEqual([x["reason"] for x in n["fills"]],["partial","partial","target"])
                self.assertEqual(n["net_usd_exact"],"48")
                self.assertTrue(r["synthetic_slot_consumed"]);self.assertFalse(r["synthetic_slot_released"])
    def test_be_next_bar_after_partial(self):
        a=case();setbar(a,1,100,104,96,103);setbar(a,2,103,104,100,100)
        r=run(**a)["numerical_result"]
        self.assertEqual([x["reason"] for x in r["fills"]],["partial","break_even_stop"])
        self.assertEqual([x["contracts"] for x in r["fills"]],[1,3])
        self.assertEqual(r["be_activation_at"],a["bars"][2].start.isoformat())
        self.assertEqual(r["net_usd_exact"],"-5/2")
    def test_stop_first(self):
        a=case();setbar(a,1,100,111,94,105)
        r=run(**a)["numerical_result"]
        self.assertEqual(len(r["fills"]),1);self.assertEqual(r["fills"][0]["reason"],"stop")
        self.assertEqual(len(r["ambiguous_stop_favorable_bars"]),1);self.assertIsNone(r["be_activation_at"])
    def test_gap_partial_before_adverse_range(self):
        a=case();setbar(a,1,104,105,94,100)
        r=run(**a)["numerical_result"]
        self.assertEqual([x["reason"] for x in r["fills"]],["partial_gap","stop"])
    def test_invalid_schedule(self):
        for partials in ([dict(price=103,contracts=4)],[dict(price=110,contracts=1)],[dict(price=106,contracts=1),dict(price=103,contracts=1)]):
            a=case();a["management"]["partials"]=partials
            with self.assertRaises(ValueError):freeze(a)
    def test_frozen_changes_and_future(self):
        a=case();a["management"]["be_trigger"]=104
        with self.assertRaisesRegex(ValueError,"Frozen management"):run(**a)
        a=case();a["management"]["known_at"]+=timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"Future"):freeze(a)
    def test_no_fill_and_m3(self):
        a=case();setbar(a,0,100.25,101,99,100)
        self.assertEqual(run(**a)["status"],"synthetic_no_fill")
        a=case(model="M3");self.assertIsNone(run(**a)["numerical_result"])
    def test_historical_and_invalid_path(self):
        a=case();a["path_binding"]["kind"]="historical";self.assertIsNone(run(**a)["numerical_result"])
        a=case();a["path_binding"]["path_sha256"]="bad"
        with self.assertRaisesRegex(ValueError,"hash"):run(**a)
    def test_unchanged_inputs(self):
        a=case();b=deepcopy(a);r=run(**a);self.assertEqual(a,b);self.assertFalse(r["execution_authorized"])
    def test_persistent_managed_and_fixed_share_slot(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from fede_2026_synthetic_cohort import process
        from test_fede_2026_synthetic_cohort import case as cohort_case
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/"synthetic.sqlite";a=case()
            r=process(db,cohort_id="managed",**a)
            self.assertEqual(r["numerical_result"]["net_usd_exact"],"48")
            self.assertTrue(process(db,cohort_id="managed",**a)["idempotent_replay"])
            r=process(db,cohort_id="managed",**cohort_case(offset=1,oid="b"))
            self.assertEqual(r["status"],"synthetic_budget_blocked")
            a["management"]["be_trigger"]=104;freeze(a)
            with self.assertRaisesRegex(ValueError,"changed"):process(db,cohort_id="managed",**a)
    def test_fixed_then_managed_cannot_change_existing_case(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from fede_2026_synthetic_cohort import process
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/"synthetic.sqlite";a=case()
            base={k:v for k,v in a.items() if k not in ("management","managed_sha256")}
            process(db,cohort_id="fixed",**base)
            with self.assertRaisesRegex(ValueError,"changed"):process(db,cohort_id="fixed",**a)
