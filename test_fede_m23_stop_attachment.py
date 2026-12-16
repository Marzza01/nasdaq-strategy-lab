import unittest
from copy import deepcopy
from datetime import timedelta
from fede_m23_stop_attachment import project
from fede_stop_reference_review import digest
from test_fede_stop_reference_review import fixture, ORIGIN
from test_fede_m23_stop_native_binding import fixture as native_fixture


def case(model, side, cadence, v2=False):
    if v2:
        return native_fixture(side, cadence)
    q = fixture(side, cadence, 6)
    def raw(rows):
        return [dict(timestamp=b['timestamp'].isoformat(), **{k:b[k]/4 for k in ('open','high','low','close')}) for b in rows]
    # Half-minute decision: 6 completed minutes plus a trailing half.
    decision = ORIGIN+timedelta(seconds=390 if v2 else 360)
    minute = fixture(side,60,6)['bars']
    tape = []
    for b in minute:
        tape.extend([b,dict(b,timestamp=b['timestamp']+timedelta(seconds=30))])
    tape.append(dict(tape[-1],timestamp=ORIGIN+timedelta(seconds=360)))
    rows = tape if cadence==30 else minute
    anchor = rows[3] if cadence==30 else rows[1]
    plan = {'stop_bar':anchor['timestamp'].isoformat(),'stop_buffer_ticks':2,'entry_reference':q['entry_ticks']/4}
    if v2:plan['stop_cadence_seconds']=cadence
    request = dict(review=dict(bars=raw(minute),cut=decision.isoformat(),side=side),economic_plan=plan)
    if v2:
        request['review_version']=2
        request['review']['tape']=dict(provenance='synthetic_test',bars=raw(tape))
    e = dict(format=f'fede_august_{model.lower()}_economic/v{2 if v2 else 1}',plan_sha256=digest(plan),sequence_sha256='sequence',known_at=decision.isoformat(),entry_ticks=q['entry_ticks'],initial_stop_ticks=q['stop_ticks'],stop_reference=dict(bar=anchor['timestamp'].isoformat(),extreme_ticks=100,buffer_ticks=2),execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    if v2:
        e['completed_minute_cut']=(decision-timedelta(seconds=30)).isoformat()
        e['stop_reference']['cadence_seconds']=cadence
    e['economic_sha256']=digest(e)
    return dict(model=model,request=request,result=dict(sequence=dict(review_sha256='sequence'),economic=e))


class StopAttachmentTests(unittest.TestCase):
    def test_model_cadence_and_direction(self):
        for model,cadence,v2 in [('M2',60,False),('M3',60,False),('M3',60,True),('M3',30,True)]:
            for side in (-1,1):
                with self.subTest(model=model,cadence=cadence,v2=v2,side=side):
                    q=case(model,side,cadence,v2);before=deepcopy(q);r=project(**q)
                    self.assertEqual(q,before)
                    self.assertEqual(r['chronology']['risk_distance_ticks'],6)
                    self.assertEqual(r['chronology']['cadence_seconds'],cadence)
                    self.assertEqual(r['trailing_half_excluded_from_stop_observation'],v2 and cadence==60)
                    self.assertEqual(r['decision_cut']!=r['observation_cut'],v2 and cadence==60)
                    self.assertFalse(r['persisted_record_verified']);self.assertFalse(r['stop_fill_confirmed'])
                    self.assertEqual(r['attachment_sha256'],digest({k:v for k,v in r.items() if k!='attachment_sha256'}))
    def test_binding_and_geometry_rejections(self):
        q=case('M3',1,30,True)
        for key,value in [('economic_sha256','bad'),('plan_sha256','bad'),('known_at',ORIGIN.isoformat()),('format','foreign')]:
            p=deepcopy(q);e=p['result']['economic'];e[key]=value
            if key!='economic_sha256':e['economic_sha256']=digest({k:v for k,v in e.items() if k!='economic_sha256'})
            with self.subTest(key=key),self.assertRaises(ValueError):project(**p)
        p=deepcopy(q);p['request']['review']['tape']=None
        with self.assertRaisesRegex(ValueError,'native tape'):project(**p)
        p=deepcopy(q);e=p['result']['economic'];e['stop_reference']['extreme_ticks']=101;e['economic_sha256']=digest({k:v for k,v in e.items() if k!='economic_sha256'})
        with self.assertRaisesRegex(ValueError,'extreme mismatch'):project(**p)

if __name__=='__main__':unittest.main()
