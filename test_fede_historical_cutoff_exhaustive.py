import unittest
from datetime import date
from types import SimpleNamespace
from unittest.mock import patch
from copy import deepcopy
from fede_historical_cutoff_exhaustive import audit_window,validate_checkpoint,digest,KIND
from fede_historical_cutoff_review import load_windows,review_at

class ExhaustiveTests(unittest.TestCase):
    def test_real_first_cut(self):
        t,p=next(load_windows())
        cut=min(q["identity"]["cut"] for q,x in p)
        past=[(q,x) for q,x in p if q["identity"]["cut"]==cut]
        r=audit_window(t,past)
        self.assertEqual(r["cuts"],1)
        self.assertEqual(r["records"],len(past))
    def test_duplicate_rejected(self):
        t=SimpleNamespace()
        p={"record_id":"a","identity":{"cut":"x"}}
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            audit_window(t,[(p,{}),(p,{})])
    def test_checkpoint_tampering_and_order(self):
        fp={"x":1}
        row=dict(day="2026-10-01",session="NY_AM",records=2,cuts=1,cut_witness_sha256="h")
        ref=dict(day=row["day"],session=row["session"],geometry_records=2,distinct_cuts=1)
        s=dict(kind=KIND,identity=fp,rows=[row],rows_sha256=digest([row]))
        self.assertEqual(validate_checkpoint(s,fp,[ref]),[row])
        for change in ("hash","identity","count"):
            q=deepcopy(s)
            if change=="hash":q["rows_sha256"]="wrong"
            elif change=="identity":q["identity"]={"x":2}
            else:
                q["rows"][0]["records"]=3
                q["rows_sha256"]=digest(q["rows"])
            with self.assertRaises(ValueError):validate_checkpoint(q,fp,[ref])
    def test_wrong_visible_history(self):
        t=SimpleNamespace(day=date(2026,10,1),session="NY_AM")
        cut="2026-10-01T14:00:00+00:00"
        p={"record_id":"a","identity":{"cut":cut}}
        payload=dict(day=t.day.isoformat(),session=t.session,cut=cut,kind=KIND,
            current_records=[{"record":p}],visible_geometry=[],source_assertions_added=0,
            source_fidelity_certified=False,execution_authorized=False,untouched_holdout=False)
        with patch("fede_historical_cutoff_exhaustive.review_at",return_value=dict(payload=payload,payload_sha256=digest(payload))):
            with self.assertRaisesRegex(ValueError,"Visible history"):
                audit_window(t,[(p,{})])
