import json
import tempfile
import unittest
from copy import deepcopy
from datetime import timedelta
from pathlib import Path
from fede_local_journal_ui import Editor,read_form,strict_json,blank,build,PUBLIC,pretty
from fede_local_journal_store import JournalStore,ConflictError,encode
from fede_historical_journal_review import DAY_FIELDS,LIST_FIELDS
from test_fede_historical_journal_review import fixture

class JournalEditorTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"journal.sqlite3"
        self.db=JournalStore(self.path);self.addCleanup(self.db.close)
        self.e=Editor(self.db)
    def open(self,q):
        return self.e.open(q["day"],q["session"],q["as_of"])
    def form(self,raw):
        c={k:"" if raw["context"].get(k) is None else pretty(raw["context"][k]) if k in LIST_FIELDS else raw["context"][k] for k in DAY_FIELDS}
        v={k:raw[k] or "" for k in ("day","session","as_of","status","reason","evidence_ref")}
        return read_form(v,c,pretty(raw["trades"]))
    def test_new_preview_without_persistence_and_save(self):
        q=fixture();r=self.open(q)
        self.assertEqual(r["status"],"unresolved")
        self.assertEqual(r["trades"],[])
        _,result=self.e.validate(q)
        self.assertEqual(result["supplied_trade_reviews"][0]["realized_net_R_on_supplied_initial_risk"],.5)
        self.assertEqual(self.db.list_records(),[])
        a=self.e.save(q,"");self.assertEqual(a["revision"],1)
        self.assertEqual(self.e.history(),[a])
    def test_no_trade_and_null_vs_empty(self):
        q=fixture();q.update(trades=[],status="no_trade_reported",reason="no clear setup")
        self.open(q);record=self.form(encode(q))
        row=self.e.save(record,"")
        self.assertEqual(row["review"]["context"]["mistake_tags"],[])
        self.assertIsNone(row["review"]["context"]["before_chart_refs"])
        self.assertEqual(row["review"]["reported_status"],"no_trade_reported")
        self.assertEqual(row["review"]["supplied_trade_reviews"],[])
    def test_loaded_key_and_conflict(self):
        q=fixture()
        with self.assertRaisesRegex(ValueError,"Abra"):self.e.save(q,"")
        self.open(q)
        other=deepcopy(q);other["session"]="other"
        with self.assertRaisesRegex(ValueError,"Abra"):self.e.save(other,"")
        a=self.e.save(q,"")
        e2=Editor(self.db);e2.open(q["day"],q["session"],q["as_of"])
        q["context"]["analysis_notes"]="new notes"
        b=e2.save(q,"correction")
        q["context"]["analysis_notes"]="stale"
        with self.assertRaises(ConflictError):self.e.save(q,"stale correction")
        self.assertEqual(self.e.history(),[a,b]);self.assertEqual(self.e.revision,1)
    def test_revision_reason_and_roundtrip(self):
        q=fixture();self.open(q);a=self.e.save(q,"")
        raw=self.open(q)
        self.assertEqual(self.e.save(self.form(raw),""),a)
        raw["context"]["correction_notes"]="reviewed"
        with self.assertRaisesRegex(ValueError,"reason"):self.e.save(self.form(raw),"")
        b=self.e.save(self.form(raw),"review correction")
        self.assertEqual(b["revision"],2)
    def test_strict_json_and_bad_trade_shape(self):
        for x in ('{"a":1,"a":2}',"[NaN]","[Infinity]"):
            with self.assertRaises(ValueError):strict_json(x)
        q=encode(fixture())
        for x in ({},[1],[{"order":{},"entry_fill":{},"exit_fills":[1]}]):
            q["trades"]=x
            with self.assertRaises(ValueError):self.form(q)
    def test_manifest(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertFalse(build()["execution_authorized"])
