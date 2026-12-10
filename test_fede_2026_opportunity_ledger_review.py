import unittest
from datetime import date,datetime,timedelta,timezone
from fede_2026_opportunity_ledger_review import review,bounds

DAY=date(2026,8,20)
START=bounds(DAY,'NY_AM')[0]
def at(n):return START+timedelta(minutes=n)
def event(oid,m,state,n,known=None):return dict(opportunity_id=oid,model=m,state=state,event_at=at(n),known_at=at(n if known is None else known),evidence_ref='synthetic')
def cov(scope,n=20,start=0,known=None):return dict(scope=scope,start=at(start),end=at(n),known_at=at(n if known is None else known),evidence_ref='synthetic complete review')
def run(events=(),coverage=(),cut=20,suitable=True):
    return review(day=DAY,session='NY_AM',as_of=at(cut),events=list(events),coverage=list(coverage),day_suitability=None if suitable is None else dict(value=suitable,known_at=at(0),evidence_ref='synthetic'))
def allcov(n=20):return [cov(m,n) for m in ('M1','M2','M3','execution')]

class LedgerTests(unittest.TestCase):
    def test_empty_is_unknown(self):
        r=run();self.assertEqual(r['model_states'],dict.fromkeys(('M1','M2','M3'),'unresolved'));self.assertIsNone(r['trade_already_taken'])
    def test_explicit_no_entry(self):
        r=run(coverage=allcov());self.assertEqual(r['model_states'],dict.fromkeys(('M1','M2','M3'),'no_entry'));self.assertFalse(r['trade_already_taken']);self.assertFalse(r['execution_authorized'])
    def test_available_missed_not_loss(self):
        e=[event('a','M1','observed',1),event('a','M1','available',2),event('a','M1','missed',3),event('b','M3','observed',4),event('b','M3','available',5)]
        r=run(e,allcov());self.assertEqual(r['model_states'],{'M1':'missed','M2':'no_entry','M3':'available'});self.assertIn('missed_opportunity_eligibility_unresolved',r['blockers']);self.assertFalse(r['trade_already_taken']);self.assertIsNone(r['selected_model'])
    def test_taken_consumes_budget(self):
        e=[event('a','M1','observed',1),event('a','M1','available',2),event('a','M1','taken',3)]
        r=run(e);self.assertTrue(r['trade_already_taken']);self.assertIn('reported_session_budget_consumed',r['blockers']);self.assertFalse(r['source_execution_authenticated'])
    def test_late_evidence_no_backdating(self):
        e=[event('a','M1','observed',1),event('a','M1','available',2,25)]
        r=run(e,allcov());self.assertEqual(r['model_states']['M1'],'unresolved');self.assertEqual(r['retrospective_ids'],[])
        r=run(e,allcov(30),30);self.assertEqual(r['model_states']['M1'],'available');self.assertEqual(r['retrospective_ids'],['a']);self.assertIn('retrospective_event_evidence_present',r['blockers'])
    def test_future_content_does_not_change_snapshot(self):
        a=run(coverage=allcov());b=run([event('x','wrong','wrong',22,23)],allcov());self.assertEqual(a,b)
    def test_partial_coverage(self):
        r=run(coverage=[cov('M1',start=1),cov('M2',n=19),cov('M3',known=21),cov('execution',n=19)]);self.assertEqual(r['covered_scopes'],[]);self.assertIsNone(r['trade_already_taken'])
    def test_rejection_not_missed(self):
        e=[event('a','M1','observed',1),event('a','M1','rejected',2)];self.assertEqual(run(e,allcov())['model_states']['M1'],'no_entry')
    def test_simultaneous_not_selected(self):
        e=[event(oid,m,state,n) for oid,m in [('a','M1'),('b','M2')] for state,n in [('observed',1),('available',2)]];r=run(e,allcov());self.assertIn('simultaneous_availability_requires_adjudication',r['blockers']);self.assertIsNone(r['selected_model'])
    def test_invalid_transitions(self):
        for e in ([event('a','M1','taken',1)], [event('a','M1','observed',1),event('a','M2','available',2)], [event('a','M1','observed',1),event('a','M1','available',1)], [event('a','M1','observed',1),event('a','M1','available',2),event('a','M1','missed',3),event('a','M1','taken',4)]):
            with self.assertRaises(ValueError):run(e,allcov())
    def test_mixed_missed_and_available(self):
        e=[event('a','M1','observed',1),event('a','M1','available',2),event('a','M1','missed',3),event('b','M1','observed',4),event('b','M1','available',5)];r=run(e,allcov());self.assertIn('M1_earlier_missed_alongside_available',r['blockers'])
    def test_multiple_taken(self):
        e=[event(oid,m,state,n) for oid,m in [('a','M1'),('b','M2')] for state,n in [('observed',1),('available',2),('taken',3)]];self.assertIn('multiple_reported_executions_in_session',run(e)['blockers'])
    def test_day_and_window(self):
        self.assertIn('unsuitable_day_reported',run(suitable=False)['blockers']);self.assertIn('day_suitability_unresolved',run(suitable=None)['blockers']);self.assertIn('outside_half_open_operating_window',run(cut=90)['blockers'])
        with self.assertRaises(ValueError):run(cut=91)
        a,b=bounds(DAY,'ASIA_PM');self.assertEqual((b-a).total_seconds(),5400);self.assertEqual(a.astimezone(timezone.utc).day,21)
    def test_invalidated_after_available_is_not_no_entry(self):
        e=[event('a','M1','observed',1),event('a','M1','available',2),event('a','M1','invalidated',3)]
        r=run(e,allcov());self.assertEqual(r['model_states']['M1'],'unresolved');self.assertEqual([v['state'] for v in r['event_history_by_id']['a']],['observed','available','invalidated'])
        with self.assertRaises(ValueError):run(e[:2]+[event('a','M1','rejected',3)],allcov())
    def test_multiple_same_model(self):
        e=[event(oid,'M1',state,n) for oid in ('a','b') for state,n in [('observed',1),('available',2)]]
        self.assertIn('M1_multiple_available_opportunities',run(e,allcov())['blockers'])
    def test_invalid_coverage(self):
        with self.assertRaises(ValueError):run(coverage=[cov('M1',n=20,known=19)])
        with self.assertRaises(ValueError):run([event('a','M1','observed',-1)])

    def test_coverage_provenance_and_permutation(self):
        a=allcov()+[dict(cov('M1'),evidence_ref='another reviewer'),cov('M2',n=19)]
        r=run(coverage=a);self.assertEqual(r,run(coverage=list(reversed(a))))
        self.assertEqual(len(r['coverage_assertions']),6)
        partial=[x for x in r['coverage_assertions'] if not x['complete_through_cutoff']]
        self.assertEqual(partial,[dict(scope='M2',start=at(0).isoformat(),end=at(19).isoformat(),known_at=at(19).isoformat(),evidence_ref='synthetic complete review',complete_through_cutoff=False)])
        self.assertEqual(r['day_suitability_evidence'],dict(value=True,known_at=at(0).isoformat(),evidence_ref='synthetic'))
    def test_unseen_coverage_and_suitability_provenance(self):
        r=run(coverage=allcov(),suitable=None)
        q=review(day=DAY,session='NY_AM',as_of=at(20),events=[],coverage=allcov()+[cov('M1',known=21)],day_suitability=dict(value=True,known_at=at(21),evidence_ref='future'))
        self.assertEqual(r,q);self.assertIsNone(q['day_suitability_evidence'])

if __name__=='__main__':unittest.main()
