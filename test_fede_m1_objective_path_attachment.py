"""Scoped M1 objective path attachment acceptance, using original dossier fixture."""
import json,unittest
from copy import deepcopy
from pathlib import Path
from fede_2026_m1_objective_risk_binding import review_objective_risk
from fede_2026_model_review_contract import review_observer_m1_risk
from fede_m1_objective_path_attachment import review,from_store,export
from fede_local_journal_store import digest
from fede_live_observer_store import ObserverStore
from fede_m1_evidence_store import M1EvidenceStore
from test_fede_live_observer_store import CFG
import test_fede_2026_m1_objective_risk_binding as fixtures

class ObjectivePathAttachmentTests(unittest.TestCase):
    def setUp(self):
        self.f=fixtures.ObjectiveBindingTests()
        self.addCleanup(self.f.doCleanups)
        self.f.setUp()
        self.args=self.f.args

    def bound(self,q=None):
        a=self.args if q is None else q
        b=review_objective_risk(**a)
        return b,review(**a,objective_binding_sha256=b["objective_declaration_sha256"])

    def test_exact_binding_and_legacy_unchanged(self):
        before=deepcopy(self.args);b,r=self.bound()
        self.assertEqual(self.args,before)
        self.assertEqual(review_objective_risk(**self.args),b)
        self.assertEqual(r["objective_declaration_sha256"],b["objective_declaration_sha256"])
        self.assertEqual(r["observer_prefix_sha256"],self.args["output"]["payload"]["prefix_sha256"])
        self.assertEqual(r["attachment_sha256"],digest({k:v for k,v in r.items() if k!="attachment_sha256"}))
        p=r["paths"];self.assertEqual(p["entry_to_reference"],p["entry_to_declared_tp"])
        self.assertEqual(p["close_to_reference"],p["entry_to_reference"])
        self.assertEqual(set(p["entry_to_reference"]["timeframes"]),{"1","2","3","5","15"})
        self.assertFalse(r["execution_authorized"]);self.assertFalse(r["source_single_gap_rule_confirmed"])
        self.assertIsNone(r["source_eligibility"]);self.assertFalse(r["prior_external_fvg_inventory_included"])

    def test_offset_and_entry_anchor_distinct(self):
        q=deepcopy(self.args);side=q["plan"]["side"]
        q["plan"]["entry_reference"]-=side*.25
        q["plan"]["initial_stop"]-=side*.25
        b=review_observer_m1_risk(**{k:v for k,v in q.items() if k!="selection"})
        q["selection"].update(risk_plan_sha256=b["declared_risk_review"]["risk_plan_sha256"],
                              final_target_offset_ticks=3,intermediate_level_id=None)
        b,r=self.bound(q);p=r["paths"]
        self.assertEqual(p["entry_to_reference"]["anchor_ticks"],p["close_to_reference"]["anchor_ticks"]-side)
        self.assertEqual(p["entry_to_declared_tp"]["target_ticks"],p["entry_to_reference"]["target_ticks"]+side*3)
        self.assertEqual(p["entry_to_declared_tp"]["distance_ticks"],p["entry_to_reference"]["distance_ticks"]+3)
        self.assertIsNone(p["entry_to_intermediate"])
        self.assertEqual(r["directional_offset_ticks"],3)
        self.assertFalse(r["planned_entry_is_fill"])

    def test_offsets_do_not_change_reference_path(self):
        q=deepcopy(self.args);q["selection"]["intermediate_level_id"]=None
        _,a=self.bound(q);q["selection"]["final_target_offset_ticks"]=-1
        _,b=self.bound(q)
        self.assertEqual(a["paths"]["entry_to_reference"],b["paths"]["entry_to_reference"])
        self.assertEqual(b["paths"]["entry_to_declared_tp"]["distance_ticks"],a["paths"]["entry_to_reference"]["distance_ticks"]-1)
        self.assertNotEqual(a["attachment_sha256"],b["attachment_sha256"])

    def test_wrong_declaration_or_prefix_rejected(self):
        b=review_objective_risk(**self.args);h=b["objective_declaration_sha256"]
        with self.assertRaisesRegex(ValueError,"binding mismatch"):review(**self.args,objective_binding_sha256="foreign")
        for field in ("final_level_id","evidence_ref"):
            q=deepcopy(self.args);q["selection"][field]="foreign"
            with self.subTest(field=field),self.assertRaises(ValueError):review(**q,objective_binding_sha256=h)
        q=deepcopy(self.args);q["prefix_rows"][0]["close_ticks"]+=1
        with self.assertRaises(ValueError):review(**q,objective_binding_sha256=h)
        q=deepcopy(self.args);q["prefix_rows"].append(deepcopy(q["prefix_rows"][-1]))
        with self.assertRaises(ValueError):review(**q,objective_binding_sha256=h)

    def test_unicode_objective_declaration_uses_source_digest(self):
        q=deepcopy(self.args)
        q["selection"]["evidence_ref"]="Declaración ñ / Δ"
        b,r=self.bound(q)
        from fede_2026_bound_context_review import digest as source_digest
        d=b["objective_declaration"]
        self.assertEqual(r["objective_declaration_sha256"],source_digest(d))
        self.assertNotEqual(digest(d),source_digest(d))
        self.assertEqual(r["attachment_sha256"],digest({k:v for k,v in r.items() if k!="attachment_sha256"}))
        with self.assertRaisesRegex(ValueError,"binding mismatch"):
            review(**q,objective_binding_sha256=digest(d))

    def test_store_export_and_restore(self):
        from fede_m1_evidence_backup import backup,restore,NAMES
        f=self.f.fixture
        risk={**f.anchor,**{k:v for k,v in self.args.items() if k not in ("output","prefix_rows")}}
        b,direct=self.bound()
        dest=f.parent.with_name("objective-path.json")
        archive=f.parent.with_name("path-backup.zip")
        with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as s:
            a=s.save(kind="risk",expected_head=None,**{k:v for k,v in risk.items() if k!="selection"})
            saved=s.save(kind="objective_risk",expected_head=a["row_hash"],**risk)
            before=s.history()
            with self.assertRaisesRegex(ValueError,"absent"):from_store(store=s,row_hash=a["row_hash"])
            out=export(store=s,row_hash=saved["row_hash"],destination=dest)
            self.assertEqual(json.loads(dest.read_bytes()),out)
            self.assertEqual(out["paths"],direct["paths"])
            self.assertEqual(out["objective_declaration_sha256"],b["objective_declaration_sha256"])
            self.assertEqual(out["evidence_row_hash"],saved["row_hash"])
            self.assertEqual(out["attachment_sha256"],digest({k:v for k,v in out.items() if k!="attachment_sha256"}))
            with self.assertRaises(FileExistsError):export(store=s,row_hash=saved["row_hash"],destination=dest)
            from fede_m1_target_offset_review import from_store as offset_from_store, export as offset_export, review as offset_review
            offset_path=dest.with_name("objective-offset.json")
            offset=offset_export(store=s,row_hash=saved["row_hash"],destination=offset_path)
            self.assertEqual(json.loads(offset_path.read_bytes()),offset)
            self.assertEqual(offset["timeframes"],offset_review(out)["timeframes"])
            self.assertEqual(offset["attachment_sha256"],out["attachment_sha256"])
            self.assertEqual(offset["objective_declaration_sha256"],b["objective_declaration_sha256"])
            self.assertFalse(offset["execution_authorized"])
            with self.assertRaises(FileExistsError):
                offset_export(store=s,row_hash=saved["row_hash"],destination=offset_path)
            self.assertEqual(s.history(),before)
            m=backup(store=s,destination=archive)
        restored=f.parent.with_name("path-restored")
        self.assertEqual(restore(archive=archive,destination=restored),m)
        with ObserverStore(restored/NAMES[0],**CFG) as o,M1EvidenceStore(restored/NAMES[1],o) as s:
            self.assertEqual(s.history(),before)
            self.assertEqual(from_store(store=s,row_hash=saved["row_hash"]),out)
            self.assertEqual(offset_from_store(store=s,row_hash=saved["row_hash"]),offset)

if __name__=="__main__":unittest.main()
