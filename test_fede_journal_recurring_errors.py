import unittest,tempfile
from pathlib import Path
from datetime import date,datetime,timezone
from fede_local_journal_store import JournalStore,digest
from fede_journal_recurring_errors import summarize

def entry(day,session,tags,notes=None):
    return dict(day=day,session=session,as_of=datetime.combine(day,datetime.min.time(),timezone.utc).replace(hour=20),
        status="no_trade_reported",reason="fixture",context=dict(mistake_tags=tags,correction_notes=notes),
        trades=[],evidence_ref="synthetic journal fixture")

class ErrorSummaryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.db=JournalStore(Path(self.tmp.name)/"journal.sqlite3");self.addCleanup(self.db.close)
        self.a=date(2026,10,1);self.b=date(2026,10,2)
    def save(self,d,s,t,n=None,rev=0):
        return self.db.save(record=entry(d,s,t,n),expected_revision=rev,revision_reason="correction" if rev else None)
    def report(self,s=("NY_AM","ASIA_PM")):
        r=summarize(self.db,start=self.a,end=self.b,sessions=s)
        self.assertEqual(r["payload_sha256"],digest(r["payload"]))
        return r["payload"]
    def test_scoped_recurrence_and_null(self):
        self.save(self.a,"NY_AM",["early","Early"],"review")
        self.save(self.a,"ASIA_PM",["early"])
        self.save(self.b,"NY_AM",["early"])
        self.save(self.b,"ASIA_PM",None)
        self.save(date(2026,10,3),"NY_AM",["other"])
        r=self.report();self.assertEqual(r["selected_keys"],4)
        self.assertEqual(r["unassessed_keys"],1)
        self.assertEqual(r["recurring_tags"],1)
        self.assertEqual([(x["tag"],x["journal_keys"],x["distinct_dates"]) for x in r["tags"]],[("early",3,2),("Early",1,1)])
        self.assertEqual(r["tags"][0]["keys_with_correction_note"],1)
        self.assertEqual(self.report(("NY_AM",))["selected_keys"],2)
    def test_revision_and_explicit_empty(self):
        self.save(self.a,"NY_AM",["withdrawn"])
        self.save(self.a,"NY_AM",[],rev=1)
        r=self.report();self.assertEqual(r["explicitly_empty_keys"],1)
        self.assertEqual(r["tags"],[]);self.assertEqual(r["selected"][0]["revision"],2)
    def test_same_day_is_not_recurring(self):
        self.save(self.a,"NY_AM",["x"]);self.save(self.a,"ASIA_PM",["x"])
        r=self.report();self.assertEqual(r["recurring_tags"],0);self.assertEqual(r["tags"][0]["journal_keys"],2)
    def test_absent_and_invalid_scope(self):
        r=self.report();self.assertEqual(r["selected_keys"],0);self.assertTrue(r["missing_days_not_inferred"])
        for s in ([],["NY_AM","NY_AM"],[" "]):
            with self.assertRaises(ValueError):self.report(s)
        with self.assertRaises(ValueError):summarize(self.db,start=self.b,end=self.a,sessions=["NY_AM"])
    def test_integrity_and_no_mutation(self):
        self.save(self.a,"NY_AM",["x"]);before=self.db.list_records()
        self.assertEqual(self.report(),self.report());self.assertEqual(before,self.db.list_records())
        self.db.conn.execute("UPDATE revisions SET review='{}'")
        with self.assertRaisesRegex(ValueError,"integrity"):self.report()
