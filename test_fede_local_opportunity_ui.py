import unittest,json,tempfile
from pathlib import Path
from copy import deepcopy
from fede_local_opportunity_ui import Editor,form_raw,STRUCTURED,FIELDS,build,PUBLIC,pretty
from fede_local_opportunity_store import OpportunityStore,verified_payload,ConflictError
from test_fede_day33_opportunity_review import fixture,T

def form(raw):
    meta={k:raw[k] for k in ("day","session","as_of","opportunity_id")}
    for k in ("origin","disposition"):
        meta[k]=raw[k]["value"];meta[k+"_at"]=raw[k]["available_at"];meta[k+"_ref"]=raw[k]["evidence_ref"]
    fields={}
    for k in FIELDS:
        x=raw["fields"].get(k)
        fields[k]=("","","") if x is None else (pretty(x["value"]) if k in STRUCTURED else str(x["value"]),x["available_at"],x["evidence_ref"])
    return meta,fields

class OpportunityEditorTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.db=OpportunityStore(Path(tmp.name)/"temp.sqlite3");self.addCleanup(self.db.close)
        self.e=Editor(self.db);self.raw=verified_payload(fixture())[0]
    def open(self):
        return self.e.open("simulation","synthetic-1",T)
    def test_preview_save_and_history(self):
        self.open()
        meta,fields=form(self.raw);r=form_raw(meta,fields)
        self.assertEqual(self.e.validate(r)[0],self.raw)
        self.assertEqual(self.db.list_records(origin="simulation"),[])
        a=self.e.save(r,"")
        self.assertEqual(self.e.history(),[a])
        self.assertIsNone(a["review"]["actual_fill"])
    def test_null_absent_and_empty(self):
        self.raw["fields"]["grade"]=None
        self.open();meta,fields=form(self.raw)
        out=form_raw(meta,fields,self.raw)
        self.assertIn("grade",out["fields"]);self.assertIsNone(out["fields"]["grade"])
        self.assertNotIn("event_at",out["fields"])
        self.assertEqual(out["fields"]["after_chart_refs"]["value"]["5m"],[])
    def test_evidence_required_and_json(self):
        meta,fields=form(self.raw)
        for value,at,ref in (("A+","",""),("",T.isoformat(),"e"),("A+",T.isoformat(),"")):
            f=dict(fields,grade=(value,at,ref))
            with self.assertRaises(ValueError):form_raw(meta,f)
        for value in ('{"a":1,"a":2}',"[NaN]","null"):
            f=dict(fields,after_chart_refs=(value,T.isoformat(),"e"))
            with self.assertRaises(ValueError):form_raw(meta,f)
    def test_wrong_key_and_immutable_date(self):
        with self.assertRaises(ValueError):self.e.validate(self.raw)
        self.open()
        other=deepcopy(self.raw);other["origin"]["value"]="personal_report"
        with self.assertRaises(ValueError):self.e.save(other,"")
        self.e.save(self.raw,"")
        other=deepcopy(self.raw);other["session"]="elsewhere"
        with self.assertRaises(ValueError):self.e.save(other,"change")
    def test_stale_and_roundtrip(self):
        self.open();a=self.e.save(self.raw,"")
        e2=Editor(self.db);raw=e2.open("simulation","synthetic-1",T)
        self.assertEqual(e2.save(form_raw(*form(raw),previous=raw),""),a)
        raw["fields"]["grade"]["value"]="B"
        b=e2.save(raw,"correction")
        with self.assertRaises(ConflictError):self.e.save(self.raw,"stale")
        self.assertEqual(e2.history(),[a,b])
    def test_existing_numeric_risk_roundtrip(self):
        q=fixture();q["fields"]["reported_risk_percent"]["value"]=0
        raw=verified_payload(q)[0]
        self.open();a=self.e.save(raw,"")
        meta,fields=form(raw)
        self.assertEqual(form_raw(meta,fields,raw),raw)
        self.assertEqual(self.e.save(form_raw(meta,fields,raw),""),a)
    def test_manifest(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertFalse(build()["execution_authorized"])
