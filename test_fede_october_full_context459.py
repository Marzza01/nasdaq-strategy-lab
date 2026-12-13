import unittest,json
from tempfile import TemporaryDirectory
from pathlib import Path
from copy import deepcopy
from fede_october_full_context459 import review,fixture,build,PUBLIC,FullContextStore,FORMAT
from fede_october_dossier413 import backup,restore,verify_archive
from fede_october_consolidated458 import ConsolidatedStore
from test_fede_october_bound_management412 import stamp
class FullContextTests(unittest.TestCase):
    def test_join_and_absence(self):
        q=fixture();r=review(q)
        self.assertEqual(r["second_opportunity"]["diagnostics"],[])
        self.assertEqual(r["structure"]["context_label"],"declared_continuation_context")
        self.assertFalse(r["execution_authorized"])
        n=review(dict(q,structure=None,second_opportunity=None))
        self.assertIsNone(n["structure"]);self.assertIsNone(n["second_opportunity"])
    def test_foreign_context(self):
        q=fixture();q["structure"]["tape"]=q["campaign"]["tape"]
        with self.assertRaisesRegex(ValueError,"Exact structure"):review(q)
        q=fixture();q["second_opportunity"]["previous"]=q["campaign"]
        with self.assertRaisesRegex(ValueError,"Exact second"):review(q)
    def test_budget_and_open(self):
        q=fixture();q["second_opportunity"]["proposed_risk_usd"]=196
        self.assertIn("proposed_risk_exceeds_declared_remaining_daily_budget",review(q)["second_opportunity"]["diagnostics"])
        q=fixture();q["campaign"]["management"]["events"].pop()
        with self.assertRaisesRegex(ValueError,"explicitly flat"):review(q)
    def test_store_extension_and_restore(self):
        with TemporaryDirectory() as d:
            p=Path(d);db=p/"new.db";q=fixture()
            with FullContextStore(db,create=True) as s:
                a=s.save(dict(dossier_id="x",expected_head=None,request=q))
                q=deepcopy(q);t=q["campaign"]["tape"];t["bars"].append(dict(timestamp=stamp(240),open_ticks=124,high_ticks=127,low_ticks=120,close_ticks=125))
                t["cut"]=q["campaign"]["management"]["cut"]=stamp(255)
                bad=deepcopy(q);bad["structure"]["context"]["prior_trend"]=-1
                with self.assertRaisesRegex(ValueError,"Prior explicit context"):s.save(dict(dossier_id="x",expected_head=a["row_hash"],request=bad))
                b=s.save(dict(dossier_id="x",expected_head=a["row_hash"],request=q))
                self.assertEqual(b["revision"],2);self.assertEqual(s.history(),[a,b])
                self.assertEqual(s.export(b["row_hash"],p/"row.json"),b)
            opts=dict(store_type=FullContextStore,format_id=FORMAT)
            backup(db,p/"backup.json",**opts);restore(p/"backup.json",p/"restored.db",**opts)
            with FullContextStore(p/"restored.db") as s:self.assertEqual(s.history(),[a,b])
            with self.assertRaises(ValueError):ConsolidatedStore(db)
            with self.assertRaises(ValueError):verify_archive(p/"backup.json")
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
