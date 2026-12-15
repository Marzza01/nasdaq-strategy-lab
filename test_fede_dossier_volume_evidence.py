"""Section 547: exact declared volumes survive replay and session comparison."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_dossier_volume_evidence import build,validate,minute_volume
from fede_august_session_market_consistency import extract,reconcile,compare_volume
from fede_m2_dossier417 import M2Store,replay as replay2,backup,restore,verify_archive
from fede_m3_dossier420 import M3Store,replay as replay3
from fede_m3_intake_handoff506 import prepare
import test_fede_m2_poi_binding as m2
import test_fede_m3_role_binding as m3
import test_fede_m3_exact_intake as intake

def packet(q,*,half=False):
    volumes={"60":[(b["timestamp"],4) for b in q["review"]["bars"]]}
    if half:volumes["30"]=[(b["timestamp"],2) for b in q["review"]["tape"]["bars"]]
    return build(q,volumes=volumes,provenance="synthetic_test",evidence_ref="synthetic")

class VolumeEvidenceTests(unittest.TestCase):
    def test_legacy_and_persistent_m2_volume(self):
        q,_,_=m2.packet();old=replay2(q);new=deepcopy(q);new["volume_evidence"]=packet(new)
        r=replay2(new);self.assertEqual(old,{k:v for k,v in r.items() if k!="volume_review"})
        self.assertFalse(r["volume_review"]["provider_authenticated"])
        with TemporaryDirectory() as td:
            root=Path(td);db=root/"m2.db";arc=root/"backup.json"
            with M2Store(db,create=True) as s:
                a=s.save(dict(dossier_id="case",expected_head=None,request=q))
                b=s.save(dict(dossier_id="case",expected_head=a["row_hash"],request=new))
                self.assertEqual(extract("M2",s,b)["volume"]["60"],validate(new,new["volume_evidence"])[0]["60"])
                changed=deepcopy(new);changed["volume_evidence"]["cadences"]["60"]["rows"][0]["volume"]=5
                with self.assertRaisesRegex(ValueError,"Volume evidence changed"):
                    s.save(dict(dossier_id="case",expected_head=b["row_hash"],request=changed))
                with self.assertRaisesRegex(ValueError,"Volume evidence changed"):
                    s.save(dict(dossier_id="case",expected_head=b["row_hash"],request=q))
            a2=backup(db,arc);self.assertEqual(verify_archive(arc),a2)
            restore(arc,root/"restored.db")
            with M2Store(root/"restored.db") as s:self.assertEqual(s.history(),[a,b])

    def test_m3_exact_minute_and_trailing_half(self):
        q,_,_=m3.packet(True);q["volume_evidence"]=packet(q,half=True)
        r=replay3(q);self.assertTrue(r["volume_review"]["minute_volume_reconciled"])
        values,_=validate(q,q["volume_evidence"])
        self.assertEqual(minute_volume(values["30"]),values["60"])
        self.assertEqual(len(values["30"]),2*len(values["60"])+1)
        with TemporaryDirectory() as td:
            with M3Store(Path(td)/"m3.db",create=True) as s:
                a=s.save(dict(dossier_id="case",expected_head=None,request=q))
                self.assertEqual(extract("M3",s,a)["volume"],values)
        q["volume_evidence"]["cadences"]["30"]["rows"][0]["volume"]=3
        with self.assertRaisesRegex(ValueError,"does not reconcile"):replay3(q)

    def test_invalid_volume_or_identity_rejected(self):
        q,_,_=m2.packet();p=packet(q)
        for v in (None,True,-1,2.5,"4",2**63):
            with self.subTest(v=v),self.assertRaises(ValueError):
                b=deepcopy(p);b["cadences"]["60"]["rows"][0]["volume"]=v
                validate(q,b)
        for field,value in (("feed_id","other"),("instrument","NQ"),("evidence_ref","")):
            with self.subTest(field=field),self.assertRaises(ValueError):validate(q,dict(p,**{field:value}))
        for mode in ("hash","missing","clock"):
            b=deepcopy(p);c=b["cadences"]["60"]
            if mode=="hash":c["ohlc_sha256"]="0"*64
            elif mode=="missing":c["rows"].pop()
            else:c["rows"][0]["timestamp"]=c["rows"][1]["timestamp"]
            with self.subTest(mode=mode),self.assertRaises(ValueError):validate(q,b)

    def test_absence_zero_and_difference_are_distinct(self):
        from test_fede_session_market_consistency import T,bars,normalize,MIN
        p=normalize(bars(T,2),T+2*MIN,MIN)
        a={t:0 for t in p};b=dict(a);b[next(iter(b))]=1
        self.assertEqual(compare_volume(a,None)["status"],"not_shared")
        self.assertEqual(compare_volume(a,a)["status"],"match")
        self.assertEqual(compare_volume(a,b)["status"],"conflict")
        c={"M1":dict(instrument="MNQ",feed_id="f",row_hash="1"),"M2":dict(instrument="MNQ",feed_id="f",row_hash="2"),"M3":None}
        r=reconcile(c,{"M1":{"60":p,"contract":"MNQU2026","volume":{"60":a}},"M2":{"60":p,"contract":"MNQU2026","volume":{"60":b}}})
        self.assertEqual(r["blockers"],["market_volume_conflict:M1:M2:60"])
        self.assertTrue(r["volume_compared"])
        self.assertEqual(r["pairs"][0]["cadences"]["60"]["status"],"match")

    def test_volume_only_conflict_blocks_manual_precedence(self):
        from test_fede_scenario_budget_gate import ScenarioBudgetGateTests
        from fede_august_session_complete516 import project_scenario_precedence
        from test_fede_session_market_consistency import T,bars,normalize,MIN
        fixture=ScenarioBudgetGateTests()
        base,q,block=fixture.fixture(model="M2")
        base["cases"]["M1"]=dict(base["cases"]["M2"],model="M1",row_hash="other")
        p=normalize(bars(T,1),T+MIN,MIN);a={t:2 for t in p};b={t:3 for t in p}
        for right,expected in ((a,"M2"),(None,"M2"),(b,None)):
            with self.subTest(right=right):
                base["market_consistency"]=reconcile(base["cases"],{
                    "M1":{"60":p,"contract":"MNQU2026","volume":{"60":a}},
                    "M2":{"60":p,"contract":"MNQU2026","volume":{} if right is None else {"60":right}}})
                r=project_scenario_precedence(base,q,block)
                self.assertEqual(r["review"]["selected_scenario_for_manual_review"],expected)
                fixture.assert_safe(r)

    def test_real_intake_attach_and_persistent_m3_without_private_archive(self):
        from test_fede_m3_intake_handoff506 import HandoffTests
        from fede_m3_intake_handoff506 import attach,hash_file,CUT
        from fede_2026_m3_destination_poi_review import inventory
        from fede_2026_ifvg import detect_fvgs
        from fede_local_journal_store import encode
        from datetime import datetime
        import pandas as pd
        f=HandoffTests();self.addCleanup(f.doCleanups);f.setUp()
        rows=f.rows.astype({k:float for k in ("open","high","low","close")})
        for i in range(len(rows)):
            price=100+((i%40)//5 if i%40<20 else (39-i%40)//5)*3
            rows.loc[i,["open","high","low","close"]]=[price,price+0.25,price-0.25,price]
        rows.to_csv(f.raw,index=False);f.m["delivery"]["input_sha256"]=hash_file(f.raw)
        minute=[]
        for i in range(0,len(rows),2):
            a,b=rows.iloc[i],rows.iloc[i+1]
            minute.append(dict(timestamp=a.timestamp,open=a.open,high=max(a.high,b.high),
                low=min(a.low,b.low),close=b.close,volume=4))
        pd.DataFrame(minute).to_csv(f.base,index=False)
        h=prepare(f.raw,f.m,f.base,include_volume=True,include_contract=True)
        bars=[dict(b,timestamp=datetime.fromisoformat(b["timestamp"])) for b in h["minute_context"]]
        _,zones=inventory(bars=bars,decision=CUT.to_pydatetime(),direction=1)
        react=next(z for z in zones if z["direction"]==1)
        dest=next(z for z in zones if z["direction"]==-1)
        gap=next(g for g in detect_fvgs(h["tape"]["bars"]) if g.direction==-1)
        context=dict(opportunities=dict(M1=None,M2=None,M3=None),trade_taken=None,
            day_suitable=None,conditions={},coverage=None,same_clock_selection=None)
        q=dict(instrument="MNQ",feed_id="synthetic template",review=encode(dict(
            bars=bars,cut=CUT.to_pydatetime(),side=1,context=context,tape=None,
            selection=dict(liquidity_bar=bars[0]["timestamp"],width=1,
                reaction_id=react["id"],destination_id=dest["id"],trigger_formation=None))))
        r=attach(f.raw,f.m,q,h["tape"]["bars"][gap.created_index]["timestamp"],f.base,include_volume=True,include_contract=True)
        self.assertEqual(r["request"]["contract_evidence"],h["contract_evidence"])
        self.assertEqual(r["review"]["contract_review"]["contract"],"MNQU2026")
        self.assertEqual(r["request"]["volume_evidence"],h["volume_evidence"])
        self.assertTrue(r["review"]["volume_review"]["minute_volume_reconciled"])
        self.assertFalse(r["execution_authorized"])
        with M3Store(f.p/"attached.db",create=True) as s:
            a=s.save(dict(dossier_id="synthetic",expected_head=None,request=r["request"]))
            self.assertEqual(a["result"],r["review"])
            self.assertEqual(len(extract("M3",s,a)["volume"]["30"]),230)

    def test_all_intake_routes_preserve_exact_volume_opt_in(self):
        f=intake.ExactM3IntakeTests();self.addCleanup(f.doCleanups);f.setUp();f.baseline()
        for route in ("dense_csv","sparse_1s","nt_last_ticks"):
            with self.subTest(route=route):
                path,m=f.delivery(route);old=prepare(path,m,f.base);new=prepare(path,m,f.base,include_volume=True)
                self.assertNotIn("volume_evidence",old)
                p=new["volume_evidence"]
                q=dict(instrument=new["instrument"],feed_id=new["tape"]["feed_id"],
                    review=dict(bars=new["minute_context"],tape=new["tape"],cut=new["cut"]))
                v,r=validate(q,p)
                self.assertEqual(len(v["60"]),115);self.assertEqual(len(v["30"]),230)
                self.assertEqual(set(v["60"].values()),{4});self.assertEqual(set(v["30"].values()),{2})
                self.assertTrue(r["minute_volume_reconciled"])
                self.assertFalse(r["provider_authenticated"])

if __name__=="__main__":unittest.main()
