import unittest,tempfile
from pathlib import Path
from datetime import datetime,timezone
from fede_local_journal_store import JournalStore
from fede_local_opportunity_store import OpportunityStore
from fede_local_journal_review_ui import actual_choices,ideal_choices,bind_selected,write_link,read_link
from test_fede_historical_journal_review import fixture as jf
from test_fede_day33_opportunity_review import fixture as of,ev

class ReviewUITests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name);self.j=JournalStore(self.p/"j.db");self.addCleanup(self.j.close)
        self.o=OpportunityStore(self.p/"o.db");self.addCleanup(self.o.close)
        a=jf();self.j.save(record=a,expected_revision=0)
        b=of();b.update(day=a["day"],as_of=a["as_of"],disposition=ev("ideal_counterfactual"))
        self.o.save(record=b,expected_revision=0)
        b["origin"]=ev("source_example");self.o.save(record=b,expected_revision=0)
        b["origin"]=ev("personal_report");b["session"]="ASIA_PM";self.o.save(record=b,expected_revision=0)
    def picks(self):
        a=next(iter(actual_choices(self.j).values()))
        ideals=ideal_choices(self.o,a)
        self.assertEqual(len(ideals),1)
        return a,next(iter(ideals.values()))
    def test_explicit_selection_and_hash(self):
        a,b=self.picks()
        args=dict(known_at=datetime.now(timezone.utc),reason="review",evidence_ref="fixture")
        r=bind_selected(self.j,self.o,a,b,**args)
        self.assertEqual(r["payload"]["actual_supplied"]["closed_net_usd"],10)
        self.assertIsNone(r["payload"]["ideal_counterfactual"]["pnl_usd"])
        b["row_hash"]="changed"
        with self.assertRaisesRegex(ValueError,"Selected revision"):bind_selected(self.j,self.o,a,b,**args)
    def test_link_export_no_overwrite(self):
        a,b=self.picks()
        r=bind_selected(self.j,self.o,a,b,known_at=datetime.now(timezone.utc),reason="review",evidence_ref="fixture")
        link=r["payload"]["link"];p=self.p/"link.json";write_link(p,link)
        self.assertEqual(read_link(p),link)
        with self.assertRaises(FileExistsError):write_link(p,link)
        p.write_text('{"x":1,"x":2}',encoding="utf-8")
        with self.assertRaises(ValueError):read_link(p)
