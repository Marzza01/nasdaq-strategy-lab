import unittest,tempfile,sqlite3
from contextlib import closing
from pathlib import Path
from copy import deepcopy
from datetime import timedelta
from fede_v14_documentary_archive import make,inspect,batch,read_reservations
from fede_2026_legacy_schema_review import digest
from test_fede_2026_legacy_schema_review import CUT,shifted,row

class ArchiveTests(unittest.TestCase):
    def build(self,record=None,kind="adjudication",locator="1",**kw):
        return make(kind=kind,source_ref="fixture",locator=locator,
            record=record if record is not None else shifted("M1","ASIA","2026-09-26T00:15:00Z"),
            observed_at=CUT,**kw)
    def test_explicit_clock_only(self):
        for model in ("M1","M2","M3"):
            a=self.build(shifted(model,"ASIA","2026-09-26T00:15:00Z"))
            r=inspect(a,as_of=CUT)
            self.assertEqual(r["compatible_review_session"],"ASIA_PM")
            self.assertEqual(r["ny_civil_date"],"2026-09-25")
            self.assertIsNone(r["availability"]);self.assertFalse(r["execution_authorized"])
            self.assertTrue(all(v is None for v in r["legacy_review"]["root_opportunities"].values()))
        a=self.build(shifted("M1","ASIA","2026-09-25T08:30:00-04:00"))
        self.assertIsNone(inspect(a,as_of=CUT)["compatible_review_session"])
    def test_reservation_remains_claim(self):
        a=self.build(row(),kind="reservation")
        r=inspect(a,as_of=CUT)
        self.assertEqual(r["legacy_review"]["legacy_reported_outcome"],"TP")
        self.assertIsNone(r["legacy_review"]["root_budget_consumed"])
        self.assertEqual(r["legacy_review"]["root_execution_reports"],[])
    def test_availability_and_cutoff(self):
        with self.assertRaises(ValueError):self.build(availability=dict(known_at=CUT+timedelta(seconds=1),evidence_ref="x"))
        a=self.build(availability=dict(known_at=CUT-timedelta(hours=1),evidence_ref="fixture"))
        r=inspect(a,as_of=CUT)
        self.assertFalse(r["availability_authenticated"])
        self.assertEqual(r["availability"]["evidence_ref"],"fixture")
        with self.assertRaises(ValueError):inspect(a,as_of=CUT-timedelta(seconds=1))
    def test_digests_duplicate_and_independence(self):
        a=self.build();b=self.build(row(),kind="reservation")
        r=batch([a,b],as_of=CUT)
        self.assertEqual(r,batch([b,a],as_of=CUT))
        self.assertFalse(r["payload"]["cross_kind_link_inferred"])
        with self.assertRaises(ValueError):batch([a,a],as_of=CUT)
        c=deepcopy(a);c["payload"]["record"]["decision"]="REJECTED"
        c["archive_sha256"]=digest(c["payload"])
        with self.assertRaises(ValueError):inspect(c,as_of=CUT)
    def test_readonly_sqlite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"legacy.db"
            with closing(sqlite3.connect(p)) as db:
                db.execute("CREATE TABLE session_ledger (trading_date TEXT NOT NULL,session TEXT NOT NULL,trade_id TEXT NOT NULL,risk_fraction TEXT NOT NULL,outcome TEXT,entry_timestamp TEXT,PRIMARY KEY(trading_date,session))")
                db.execute("INSERT INTO session_ledger VALUES(?,?,?,?,?,?)",tuple(row()[k] for k in ("trading_date","session","trade_id","risk_fraction","outcome","entry_timestamp")));db.commit()
            before=p.read_bytes()
            a=read_reservations(p,source_ref="fixture",observed_at=CUT)
            self.assertEqual(len(a),1);self.assertEqual(before,p.read_bytes())
            self.assertIsNone(inspect(a[0],as_of=CUT)["legacy_review"]["root_budget_consumed"])
            with closing(sqlite3.connect(p)) as db:db.execute("ALTER TABLE session_ledger ADD COLUMN extra TEXT");db.commit()
            with self.assertRaisesRegex(ValueError,"schema mismatch"):read_reservations(p,source_ref="fixture",observed_at=CUT)
