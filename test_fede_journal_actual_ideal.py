import unittest,tempfile
from pathlib import Path
from datetime import datetime,timedelta,timezone
from copy import deepcopy
from fede_local_journal_store import JournalStore,digest
from fede_local_opportunity_store import OpportunityStore
from fede_journal_actual_ideal import bind,compare
from test_fede_historical_journal_review import fixture as journal_fixture
from test_fede_day33_opportunity_review import fixture as opportunity_fixture,ev

class ActualIdealTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.j=JournalStore(Path(self.tmp.name)/"j.db");self.addCleanup(self.j.close)
        self.o=OpportunityStore(Path(self.tmp.name)/"o.db");self.addCleanup(self.o.close)
        self.a=journal_fixture()
        self.b=opportunity_fixture()
        self.b.update(day=self.a["day"],as_of=self.a["as_of"],disposition=ev("ideal_counterfactual"))
        self.b["fields"].update(planned_rrr=ev({"risk":"2","reward":"5"}),ideal_trade_notes=ev("hypothetical"))
        self.j.save(record=self.a,expected_revision=0);self.o.save(record=self.b,expected_revision=0)
        self.cut=datetime.now(timezone.utc)+timedelta(seconds=1)
    def link(self,**kw):
        q=dict(day=self.a["day"],session="NY_AM",trade_id="synthetic_1",journal_revision=1,origin="simulation",
            opportunity_id=self.b["opportunity_id"],ideal_revision=1,known_at=self.cut,evidence_ref="synthetic",reason="manual relation")
        q.update(kw);return bind(self.j,self.o,**q)
    def review(self,link=None,cut=None):return compare(self.j,self.o,link=link or self.link(),as_of=cut or self.cut)
    def test_separate_metrics(self):
        out=self.review();r=out["payload"]
        self.assertEqual(out["payload_sha256"],digest(r))
        self.assertEqual(r["actual_supplied"]["closed_net_usd"],10)
        self.assertEqual(r["actual_supplied"]["realized_net_R_on_supplied_initial_risk"],.5)
        self.assertEqual(r["ideal_counterfactual"]["planned_rrr"]["reward_per_risk"],"5/2")
        self.assertIsNone(r["ideal_counterfactual"]["pnl_usd"]);self.assertIsNone(r["comparison"]["outcome_difference"])
        self.assertFalse(r["actual_supplied"]["fills_authenticated"]);self.assertFalse(r["execution_authorized"])
    def test_wrong_reference_and_tampering(self):
        for kw in ({"trade_id":"missing"},{"journal_revision":2},{"origin":"source_example"}):
            with self.assertRaises(ValueError):self.link(**kw)
        link=self.link();link["payload"]["reason"]="changed"
        with self.assertRaisesRegex(ValueError,"Link identity"):self.review(link)
        link=self.link();link["payload"]["actual"]["row_hash"]="bad";link["link_sha256"]=digest(link["payload"])
        with self.assertRaisesRegex(ValueError,"Snapshot hash"):self.review(link)
    def test_pinned_revisions_and_no_mutation(self):
        link=self.link();before=self.review(link)
        self.a["trades"][0]["analysis_notes"]="later revision"
        self.j.save(record=self.a,expected_revision=1,revision_reason="edit")
        self.b["fields"]["ideal_trade_notes"]=ev("later ideal")
        self.o.save(record=self.b,expected_revision=1,revision_reason="edit")
        self.assertEqual(before,self.review(link))
        self.assertEqual(len(self.j.history(day=self.a["day"],session="NY_AM")),2)
    def test_future_and_preexisting_claim(self):
        link=self.link()
        with self.assertRaisesRegex(ValueError,"unavailable"):self.review(link,self.cut-timedelta(seconds=2))
        with self.assertRaisesRegex(ValueError,"precedes"):self.link(known_at=self.a["as_of"])
    def test_nonideal_and_wrong_date(self):
        self.b["disposition"]=ev("not_taken_reported")
        self.o.save(record=self.b,expected_revision=1,revision_reason="not ideal")
        with self.assertRaisesRegex(ValueError,"counterfactual"):self.link(ideal_revision=2)
        q=deepcopy(self.b);q.update(opportunity_id="different-day",day=self.a["day"]-timedelta(days=1),disposition=ev("ideal_counterfactual"))
        self.o.save(record=q,expected_revision=0)
        with self.assertRaisesRegex(ValueError,"Different declared"):self.link(opportunity_id="different-day")
    def test_partial_actual_remains_partial(self):
        self.a["trades"][0]["exit_fills"].pop()
        self.j.save(record=self.a,expected_revision=1,revision_reason="partial supplied")
        r=self.review(self.link(journal_revision=2))["payload"]
        self.assertEqual(r["actual_supplied"]["remaining_contracts"],3)
        self.assertIsNone(r["actual_supplied"]["realized_net_R_on_supplied_initial_risk"])
