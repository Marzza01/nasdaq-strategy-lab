"""Section 548: dated contract evidence and session gates."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_dossier_contract_evidence import build,validate,contract_id
from fede_august_session_market_consistency import extract,reconcile
from fede_m2_dossier417 import M2Store,replay as replay2,backup,restore,verify_archive
from fede_m3_dossier420 import M3Store,replay as replay3
from fede_m3_intake_handoff506 import prepare
import test_fede_m2_poi_binding as m2
import test_fede_m3_role_binding as m3
import test_fede_m3_exact_intake as intake
from test_fede_session_market_consistency import T,bars,normalize,MIN

def packet(q,contract="MNQU2026"):
    return build(q,contract=contract,provenance="synthetic_test",evidence_ref="fixture")

class ContractEvidenceTests(unittest.TestCase):
    def test_canonical_full_year_and_exact_binding(self):
        q,_,_=m2.packet();p=packet(q)
        for value in ("MNQ","MNQU6","MNQU26","MNQu2026","NQU2026","MNQZ0000","MNQF2026"):
            with self.subTest(value=value),self.assertRaises(ValueError):contract_id(value,"MNQ")
        self.assertEqual(contract_id("NQZ2026","NQ"),"NQZ2026")
        for field,value in (("feed_id","foreign"),("instrument","NQ"),("evidence_ref",""),("price_prefix_sha256",{})):
            with self.subTest(field=field),self.assertRaises(ValueError):validate(q,dict(p,**{field:value}))
        q["review"]["bars"][0]["high"]+=.25
        with self.assertRaisesRegex(ValueError,"price prefix binding"):validate(q,p)

    def test_m2_immutable_declaration_and_backup(self):
        q,_,_=m2.packet();legacy=replay2(q);new=dict(q,contract_evidence=packet(q))
        self.assertEqual(legacy,{k:v for k,v in replay2(new).items() if k!="contract_review"})
        with TemporaryDirectory() as td:
            root=Path(td);db=root/"m2.db";arc=root/"copy.json"
            with M2Store(db,create=True) as s:
                a=s.save(dict(dossier_id="case",expected_head=None,request=q))
                b=s.save(dict(dossier_id="case",expected_head=a["row_hash"],request=new))
                self.assertEqual(extract("M2",s,b)["contract"],"MNQU2026")
                for bad in (q,dict(q,contract_evidence=packet(q,"MNQZ2026"))):
                    with self.assertRaisesRegex(ValueError,"Contract evidence changed"):
                        s.save(dict(dossier_id="case",expected_head=b["row_hash"],request=bad))
            manifest=backup(db,arc);self.assertEqual(verify_archive(arc),manifest)
            restore(arc,root/"restored.db")
            with M2Store(root/"restored.db") as s:self.assertEqual(s.history(),[a,b])

    def test_m3_both_versions_and_volume_coexistence(self):
        from test_fede_dossier_volume_evidence import packet as vol
        for v2 in (False,True):
            q,_,_=m3.packet(v2);q["volume_evidence"]=vol(q,half=v2)
            old=replay3(q);q["contract_evidence"]=packet(q)
            r=replay3(q);self.assertEqual(old,{k:v for k,v in r.items() if k!="contract_review"})
            self.assertEqual(set(r["contract_review"]["price_prefix_sha256"]),{"60","30"} if v2 else {"60"})
            with TemporaryDirectory() as td:
                with M3Store(Path(td)/"m3.db",create=True) as s:
                    a=s.save(dict(dossier_id="case",expected_head=None,request=q))
                    self.assertEqual(extract("M3",s,a)["contract"],"MNQU2026")
                    self.assertFalse(r["contract_review"]["contract_identity_authenticated"])

    def test_contract_conflict_and_absence_block_even_equal_prices(self):
        from test_fede_scenario_budget_gate import ScenarioBudgetGateTests
        from fede_august_session_complete516 import project_scenario_precedence
        f=ScenarioBudgetGateTests()
        base,q,block=f.fixture(model="M1")
        base["cases"]["M2"]=dict(base["cases"]["M1"],model="M2",row_hash="other")
        p=normalize(bars(T,1),T+MIN,MIN)
        for value,status in (("MNQU2026","match"),("MNQZ2026","conflict"),(None,"unresolved")):
            with self.subTest(value=value):
                r=reconcile(base["cases"],{"M1":{"60":p,"contract":"MNQU2026"},"M2":{"60":p,"contract":value}})
                self.assertEqual(r["pairs"][0]["contract_status"],status)
                self.assertEqual(r["blockers"],[] if status=="match" else ["market_contract_"+status+":M1:M2"])
                if status=="conflict":self.assertEqual(r["pairs"][0]["cadences"],{})
                else:self.assertEqual(r["pairs"][0]["cadences"]["60"]["status"],"match")
                base["market_consistency"]=r
                result=project_scenario_precedence(base,q,block)
                self.assertEqual(result["review"]["selected_scenario_for_manual_review"],"M1" if status=="match" else None)
                f.assert_safe(result)
                self.assertFalse(r["contract_identity_authenticated"])

    def test_fixed_intake_mapping_all_routes(self):
        f=intake.ExactM3IntakeTests();self.addCleanup(f.doCleanups);f.setUp();f.baseline()
        for route in ("dense_csv","sparse_1s","nt_last_ticks"):
            with self.subTest(route=route):
                path,m=f.delivery(route);legacy=prepare(path,m,f.base)
                h=prepare(path,m,f.base,include_contract=True)
                self.assertNotIn("contract_evidence",legacy)
                self.assertEqual(h["raw_contract"],"MNQU6")
                q=dict(instrument=h["instrument"],feed_id=h["tape"]["feed_id"],
                    review=dict(bars=h["minute_context"],tape=h["tape"],cut=h["cut"]))
                r=validate(q,h["contract_evidence"])
                self.assertEqual(r["contract"],"MNQU2026")
                self.assertFalse(r["provider_authenticated"])

if __name__=="__main__":unittest.main()
