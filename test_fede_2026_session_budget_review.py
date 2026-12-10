import unittest
from datetime import date, datetime, timedelta, time
from fede_2026_opportunity_ledger_review import bounds, NY, clock
from fede_2026_session_budget_review import review_budget
from fede_2026_ledger_contract_adapter import review_with_contract

DAY=date(2026,8,20)
AM=bounds(DAY,'NY_AM')[0]
PM=bounds(DAY,'ASIA_PM')[0]
MIDNIGHT=clock(datetime.combine(DAY,time(0),NY))

def claim(value,when):
    return {'value':value,'known_at':when,'evidence_ref':'synthetic reviewer'}
def fixture(session='NY_AM',mode='one_each_session',model='M1'):
    start,end=bounds(DAY,session);cut=start+timedelta(minutes=20)
    return dict(day=DAY,session=session,as_of=cut,events=[
        dict(opportunity_id='a',model=model,state=state,event_at=start+timedelta(minutes=n),known_at=start+timedelta(minutes=n),evidence_ref='synthetic')
        for state,n in [('observed',1),('available',2)]],
        coverage=[dict(scope=m,start=start,end=cut,known_at=cut,evidence_ref='synthetic') for m in ('M1','M2','M3','execution')],
        day_suitability=claim(True,start),budget_plan=claim(mode,start),execution_reports=[],prior_execution_coverage=None)
def report(when,oid=None,tid='r',known=None):
    return dict(trade_id=tid,opportunity_id=oid,event_at=when,known_at=when if known is None else known,evidence_ref='synthetic')
def prior_cov(q):
    return dict(start=MIDNIGHT,end=bounds(DAY,q['session'])[0],known_at=bounds(DAY,q['session'])[0],evidence_ref='synthetic full coverage')
def taken(q,n=3):
    start=bounds(DAY,q['session'])[0];when=start+timedelta(minutes=n)
    q['events'].append(dict(opportunity_id='a',model=q['events'][0]['model'],state='taken',event_at=when,known_at=when,evidence_ref='synthetic'))
    return when

def fake_ready(**kwargs):
    assert set(kwargs)=={'decision','opportunities','trade_taken','day_suitable','conditions','trigger_seconds','coverage','same_clock_selection'}
    assert kwargs['trade_taken']['value'] is False
    assert kwargs['day_suitable']['value'] is True
    assert all(v['available_at']==kwargs['decision'] and v['evidence_ref'].startswith('derived_reviewer_snapshot_sha256:') for v in kwargs['opportunities'].values())
    chosen=next(m for m,v in kwargs['opportunities'].items() if v['value']=='available')
    return dict(status='manual_case_review_ready',candidate_for_review=chosen,blockers=[],execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)

def adapter(q,contract=fake_ready,trigger_coverage=None):
    return review_with_contract(ledger_inputs=q,conditions={},trigger_seconds=30,trigger_coverage=trigger_coverage,contract=contract)

class BudgetTests(unittest.TestCase):
    def test_session_mode_requires_no_daily_claim(self):
        r=review_budget(**fixture());self.assertEqual(r['blockers'],[]);self.assertEqual(r['applicable_budget_status'],'not_consumed_reported');self.assertIsNone(r['day_trade_taken'])
        self.assertFalse(r['cross_session_budget_authenticated'])
    def test_daily_mode_incomplete_history(self):
        q=fixture(mode='one_daily');r=review_budget(**q);self.assertEqual(r['applicable_budget_status'],'unresolved');self.assertIn('prior_daily_execution_history_incomplete',r['blockers'])
        q['prior_execution_coverage']=prior_cov(q);r=review_budget(**q);self.assertEqual(r['blockers'],[]);self.assertFalse(r['day_trade_taken'])
    def test_daily_prior_trade_consumes_budget(self):
        q=fixture('ASIA_PM','one_daily');q['execution_reports']=[report(AM+timedelta(minutes=5))]
        r=review_budget(**q);self.assertFalse(r['session_trade_taken']);self.assertTrue(r['earlier_day_trade_taken']);self.assertEqual(r['applicable_budget_status'],'consumed_reported');self.assertIn('applicable_budget_consumed_reported',r['blockers'])
    def test_two_session_plan_prior_am_trade(self):
        q=fixture('ASIA_PM');q['execution_reports']=[report(AM+timedelta(minutes=5))];r=review_budget(**q)
        self.assertEqual(r['applicable_budget_status'],'not_consumed_reported');self.assertTrue(r['day_trade_taken']);self.assertEqual(r['blockers'],[])
    def test_unclassified_current_execution(self):
        q=fixture();q['coverage']=[c for c in q['coverage'] if c['scope']!='execution'];q['execution_reports']=[report(AM+timedelta(minutes=5))]
        r=review_budget(**q);self.assertTrue(r['session_trade_taken']);self.assertIsNone(r['ledger']['trade_already_taken']);self.assertIn('current_execution_without_model_identity',r['blockers']);self.assertNotIn('execution_history_incomplete',r['blockers']);self.assertIsNone(r['unique_actual_trade_count'])
    def test_matching_taken_not_double_counted(self):
        q=fixture();when=taken(q);q['execution_reports']=[report(when,'a')];r=review_budget(**q)
        self.assertEqual(r['matched_current_report_ids'],['r']);self.assertEqual(r['reported_opportunity_taken_ids'],['a']);self.assertIsNone(r['unique_actual_trade_count']);self.assertNotIn('cross_record_trade_identity_unresolved',r['blockers'])
    def test_unmatched_taken_not_silently_merged(self):
        q=fixture();when=taken(q);q['execution_reports']=[report(when,'unknown')];r=review_budget(**q)
        self.assertIn('execution_report_without_matching_taken_event',r['blockers']);self.assertIn('cross_record_trade_identity_unresolved',r['blockers']);self.assertTrue(r['session_trade_taken'])
    def test_unmatched_clock_is_unresolved(self):
        q=fixture();when=taken(q);q['execution_reports']=[report(when+timedelta(seconds=1),'a')];r=review_budget(**q);self.assertEqual(r['inconsistent_current_report_ids'],['r'])
    def test_duplicate_id_and_multiple_reports(self):
        q=fixture();when=taken(q);q['execution_reports']=[report(when,'a'),report(when,'a')]
        with self.assertRaisesRegex(ValueError,'Duplicate'):review_budget(**q)
        q['execution_reports'][1]['trade_id']='r2';r=review_budget(**q);self.assertIn('multiple_reports_linked_to_same_opportunity',r['blockers']);self.assertIn('multiple_current_trade_level_reports',r['blockers']);self.assertIsNone(r['unique_actual_trade_count'])
    def test_multiple_prior_reports(self):
        q=fixture('ASIA_PM');q['execution_reports']=[report(AM+timedelta(minutes=2)),report(AM+timedelta(minutes=3),tid='r2')];self.assertIn('multiple_prior_trade_level_reports',review_budget(**q)['blockers'])
    def test_late_and_future_reports(self):
        q=fixture();base=review_budget(**q);q['execution_reports']=[report(AM+timedelta(minutes=5),known=AM+timedelta(minutes=21))];self.assertEqual(base,review_budget(**q))
        q['execution_reports'][0]['known_at']=q['as_of'];r=review_budget(**q);self.assertTrue(r['session_trade_taken']);self.assertIn('retrospective_execution_evidence_present',r['blockers'])
    def test_plan_timing_and_unknown(self):
        q=fixture();q['budget_plan']['known_at']=q['as_of']+timedelta(seconds=1);self.assertIn('budget_plan_unresolved',review_budget(**q)['blockers'])
        q['budget_plan']['known_at']=q['as_of'];self.assertIn('budget_plan_not_known_at_session_start',review_budget(**q)['blockers'])
    def test_outside_window_and_day(self):
        q=fixture();q['execution_reports']=[report(AM-timedelta(minutes=1))];self.assertIn('reported_execution_outside_source_windows',review_budget(**q)['blockers'])
        q['execution_reports']=[report(MIDNIGHT-timedelta(seconds=1))]
        with self.assertRaisesRegex(ValueError,'outside NY civil day'):review_budget(**q)
    def test_prior_coverage_and_clock(self):
        q=fixture(mode='one_daily');q['prior_execution_coverage']=prior_cov(q);q['prior_execution_coverage']['start']+=timedelta(minutes=1);self.assertIn('prior_daily_execution_history_incomplete',review_budget(**q)['blockers'])
        q['prior_execution_coverage']['known_at']=AM-timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,'chronology'):review_budget(**q)
    def test_session_end_report(self):
        q=fixture();q['as_of']=bounds(DAY,'NY_AM')[1];q['execution_reports']=[report(q['as_of'])];r=review_budget(**q);self.assertIn('reported_execution_outside_source_windows',r['blockers']);self.assertIn('outside_half_open_operating_window',r['blockers'])

class AdapterTests(unittest.TestCase):
    def test_mapping_and_separate_trigger_coverage(self):
        q=fixture(model='M3');data=claim('complete_unreconciled',q['as_of'])
        def check(**kwargs):
            self.assertIs(kwargs['coverage'],data);self.assertEqual(kwargs['trigger_seconds'],30)
            self.assertEqual(kwargs['opportunities']['M3']['value'],'available')
            return dict(fake_ready(**kwargs),status='abstain_or_review',blockers=['trigger_data_not_reconciled'])
        r=adapter(q,check,data);self.assertIsNone(r['candidate_for_manual_review']);self.assertIn('contract:trigger_data_not_reconciled',r['blockers']);self.assertFalse(r['execution_authorized'])
    def test_existing_blocker_prevents_contract_invocation(self):
        q=fixture(mode='one_daily')
        def forbidden(**kwargs):self.fail('Contract called with unresolved budget')
        r=adapter(q,forbidden);self.assertIsNone(r['contract_review']);self.assertIn('prior_daily_execution_history_incomplete',r['blockers'])
        q=fixture();q['execution_reports']=[report(AM+timedelta(minutes=5))];r=adapter(q,forbidden);self.assertIn('applicable_budget_consumed_reported',r['blockers'])
    def test_missing_data_blocker_preserved(self):
        def blocked(**kwargs):return dict(fake_ready(**kwargs),status='abstain_or_review',blockers=['trigger_data_not_reconciled'])
        r=adapter(fixture(),blocked);self.assertIn('contract:trigger_data_not_reconciled',r['blockers']);self.assertIsNone(r['candidate_for_manual_review'])
    def test_contract_not_authorized(self):
        def unsafe(**kwargs):return dict(fake_ready(**kwargs),execution_authorized=True)
        with self.assertRaisesRegex(ValueError,'prohibit'):adapter(fixture(),unsafe)
    def test_conflicting_candidate_blocked(self):
        def conflict(**kwargs):return dict(fake_ready(**kwargs),candidate_for_review='M2')
        r=adapter(fixture(),conflict);self.assertIn('contract_candidate_conflicts_with_ledger',r['blockers']);self.assertIsNone(r['candidate_for_manual_review'])
    def test_simultaneous_and_missed_stay_blocked(self):
        q=fixture();q['events']+=[dict(x,opportunity_id='b',model='M2') for x in q['events']];r=adapter(q);self.assertIn('simultaneous_availability_requires_adjudication',r['blockers']);self.assertIsNone(r['contract_review'])
        q=fixture();q['events'].append(dict(q['events'][-1],state='missed',event_at=AM+timedelta(minutes=3),known_at=AM+timedelta(minutes=3)));r=adapter(q);self.assertIn('missed_opportunity_eligibility_unresolved',r['blockers'])

    def test_digest_binds_coverage_and_suitability_evidence(self):
        q=fixture();refs=[]
        def capture(**kw):
            refs.append(kw['trade_taken']['evidence_ref']);return fake_ready(**kw)
        adapter(q,capture)
        q['coverage'].reverse();adapter(q,capture)
        self.assertEqual(refs[-1],refs[-2])
        q['day_suitability']['evidence_ref']='different evidence';adapter(q,capture)
        self.assertNotEqual(refs[-1],refs[-2])
        q['day_suitability']['known_at']+=timedelta(minutes=1);adapter(q,capture)
        self.assertNotEqual(refs[-1],refs[-2])
        q['coverage'][0]['evidence_ref']='different coverage';adapter(q,capture)
        self.assertNotEqual(refs[-1],refs[-2])

if __name__=='__main__':unittest.main()
