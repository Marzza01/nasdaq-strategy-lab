import unittest
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from fede_m23_stop_attachment import project
from fede_stop_reference_review import digest
from fede_2026_bound_context_review import digest as source_digest

T=datetime(2026,8,20,13,30,tzinfo=timezone.utc)
MIN=timedelta(minutes=1)
HALF=MIN/2


def fixture(side, cadence):
    vals=[(104,105,100,104),(104,105,100,103),(103,104,99,102),(102,104,98,103)]
    if side==-1:vals=[(200-o,200-l,200-h,200-c) for o,h,l,c in vals]
    def bar(t,v):return dict(timestamp=t.isoformat(),**dict(zip(('open','high','low','close'),(x/4 for x in v))))
    minute=[bar(T+i*MIN,v) for i,v in enumerate(vals)]
    tape=[bar(T+i*MIN+j*HALF,v) for i,v in enumerate(vals) for j in (0,1)]
    tape.append(bar(T+4*MIN,vals[-1]))
    cut=T+4*MIN+HALF;base=cut-HALF
    native=[{k:int(b[k]*4) for k in ('open','high','low','close')} for b in tape]
    h=source_digest(dict(origin=T.isoformat(),cut=cut.isoformat(),bars=native))
    seq=dict(format='fede_august_m3_sequence/v2',cut=cut.isoformat(),completed_minute_cut=base.isoformat(),
             trigger=dict(prefix_sha256=h,feed_id='synthetic',provenance='synthetic_test',minute_ohlc_reconciled=True,
                          reconciled_complete_minutes=4,trailing_half_independently_reconciled=False))
    seq['review_sha256']=source_digest(seq)
    plan=dict(stop_bar=T.isoformat(),stop_buffer_ticks=2,entry_reference=(100+side*4)/4,stop_cadence_seconds=cadence)
    request=dict(instrument='MNQ',feed_id='synthetic',review_version=2,review=dict(bars=minute,cut=cut.isoformat(),side=side,
                 tape=dict(feed_id='synthetic',provenance='synthetic_test',bars=tape)),economic_plan=plan)
    e=dict(format='fede_august_m3_economic/v2',plan_sha256=digest(plan),sequence_sha256=seq['review_sha256'],known_at=cut.isoformat(),
           completed_minute_cut=base.isoformat(),entry_ticks=100+side*4,initial_stop_ticks=100-side*2,
           stop_reference=dict(bar=T.isoformat(),extreme_ticks=100,buffer_ticks=2,cadence_seconds=cadence),
           trigger_prefix_sha256=h,trailing_half_independently_reconciled=False,stop_cadence_is_reviewer_choice=True,
           execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    e['economic_sha256']=digest(e)
    return dict(model='M3',request=request,result=dict(sequence=seq,economic=e))


def rehash(q):
    s=q['result']['sequence'];s['review_sha256']=source_digest({k:v for k,v in s.items() if k!='review_sha256'})
    e=q['result']['economic'];e['sequence_sha256']=s['review_sha256'];e['economic_sha256']=digest({k:v for k,v in e.items() if k!='economic_sha256'})


class NativeStopBindingTests(unittest.TestCase):
    def test_both_cadences_and_directions(self):
        for side in (-1,1):
            for cadence in (30,60):
                q=fixture(side,cadence);before=deepcopy(q);r=project(**q)
                self.assertEqual(q,before);n=r['native_decision_evidence']
                self.assertEqual(n['native_prefix_sha256'],q['result']['economic']['trigger_prefix_sha256'])
                self.assertEqual(n['reconciled_complete_minutes'],4)
                self.assertFalse(n['trailing_half_independently_reconciled'])
                self.assertEqual(r['chronology_selection_is_observation_boundary'],cadence==60)
                self.assertEqual(r['decision_cut']!=r['observation_cut'],cadence==60)
                self.assertFalse(r['stop_fill_confirmed'])
                self.assertEqual(r['attachment_sha256'],digest({k:v for k,v in r.items() if k!='attachment_sha256'}))
    def test_reject_native_prefix_mutations_even_with_minute_stop(self):
        for cadence in (30,60):
            q=fixture(1,cadence)
            for mut in (lambda x:x['request']['review']['tape']['bars'].pop(),
                        lambda x:x['request']['review']['tape']['bars'][-1].update(high=27),
                        lambda x:x['request']['review']['tape']['bars'][0].update(high=27),
                        lambda x:x['request']['review']['tape']['bars'][0].update(timestamp=(T+HALF).isoformat()),
                        lambda x:x['request']['review']['tape'].update(feed_id='other'),
                        lambda x:x['request']['review']['tape'].update(provenance='other'),
                        lambda x:x['request']['review'].update(tape=None)):
                p=deepcopy(q);mut(p)
                with self.subTest(cadence=cadence),self.assertRaises(ValueError):project(**p)
    def test_reject_rehashed_foreign_binding(self):
        for cadence in (30,60):
            q=fixture(-1,cadence)
            p=deepcopy(q);p["result"]["sequence"]["extra"]="altered"
            with self.assertRaisesRegex(ValueError,"sequence hash"):project(**p)
            for field,value in (('trigger_prefix_sha256','foreign'),('trailing_half_independently_reconciled',True),('stop_cadence_is_reviewer_choice',False)):
                p=deepcopy(q);p['result']['economic'][field]=value;rehash(p)
                with self.subTest(field=field,cadence=cadence),self.assertRaises(ValueError):project(**p)
            for field,value in (('prefix_sha256','foreign'),('reconciled_complete_minutes',5),('provenance','declared_observed_30s')):
                p=deepcopy(q);p['result']['sequence']['trigger'][field]=value;rehash(p)
                with self.subTest(field=field,cadence=cadence),self.assertRaises(ValueError):project(**p)

if __name__=='__main__':unittest.main()
