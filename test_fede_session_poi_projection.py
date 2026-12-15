"""Section 545: real replayed dossiers, panel summary and verified export."""
import json
import unittest
from copy import deepcopy
from datetime import datetime,timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_august_session_review422 import run_request,collect
from fede_august_session_panel423 import AugustSessionPanel
from fede_m1_evidence_store import M1EvidenceStore
from fede_live_observer_store import ObserverStore
from fede_m1_review_workflow import save_review
from fede_m2_dossier417 import M2Store
from fede_m3_dossier420 import M3Store
from fede_2026_opportunity_ledger_review import bounds,NY
from fede_local_journal_store import canonical,encode,digest
from test_fede_live_observer_store import CFG
from test_fede_m1_objective_poi_binding import ObjectivePOIBindingTests
import test_fede_m2_poi_binding as m2fixture
import test_fede_m3_role_binding as m3fixture
import test_fede_2026_session_budget_review as budget


class PanelHarness(AugustSessionPanel):
    """Run real panel callbacks, replacing only the Tk rendering surface."""
    def __init__(self):
        self.path=None;self.result=None;self.complete_result=None;self.request_digest=None
        self.diagnostic=None;self.m1_diagnostic=None;self.m3_diagnostic=None
        self.status=type("Status",(),{"set":lambda s,v:setattr(s,"value",v)})()
        self.ui=type("UI",(),{"put":lambda *a:None})()
        self.output=None;self.shown=None
    def display(self,value):
        self.shown=value
        return value


def ledger(cut,model,oid):
    q=budget.fixture(model=model);q["day"]=cut.astimezone(NY).date();q["as_of"]=cut
    start,_=bounds(q["day"],q["session"])
    for e in q["events"]:
        e.update(opportunity_id=oid,event_at=start+timedelta(seconds=1 if e["state"]=="observed" else 2),
            known_at=start+timedelta(seconds=1 if e["state"]=="observed" else 2))
    for c in q["coverage"]:c.update(start=start,end=cut,known_at=cut)
    for k in ("budget_plan","day_suitability"):q[k]["known_at"]=start
    return q


class SessionPOITests(unittest.TestCase):
    def write(self,path,obj):
        path.write_text(canonical(encode(obj)),encoding="utf-8")
        return path

    def session_fixture(self):
        f=ObjectivePOIBindingTests();self.addCleanup(f.doCleanups);f.setUp()
        args=f.with_selection();cut=args["context_packet"]["context"]["as_of"]
        root=f.fixture.fixture.parent.parent
        a=f.fixture.fixture
        q=ledger(cut,"M1",args["record_id"])
        args["context_packet"]["ledger_inputs"]=q
        with ObserverStore(a.parent,**CFG) as o,M1EvidenceStore(a.path,o) as e:
            row=save_review(e,dict(**a.anchor,expected_head=None,review_inputs={
                k:args[k] for k in ("record_id","context_packet","plan","selection")}))
            config=o.observer.config
        self.write(root/"config.json",config)
        with patch.object(m2fixture,"T",cut-25*timedelta(minutes=1)):
            p2,c2,r2=m2fixture.packet()
        p2["feed_id"]="fixture";p2["economic_plan"]["liquidity_poi_selection"]=c2
        from fede_dossier_volume_evidence import build
        p2["volume_evidence"]=build(p2,volumes={"60":[(b["timestamp"],99) for b in p2["review"]["bars"]]},
            provenance="synthetic_test",evidence_ref="synthetic")
        from fede_dossier_contract_evidence import build as contract
        p2["contract_evidence"]=contract(p2,contract=config["contract"],provenance="synthetic_test",evidence_ref="synthetic")
        with M2Store(root/"m2.db",create=True) as s:
            b=s.save(dict(dossier_id="m2",expected_head=None,request=p2))
        # M3 minute-context role fixture requires an hour-aligned origin.
        # Shift only in multiples of an hour and extend its last flat bar to cut.
        origin=cut.replace(minute=0,second=0,microsecond=0)
        from test_fede_2026_m3_destination_poi_review import fixture
        from fede_m3_dossier420 import replay
        from fede_m3_economic421 import preview_role_selection
        from fede_m3_sequence419 import decode_request
        p3,c3,_=m3fixture.packet(False)
        old=datetime.fromisoformat(p3["review"]["bars"][0]["timestamp"])
        delta=origin-old
        def shift(t):return (datetime.fromisoformat(t)+delta).isoformat()
        def shift_id(v):
            tf,rest=v.split(":",1);t,side=rest.rsplit(":",1)
            return tf+":"+shift(t)+":"+side
        for x in p3["review"]["bars"]:x["timestamp"]=shift(x["timestamp"])
        sel=p3["review"]["selection"]
        sel["liquidity_bar"]=shift(sel["liquidity_bar"])
        for k in ("reaction_id","destination_id"):sel[k]=shift_id(sel[k])
        p3["review"]["cut"]=cut.isoformat()
        bs=p3["review"]["bars"]
        t=datetime.fromisoformat(bs[-1]["timestamp"])+timedelta(minutes=1)
        while t<cut:
            bs.append(dict(timestamp=t.isoformat(),open=105,high=105,low=105,close=105))
            t+=timedelta(minutes=1)
        p3["feed_id"]="fixture"
        ep=p3["economic_plan"];ep.update(known_at=cut.isoformat(),destination_id=sel["destination_id"],stop_bar=shift(ep["stop_bar"]))
        seq=replay({k:v for k,v in p3.items() if k!="economic_plan"})["sequence"]
        for role in ("reaction","destination"):
            c3[role]["zone_id"]=sel[role+"_id"]
            for k in ("selected_at","available_at"):c3[role][k]=shift(c3[role][k])
        c3["liquidity"].update(reference_id=seq["liquidity"]["1"]["reference_id"],selected_at=shift(c3["liquidity"]["selected_at"]))
        r3=preview_role_selection(decode_request(p3["review"]),seq,cut,{k:v for k,v in c3.items() if k!="review_sha256"})
        c3["review_sha256"]=r3["review_sha256"];ep["poi_role_selection"]=c3
        p3["volume_evidence"]=build(p3,volumes={"60":[(b["timestamp"],100) for b in p3["review"]["bars"]]},
            provenance="synthetic_test",evidence_ref="synthetic")
        p3["contract_evidence"]=contract(p3,contract=config["contract"],provenance="synthetic_test",evidence_ref="synthetic")
        with M3Store(root/"m3.db",create=True) as s:
            c=s.save(dict(dossier_id="m3",expected_head=None,request=p3))
        manifest=dict(ledger=q,dossiers=dict(M1=dict(observer=str(a.parent),evidence=str(a.path),config="config.json",row_hash=row["row_hash"]),
            M2=dict(database="m2.db",row_hash=b["row_hash"]),M3=dict(database="m3.db",row_hash=c["row_hash"])))
        path=self.write(root/"session.json",manifest)
        return root,manifest,path,config,{"M1":f.comparison["review_sha256"],"M2":r2["review_sha256"],"M3":r3["review_sha256"]}

    def test_m1_m2_m3_same_cut_and_panel_export(self):
        root,manifest,path,config,hashes=self.session_fixture()
        ui=PanelHarness();result=ui.load_path(path);shown=ui.shown
        for model,h in hashes.items():
            self.assertEqual(shown["models"][model]["poi_selection"]["review_sha256"],h)
            self.assertEqual(result["cases"][model]["poi_selection"]["review_sha256"],h)
        market=result["market_consistency"]
        self.assertEqual(shown["market_consistency"],market)
        self.assertEqual(market["status"],"conflict_or_unresolved")
        self.assertEqual(len(market["pairs"]),3)
        self.assertTrue(all(p["contract_status"]=="match" for p in market["pairs"]))
        self.assertEqual(market["contracts"]["M1"]["origin"],"observer_prefix")
        self.assertTrue(all(x["contract"]==config["contract"] for x in market["contracts"].values()))
        for pair in market["pairs"]:
            self.assertEqual(pair["cadences"]["60"]["status"],"conflict")
            self.assertGreater(pair["cadences"]["60"]["mismatch_bars"],0)
        self.assertTrue(all(b in result["blockers"] for b in market["blockers"]))
        self.assertTrue(market["volume_compared"])
        self.assertTrue(all(p["volume"]["60"]["status"]=="conflict" for p in market["pairs"]))
        self.assertTrue(all(p["volume"]["30"]["status"]=="not_shared" for p in market["pairs"]))
        self.assertFalse(shown["execution_authorized"])
        self.assertIsNone(shown["selected_model"])
        self.assertFalse(shown["comparison_ready"])
        self.assertEqual(shown["models"]["M3"]["state"],"no_entry")
        out=root/"verified.json";self.assertEqual(ui.export_path(out),result)
        self.assertEqual(json.loads(out.read_text(encoding="utf-8")),result)
        with self.assertRaises(FileExistsError):ui.export_path(out)
        manifest["dossiers"]["M2"]=None
        self.write(path,manifest)
        with self.assertRaisesRegex(ValueError,"solicitud cambio"):ui.export_path(root/"stale.json")
        self.assertIsNone(ui.result);self.assertFalse((root/"stale.json").exists())

    def test_m3_halfminute_preserves_distinct_destination_states(self):
        with TemporaryDirectory() as td:
            root=Path(td)
            # Shift synthetic fixture into a valid NY session at an hour origin.
            # Keep exact v2 replay; collect at its real cut independently.
            p,c,preview=m3fixture.packet(True)
            p["economic_plan"]["poi_role_selection"]=c
            with M3Store(root/"m3.db",create=True) as s:
                a=s.save(dict(dossier_id="m3",expected_head=None,request=p))
                cut=datetime.fromisoformat(p["review"]["cut"])
                item=collect("M3",s,a["row_hash"],cut)
                self.assertEqual(item["poi_selection"]["review"],preview)
                ui=PanelHarness()
                ui.result=dict(cut=cut.isoformat(),session="NY_AM",budget_review=dict(ledger=dict(model_states=dict(M1="unresolved",M2="unresolved",M3="available")),budget_mode="one_each_session",applicable_budget_status="unresolved"),cases=dict(M1=None,M2=None,M3=item),blockers=["synthetic"],comparison_ready=False,review_sha256="fixture")
                x=ui.summary()["models"]["M3"]["poi_selection"]
                self.assertTrue(x["destination_unreached_at_minute_cut"])
                self.assertFalse(x["destination_unreached_at_decision"])
                self.assertEqual(x["completed_minute_cut"],preview["completed_minute_cut"])

    def test_legacy_absence_not_promoted(self):
        with TemporaryDirectory() as td:
            root=Path(td);p,_,_=m2fixture.packet()
            with M2Store(root/"m2.db",create=True) as s:
                a=s.save(dict(dossier_id="m2",expected_head=None,request=p))
                self.assertNotIn("poi_selection",collect("M2",s,a["row_hash"],datetime.fromisoformat(p["review"]["cut"])))


if __name__=="__main__":
    unittest.main()
