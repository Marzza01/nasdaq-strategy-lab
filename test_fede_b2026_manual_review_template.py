import unittest
import pandas as pd
from fede_b2026_manual_review_template import build_template, FIELDS

class ManualReviewTemplateTests(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame({'event_id':['a','b'],'chart_path':['a.svg','b.svg'],
            'status':['created','created'],'bar_count':[36,36],'manual_review_required':[True,True]})

    def test_template_preserves_chart_refs_and_leaves_labels_blank(self):
        result=build_template(self.fixture())
        self.assertEqual(result.event_id.tolist(),['a','b'])
        self.assertTrue((result[FIELDS]=='').all().all())
        self.assertEqual(result.chart_path.tolist(),['a.svg','b.svg'])

    def test_duplicate_event_ids_are_rejected(self):
        frame=self.fixture();frame.loc[1,'event_id']='a'
        with self.assertRaises(ValueError): build_template(frame)

    def test_missing_chart_reference_is_rejected(self):
        with self.assertRaises(ValueError): build_template(pd.DataFrame({'event_id':['a']}))

if __name__=='__main__': unittest.main()
