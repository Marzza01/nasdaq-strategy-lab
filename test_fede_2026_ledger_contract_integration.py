"""Run in the actual repository; explicitly skip in the standalone bundle."""
import importlib.util
import unittest
from datetime import timedelta
from test_fede_2026_session_budget_review import fixture, report, AM, prior_cov
from fede_2026_ledger_contract_adapter import review_with_contract

HAS_CONTRACT = importlib.util.find_spec('fede_2026_model_review_contract') is not None

@unittest.skipUnless(HAS_CONTRACT, 'Actual repository contract unavailable in standalone bundle')
class RepositoryContractTests(unittest.TestCase):
    def invoke(self, q, model='M1', coverage='complete_reconciled', omit_conditions=False):
        from fede_2026_model_review_contract import SHARED, SPECIFIC
        def ev(value):return {'value':value,'available_at':q['as_of'],'evidence_ref':'synthetic integration fixture'}
        conditions={} if omit_conditions else {model:{f:ev('confirmed') for f in SHARED+SPECIFIC[model]}}
        return review_with_contract(ledger_inputs=q,conditions=conditions,
            trigger_seconds=30 if model=='M3' else 60,trigger_coverage=ev(coverage))
    def test_all_three_models_synthetic(self):
        for model in ('M1','M2','M3'):
            with self.subTest(model=model):
                r=self.invoke(fixture(model=model),model)
                self.assertEqual(r['status'],'manual_case_review_ready')
                self.assertEqual(r['candidate_for_manual_review'],model)
                self.assertFalse(r['execution_authorized'])
    def test_asia_prior_daily_budget(self):
        q=fixture('ASIA_PM','one_daily');q['execution_reports']=[report(AM+timedelta(minutes=5))]
        r=self.invoke(q);self.assertIsNone(r['contract_review']);self.assertIn('applicable_budget_consumed_reported',r['blockers'])
    def test_asia_separate_session_budget(self):
        q=fixture('ASIA_PM');q['execution_reports']=[report(AM+timedelta(minutes=5))]
        r=self.invoke(q);self.assertEqual(r['status'],'manual_case_review_ready');self.assertFalse(r['execution_authorized'])
    def test_trigger_data_still_required(self):
        r=self.invoke(fixture(model='M3'),'M3','unavailable');self.assertIn('contract:trigger_data_not_reconciled',r['blockers']);self.assertIsNone(r['candidate_for_manual_review'])
    def test_conditions_still_required(self):
        q=fixture(mode='one_daily');q['prior_execution_coverage']=prior_cov(q)
        r=self.invoke(q,omit_conditions=True);self.assertIn('contract:review_condition_unresolved',r['blockers']);self.assertIsNone(r['candidate_for_manual_review'])

if __name__=='__main__':unittest.main()
