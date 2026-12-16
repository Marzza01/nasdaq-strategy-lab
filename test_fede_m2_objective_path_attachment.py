"""Acceptance of the independent M2 path attachment on existing dossier fixtures."""
import json,unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_m2_dossier417 import M2Store,replay,backup,restore,verify_archive
from fede_m2_objective_path_attachment import review,from_store,export
from fede_local_journal_store import digest
from fede_dossier_contract_evidence import build as contract
from fede_dossier_volume_evidence import build as volume
from test_fede_m2_poi_binding import packet

class M2PathAttachmentTests(unittest.TestCase):
    def setUp(self):
        self.q,self.chosen,_=packet()
        self.q["economic_plan"]["liquidity_poi_selection"]=self.chosen

    def bound(self,q=None):
        q=self.q if q is None else q
        r=replay(q)
        return r,review(request=q,economic_binding_sha256=r["economic"]["economic_sha256"],request_sha256=digest(q))

    def test_exact_paths_and_unchanged_sequence(self):
        before=deepcopy(self.q);r,a=self.bound();self.assertEqual(self.q,before)
        self.assertEqual(replay(self.q),r)
        e=r["economic"];o=e["objectives"];p=a["paths"]
        self.assertEqual(a["sequence_formation_comparisons"],r["sequence"]["geometry_review"]["path_comparisons"])
        self.assertEqual(a["existing_economic_blockers"],e["blockers"])
        self.assertEqual(a["existing_manual_blockers"],r["sequence"]["manual_review"]["blockers"])
        self.assertEqual(a["economic_sha256"],e["economic_sha256"])
        self.assertEqual(a["prefix_sha256"],r["sequence"]["prefix_sha256"])
        self.assertEqual(p["entry_to_reference"],p["entry_to_declared_tp"])
        self.assertEqual(p["entry_to_intermediate"]["target_ticks"],o["intermediate_ticks"])
        self.assertEqual(p["entry_to_reference"]["target_ticks"],o["final_reference_ticks"])
        self.assertEqual(set(p["entry_to_reference"]["timeframes"]),{"1","2","3","5","15"})
        self.assertFalse(p["entry_to_reference"]["timeframes"]["15"]["inventory_available"])
        self.assertIsNone(p["entry_to_reference"]["timeframes"]["15"]["counts"])
        self.assertEqual(a["attachment_sha256"],digest({k:v for k,v in a.items() if k!="attachment_sha256"}))
        self.assertFalse(a["execution_authorized"]);self.assertIsNone(a["source_eligibility"])
        self.assertFalse(a["source_single_gap_rule_confirmed"])

    def test_offsets_and_anchors_remain_independent(self):
        _,a=self.bound();q=deepcopy(self.q)
        q["economic_plan"]["target_offset_ticks"]=3
        _,b=self.bound(q)
        self.assertEqual(a["paths"]["entry_to_reference"],b["paths"]["entry_to_reference"])
        self.assertEqual(b["paths"]["entry_to_declared_tp"]["distance_ticks"],a["paths"]["entry_to_reference"]["distance_ticks"]+3)
        self.assertNotEqual(a["attachment_sha256"],b["attachment_sha256"])
        q["economic_plan"]["entry_reference"]="116.75"
        _,c=self.bound(q)
        self.assertEqual(c["paths"]["close_to_reference"],b["paths"]["close_to_reference"])
        self.assertEqual(c["paths"]["entry_to_reference"]["anchor_ticks"],b["paths"]["entry_to_reference"]["anchor_ticks"]-1)
        self.assertFalse(c["planned_entry_is_fill"])

    def test_binding_and_absence_guards(self):
        r,_=self.bound();e=r["economic"]["economic_sha256"];h=digest(self.q)
        for eh,rh in (("foreign",h),(e,"foreign")):
            with self.assertRaises(ValueError):review(request=self.q,economic_binding_sha256=eh,request_sha256=rh)
        for change in ("feed","target","prefix"):
            q=deepcopy(self.q)
            if change=="feed":q["feed_id"]="foreign"
            if change=="target":q["economic_plan"]["target_offset_ticks"]=1
            if change=="prefix":q["review"]["bars"][0]["close"]=101
            with self.subTest(change=change),self.assertRaises(ValueError):
                review(request=q,economic_binding_sha256=e,request_sha256=h)
        q=deepcopy(self.q);del q["economic_plan"]
        with self.assertRaisesRegex(ValueError,"economics required"):
            review(request=q,economic_binding_sha256=e,request_sha256=digest(q))

    def test_optional_market_metadata_is_bound_not_authenticated(self):
        _,a=self.bound();q=deepcopy(self.q)
        q["volume_evidence"]=volume(q,volumes={"60":[(b["timestamp"],100+i) for i,b in enumerate(q["review"]["bars"])]},
            provenance="synthetic_test",evidence_ref="synthetic volume")
        q["contract_evidence"]=contract(q,contract="MNQZ2026",provenance="synthetic_test",evidence_ref="synthetic contract")
        r,b=self.bound(q)
        self.assertEqual(a["paths"],b["paths"])
        self.assertEqual(a["economic_sha256"],b["economic_sha256"])
        self.assertEqual(b["contract_review_sha256"],r["contract_review"]["review_sha256"])
        self.assertEqual(b["volume_review_sha256"],r["volume_review"]["review_sha256"])
        self.assertNotEqual(a["request_sha256"],b["request_sha256"])
        self.assertFalse(b["provider_authenticated"])
        bad=deepcopy(q);bad["volume_evidence"]["cadences"]["60"]["rows"][0]["volume"]=-1
        with self.assertRaises(ValueError):self.bound(bad)

    def test_store_export_revision_and_backup(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp);db=p/"m2.db";arc=p/"m2.json";out=p/"path.json"
            legacy={k:v for k,v in self.q.items() if k!="economic_plan"}
            with M2Store(db,create=True) as s:
                a=s.save(dict(dossier_id="m2",expected_head=None,request=legacy))
                b=s.save(dict(dossier_id="m2",expected_head=a["row_hash"],request=self.q))
                before=s.history()
                with self.assertRaisesRegex(ValueError,"economics required"):from_store(store=s,row_hash=a["row_hash"])
                with self.assertRaisesRegex(ValueError,"revision absent"):from_store(store=s,row_hash="foreign")
                x=export(store=s,row_hash=b["row_hash"],destination=out)
                self.assertEqual(x["dossier_revision"],2)
                self.assertEqual(json.loads(out.read_bytes()),x)
                self.assertEqual(x["paths"],self.bound()[1]["paths"])
                with self.assertRaises(FileExistsError):export(store=s,row_hash=b["row_hash"],destination=out)
                from fede_m23_target_offset_review import from_store as offset_from_store, export as offset_export, review as offset_review
                offset_path=p/"offset.json"
                offset=offset_export(model="M2",store=s,row_hash=b["row_hash"],destination=offset_path)
                self.assertEqual(json.loads(offset_path.read_bytes()),offset)
                self.assertEqual(offset["comparisons"],offset_review(x)["comparisons"])
                self.assertEqual(offset["attachment_sha256"],x["attachment_sha256"])
                self.assertEqual(offset["dossier_revision"],2)
                self.assertFalse(offset["execution_authorized"])
                with self.assertRaises(FileExistsError):
                    offset_export(model="M2",store=s,row_hash=b["row_hash"],destination=offset_path)
                self.assertEqual(s.history(),before)
            m=backup(db,arc);self.assertEqual(verify_archive(arc),m)
            restore(arc,p/"restored.db")
            with M2Store(p/"restored.db") as s:
                self.assertEqual(s.history(),before)
                self.assertEqual(from_store(store=s,row_hash=b["row_hash"]),x)
                self.assertEqual(offset_from_store(model="M2",store=s,row_hash=b["row_hash"]),offset)

if __name__=="__main__":unittest.main()
