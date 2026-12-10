import unittest,json
from fede_journal_source_parity_review import build,PUBLIC

class JournalSourceParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_manifest_exact(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
    def test_all_observed_properties_represented(self):
        self.assertEqual(len(self.r["property_rows"]),17)
        self.assertEqual(self.r["property_counts"],{"represented":15,"partial":2,"missing":0})
        self.assertEqual(sum(x["property"].startswith("after_picture_") for x in self.r["property_rows"]),5)
    def test_semantics_not_promoted(self):
        rows={x["property"]:x for x in self.r["property_rows"]}
        self.assertEqual(rows["RRR"]["status"],"partial")
        self.assertEqual(rows["schedule_time"]["status"],"partial")
        self.assertFalse(self.r["source_template_exact_parity"])
        self.assertEqual(self.r["causal_assertions_added"],0)
        self.assertFalse(self.r["execution_authorized"])
    def test_workflows_and_vendor_gaps(self):
        rows={x["workflow"]:x["status"] for x in self.r["workflow_rows"]}
        self.assertEqual(rows["calendar_view"],"missing")
        self.assertEqual(rows["recurring_error_review"],"partial")
        self.assertEqual(rows["result_consistency_review"],"partial")
        self.assertEqual(self.r["tradepath_counts"],{"represented":4,"partial":4,"missing":0})
        self.assertFalse(self.r["vendor_integration"])
