"""M3 attachment: fixed roles and independent 30s observation, synthetic fixtures."""
import unittest,json
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
from fede_m3_dossier420 import M3Store,replay,backup,restore,verify_archive
from fede_m3_objective_path_attachment import review,from_store,export
from fede_local_journal_store import digest
from test_fede_m3_role_binding import packet

class M3PathAttachmentTests(unittest.TestCase):
    def fixture(self,v2):
        q,chosen,_=packet(v2)
        q["economic_plan"]["poi_role_selection"]=chosen
        return q

    def bound(self,q):
        r=replay(q)
        return r,review(request=q,economic_binding_sha256=r["economic"]["economic_sha256"],request_sha256=digest(q))

    def test_roles_and_anchors_remain_distinct(self):
        q=self.fixture(False);before=deepcopy(q);r,a=self.bound(q)
        self.assertEqual(q,before);self.assertEqual(replay(q),r)
        d=r["economic"]["destination"];p=a["paths"]
        self.assertEqual(a["destination_id"],d["id"])
        self.assertNotEqual(a["reaction_id"],d["id"])
        self.assertEqual(p["entry_to_destination_near"]["target_ticks"],d["near_ticks"])
        self.assertEqual(p["entry_to_destination_far"]["target_ticks"],d["far_ticks"])
        self.assertEqual(p["entry_to_declared_tp"]["target_ticks"],d["take_profit_ticks"])
        self.assertEqual(a["existing_economic_blockers"],r["economic"]["blockers"])
        self.assertEqual(a["attachment_sha256"],digest({k:v for k,v in a.items() if k!="attachment_sha256"}))
        self.assertFalse(a["native_30s_available"]);self.assertIsNone(a["native_prefix_sha256"])
        self.assertNotIn("30",p["entry_to_destination_far"]["timeframes"])
        self.assertFalse(p["entry_to_destination_far"]["timeframes"]["900"]["inventory_available"])
        self.assertIsNone(p["entry_to_destination_far"]["timeframes"]["900"]["counts"])
        for k in ("execution_authorized","trade_signal","backtest_trade","live_order"):
            self.assertFalse(a[k])
        self.assertIsNone(a["source_eligibility"])

    def test_trailing_half_updates_observation_not_minute_formation(self):
        _,a=self.bound(self.fixture(False));r,b=self.bound(self.fixture(True))
        self.assertEqual(a["completed_minute_cut"],b["completed_minute_cut"])
        self.assertEqual(a["minute_prefix_sha256"],b["minute_prefix_sha256"])
        self.assertEqual(b["native_prefix_sha256"],r["sequence"]["trigger"]["prefix_sha256"])
        self.assertTrue(b["trailing_half_used"]);self.assertFalse(b["trailing_half_independently_reconciled"])
        self.assertFalse(b["partial_minute_used_for_formation"])
        self.assertEqual(b["observation_cadence_seconds"],30)
        self.assertEqual(b["paths"]["close_to_destination_near"]["status"],"not_forward_from_anchor")
        p=a["paths"]["entry_to_destination_far"]["timeframes"]
        q=b["paths"]["entry_to_destination_far"]["timeframes"]
        self.assertEqual(q["30"]["complete_bars"],17)
        self.assertEqual(p["60"]["complete_bars"],q["60"]["complete_bars"])
        for k in p:
            self.assertEqual(p[k]["complete_bars"],q[k]["complete_bars"])
            for field in ("zones",):
                identity=lambda xs: [(z["zone_id"],z["lower_ticks"],z["upper_ticks"],z["formed_at"]) for z in xs or []]
                self.assertEqual(identity(p[k][field]),identity(q[k][field]))
        self.assertIsNone(a["destination_approach"]["first_range_contact_at"])
        self.assertEqual(b["destination_approach"]["first_range_contact_at"],b["cut"])
        self.assertIn("destination_not_unreached_ahead",b["existing_economic_blockers"])
        hits=q["60"]["zones"]
        self.assertEqual(sum(z["declared_role"]=="destination" for z in hits),1)
        self.assertEqual(q["60"]["counts"]["intersecting"]-q["60"]["non_destination_counts"]["intersecting"],1)

    def test_native_prefix_at_full_minute_cut(self):
        q,_,_=packet(False);v2,_,_=packet(True)
        q["review"]["tape"]=deepcopy(v2["review"]["tape"])
        q["review"]["tape"]["bars"].pop()
        q["review"]["selection"]["trigger_formation"]=v2["review"]["selection"]["trigger_formation"]
        r,a=self.bound(q)
        self.assertTrue(a["native_30s_available"])
        self.assertFalse(a["trailing_half_used"])
        self.assertEqual(a["cut"],a["completed_minute_cut"])
        self.assertEqual(a["native_prefix_sha256"],r["sequence"]["trigger"]["prefix_sha256"])
        self.assertEqual(a["paths"]["entry_to_destination_far"]["timeframes"]["30"]["complete_bars"],16)
        self.assertFalse(a["execution_authorized"])

    def test_exact_binding_and_missing_economics(self):
        q=self.fixture(True);r,_=self.bound(q);e=r["economic"]["economic_sha256"];h=digest(q)
        for eh,rh in (("foreign",h),(e,"foreign")):
            with self.assertRaises(ValueError):review(request=q,economic_binding_sha256=eh,request_sha256=rh)
        changed=deepcopy(q);changed["economic_plan"]["take_profit"]="107.25"
        with self.assertRaises(ValueError):review(request=changed,economic_binding_sha256=e,request_sha256=h)
        changed=deepcopy(q);del changed["economic_plan"]
        with self.assertRaisesRegex(ValueError,"economics required"):
            review(request=changed,economic_binding_sha256=e,request_sha256=digest(changed))

    def test_store_export_restore(self):
        q=self.fixture(True)
        with TemporaryDirectory() as tmp:
            p=Path(tmp);db=p/"m3.db";arc=p/"m3.json";out=p/"path.json"
            legacy={k:v for k,v in q.items() if k!="economic_plan"}
            with M3Store(db,create=True) as s:
                a=s.save(dict(dossier_id="m3",expected_head=None,request=legacy))
                b=s.save(dict(dossier_id="m3",expected_head=a["row_hash"],request=q))
                before=s.history()
                with self.assertRaisesRegex(ValueError,"economics required"):from_store(store=s,row_hash=a["row_hash"])
                with self.assertRaisesRegex(ValueError,"revision absent"):from_store(store=s,row_hash="foreign")
                x=export(store=s,row_hash=b["row_hash"],destination=out)
                self.assertEqual(x["dossier_revision"],2)
                self.assertEqual(json.loads(out.read_bytes()),x)
                self.assertEqual(x["paths"],self.bound(q)[1]["paths"])
                with self.assertRaises(FileExistsError):export(store=s,row_hash=b["row_hash"],destination=out)
                from fede_m23_target_offset_review import from_store as offset_from_store, export as offset_export, review as offset_review
                offset_path=p/"offset.json"
                offset=offset_export(model="M3",store=s,row_hash=b["row_hash"],destination=offset_path)
                self.assertEqual(json.loads(offset_path.read_bytes()),offset)
                self.assertEqual(offset["comparisons"],offset_review(x)["comparisons"])
                self.assertEqual(offset["attachment_sha256"],x["attachment_sha256"])
                self.assertEqual(offset["dossier_revision"],2)
                self.assertFalse(offset["execution_authorized"])
                with self.assertRaises(FileExistsError):
                    offset_export(model="M3",store=s,row_hash=b["row_hash"],destination=offset_path)
                from fede_m23_stop_attachment import from_store as stop_from_store, export as stop_export
                stop_path=p/"stop.json"
                stop=stop_export(model="M3",store=s,row_hash=b["row_hash"],destination=stop_path)
                self.assertEqual(json.loads(stop_path.read_bytes()),stop)
                self.assertEqual(stop["native_decision_evidence"]["native_prefix_sha256"],x["native_prefix_sha256"])
                self.assertEqual(stop["economic_sha256"],x["economic_sha256"])
                self.assertTrue(stop["chronology_selection_is_observation_boundary"])
                self.assertTrue(stop["trailing_half_excluded_from_stop_observation"])
                self.assertFalse(stop["native_decision_evidence"]["trailing_half_independently_reconciled"])
                with self.assertRaises(FileExistsError):
                    stop_export(model="M3",store=s,row_hash=b["row_hash"],destination=stop_path)
                self.assertEqual(s.history(),before)
            m=backup(db,arc);self.assertEqual(verify_archive(arc),m)
            restore(arc,p/"restored.db")
            with M3Store(p/"restored.db") as s:
                self.assertEqual(s.history(),before)
                self.assertEqual(from_store(store=s,row_hash=b["row_hash"]),x)
                self.assertEqual(offset_from_store(model="M3",store=s,row_hash=b["row_hash"]),offset)
                self.assertEqual(stop_from_store(model="M3",store=s,row_hash=b["row_hash"]),stop)

if __name__=="__main__":unittest.main()
