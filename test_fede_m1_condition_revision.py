import unittest
from copy import deepcopy
from datetime import timedelta
from fede_live_observer_store import ObserverStore
from fede_m1_evidence_store import M1EvidenceStore,restore
from fede_m1_condition_revision import save
from fede_m1_source_checklist import from_store
from test_fede_live_observer_store import CFG
import test_fede_m1_evidence_store as fixtures

class RevisionTests(unittest.TestCase):
    def test_append_and_reject_foreign_or_future(self):
        f=fixtures.EvidenceTests();f.setUp();self.addCleanup(f.doCleanups)
        with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as e:
            first=e.save(kind="integrated_review",expected_head=None,**f.risk)
            cut=f.risk["context_packet"]["context"]["as_of"]
            q=dict(parent_row_hash=first["row_hash"],expected_head=first["row_hash"],
                changes={"path_clarity":dict(value="confirmed",available_at=cut,evidence_ref="synthetic reviewer")})
            bad=deepcopy(q);bad["changes"]["path_clarity"]["available_at"]=cut+timedelta(seconds=1)
            with self.assertRaisesRegex(ValueError,"cutoff"):save(e,bad)
            second=save(e,q)
            self.assertEqual(second["input"]["revision_parent_hash"],first["row_hash"])
            ck=from_store(e,second["row_hash"])
            path=next(x for x in ck["conditions"] if x["condition"]=="path_clarity")
            self.assertEqual(path["reviewer_evidence"]["value"],"confirmed")
            self.assertEqual(path["case_state"],"unresolved")
            self.assertFalse(path["independent_source_confirmation"])
            self.assertFalse(ck["execution_authorized"])
            with self.assertRaisesRegex(ValueError,"Stale"):save(e,q)
            q["expected_head"]=second["row_hash"]
            with self.assertRaisesRegex(ValueError,"not latest"):save(e,q)
            altered=restore(deepcopy(second["input"]))
            altered["revision_parent_hash"]=second["row_hash"];altered["plan"]["equity_usd"]="20000"
            with self.assertRaisesRegex(ValueError,"initial review inputs"):e.save(kind="integrated_review",expected_head=second["row_hash"],**altered)
            self.assertEqual(e.history()[0],first)
            self.assertEqual(len(e.history()),2)
