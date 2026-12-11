import json,unittest
from fede_m1_offline_cohort_journal import select,reconcile,MANIFEST,SPEC,MODES,digest

class JournalCohortTests(unittest.TestCase):
    def test_frozen_chronological_selection(self):
        rows=json.loads(MANIFEST.read_text(encoding="utf-8"))["rows"]
        chosen=[r for _,r in select(rows)]
        self.assertEqual([(r["day"],r["session"]) for r in chosen],
            [("2026-10-06","NY_AM"),("2026-10-06","ASIA_PM"),("2026-10-07","NY_AM"),("2026-10-07","ASIA_PM")])
        self.assertEqual(chosen,[r for _,r in select(list(reversed(rows)))])
        with self.assertRaises(ValueError):select(rows+[rows[0]])
        with self.assertRaises(ValueError):select([])

    def test_reconcile_all_modes_and_cuts(self):
        body=dict(cut="2026-10-06T13:40:00+00:00",results={k:dict(status="x") for k in MODES})
        w=dict(status="complete",review_hashes=[dict(cut=body["cut"],results={k:digest(v) for k,v in body["results"].items()})])
        snapshot=dict(rows=[body],count=1)
        self.assertEqual(reconcile([w,dict(status="missing_history")],snapshot),1)
        with self.assertRaises(ValueError):reconcile([w],dict(rows=[],count=0))
        body["results"]["fixed"]["status"]="changed"
        with self.assertRaises(ValueError):reconcile([w],snapshot)
