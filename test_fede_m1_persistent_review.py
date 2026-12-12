import unittest
from copy import deepcopy
from pathlib import Path
from fede_live_observer_store import ObserverStore,canonical
from fede_m1_evidence_store import M1EvidenceStore
from fede_m1_review_workflow import save_review,list_reviews,export_review
from fede_m1_evidence_backup import backup,restore,NAMES
from test_fede_live_observer_store import CFG
from test_fede_m1_evidence_store import EvidenceTests as Fixture

class PersistentTests(unittest.TestCase):
    def setUp(self):
        self.f=Fixture();self.f.setUp();self.addCleanup(self.f.doCleanups)
    def packet(self,head=None):
        return dict(**self.f.anchor,expected_head=head,review_inputs={"record_id":self.f.risk["record_id"]})
    def test_roundtrip_legacy_and_backup(self):
        f=self.f;root=f.parent.parent
        with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as e:
            before=o.status()
            a=e.save(kind="risk",expected_head=None,**f.risk)
            r=save_review(e,self.packet(a["row_hash"]))
            self.assertEqual(r,save_review(e,self.packet(r["row_hash"])))
            self.assertEqual(list_reviews(e)[0]["row_hash"],r["row_hash"])
            self.assertEqual(export_review(e,r["row_hash"],root/"review.json"),r)
            with self.assertRaises(FileExistsError):export_review(e,r["row_hash"],root/"review.json")
            self.assertEqual(o.status(),before)
            history=e.history();backup(store=e,destination=root/"pair.zip")
        restore(archive=root/"pair.zip",destination=root/"new")
        with ObserverStore(root/"new"/NAMES[0],**CFG) as o,M1EvidenceStore(root/"new"/NAMES[1],o) as e:
            self.assertEqual(e.history(),history)
    def test_stale_and_foreign_candidate(self):
        f=self.f
        with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as e:
            r=save_review(e,self.packet())
            with self.assertRaisesRegex(ValueError,"Stale"):save_review(e,self.packet())
            q=self.packet(r["row_hash"]);q["review_inputs"]["record_id"]="foreign"
            with self.assertRaises(ValueError):save_review(e,q)
            self.assertEqual(e.history(),[r])
    def test_integrated_position_binding(self):
        from test_fede_2026_m1_objective_risk_binding import ObjectiveBindingTests
        f=ObjectiveBindingTests()
        try:
            f.setUp();base=f.fixture;args={k:v for k,v in f.args.items() if k not in ("output","prefix_rows")}
            with ObserverStore(base.parent,**CFG) as o,M1EvidenceStore(base.path,o) as e:
                r=e.save(kind="integrated_review",expected_head=None,**base.anchor,**args)
                pre=e.save(kind="objective_risk",expected_head=r["row_hash"],**base.anchor,**args)
                base.risk["plan"]=args["plan"];p=base.position(pre)
                result=pre["result"];roles=result["objective_declaration"]["roles"]
                p["position"]["entry_fill"]["price"]=args["plan"]["entry_reference"]
                p["position"]["plan"].update(initial_stop=args["plan"]["initial_stop"],
                    final_target=roles["final"]["price_ticks"]/4,intermediate=roles["intermediate"]["price_ticks"]/4 if roles["intermediate"] else None)
                q=dict(**base.anchor,**args,objective_binding_sha256=result["objective_declaration_sha256"],
                    **{k:p[k] for k in ("position","position_binding","position_scope","post_ledger_inputs")})
                with self.assertRaisesRegex(ValueError,"anchor absent"):e.save(kind="objective_position",expected_head=pre["row_hash"],integrated_review_row_hash="bad",**q)
                pos=e.save(kind="objective_position",expected_head=pre["row_hash"],integrated_review_row_hash=r["row_hash"],**q)
                self.assertEqual(pos["result"]["integrated_review_row_hash"],r["row_hash"])
                self.assertFalse(pos["result"]["execution_authorized"])
                self.assertEqual(canonical(e.history()[-1]),canonical(pos))
        finally:f.doCleanups()
