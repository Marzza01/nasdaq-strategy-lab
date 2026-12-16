import unittest
from copy import deepcopy
from fede_m23_target_offset_review import review,digest,M2_TFS,M3_TFS


def seal(a):
    a['attachment_sha256']=digest({k:v for k,v in a.items() if k!='attachment_sha256'})
    return a


def fixture(model,side,offset,native=False):
    entry=400;near=entry+side*20;far=entry+side*25;tp=near+side*offset
    tfs=M2_TFS if model=='M2' else (('30',)+M3_TFS if native else M3_TFS)
    id_key='reference_id' if model=='M2' else 'zone_id'
    def path(target):
        views={}
        for tf in tfs:
            if tf==tfs[-1]:
                views[tf]=dict(complete_bars=2,inventory_available=False,zones=None);continue
            zones=[]
            for name,l,h in [('inner',2,6),('destination',20,25),('outer',27,31)]:
                lo,hi=sorted((entry+side*l,entry+side*h))
                a,b=sorted((entry,target));w=min(hi,b)-max(lo,a)
                if w>0:zones.append({id_key:name,'lower_ticks':lo,'upper_ticks':hi,'path_overlap_ticks':w,'declared_role':'destination' if name=='destination' else None})
            views[tf]=dict(complete_bars=4,inventory_available=True,zones=zones)
        return dict(anchor_ticks=entry,target_ticks=target,distance_ticks=side*(target-entry),status='geometry_only',timeframes=views)
    body=dict(format=f'fede_{model.lower()}_objective_path_attachment/v1',direction=side,request_sha256='request',economic_sha256='economic',cut='2026-08-20T13:50:00+00:00',execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    body['paths']=dict(entry_to_declared_tp=path(tp))
    if model=='M2':
        body.update(directional_offset_ticks=offset,final_reference_id='final',intermediate_reference_id='mid')
        body['paths']['entry_to_reference']=path(near)
    else:
        body.update(native_30s_available=native,observation_cadence_seconds=30 if native else 60,native_prefix_sha256='native' if native else None,native_provenance='synthetic' if native else None,partial_minute_used_for_formation=False,destination_id='destination',completed_minute_cut=body['cut'],trailing_half_used=False,trailing_half_independently_reconciled=None)
        body['paths'].update(entry_to_destination_near=path(near),entry_to_destination_far=path(far))
    return seal(body)


class OffsetTests(unittest.TestCase):
    def test_m2(self):
        for side in (-1,1):
            for offset in (-5,0,2,5,10):
                with self.subTest(side=side,offset=offset):
                    a=fixture('M2',side,offset);original=deepcopy(a);r=review(a);self.assertEqual(a,original)
                    c=r['comparisons']['final_reference'];self.assertEqual(c['directional_offset_ticks'],offset)
                    self.assertEqual(r['timeframe_unit'],'minutes');self.assertIsNone(r['native_30s_available'])
                    for tf,x in c['timeframes'].items():
                        if tf=='15':self.assertIsNone(x['added']);continue
                        self.assertEqual([z['reference_id'] for z in x['added']],[] if offset<=0 else ['destination'] if offset<=5 else ['destination','outer'])
                        self.assertEqual(x['unchanged'],['inner'])
                    self.assertFalse(r['trade_signal'])
    def test_m3(self):
        for side in (-1,1):
            for native in (False,True):
                for offset in (-5,0,2,5,10):
                    with self.subTest(side=side,native=native,offset=offset):
                        a=fixture('M3',side,offset,native);r=review(a);near,far=(r['comparisons'][k] for k in ('destination_near','destination_far'))
                        self.assertEqual((near['directional_offset_ticks'],far['directional_offset_ticks']),(offset,offset-5))
                        self.assertEqual(r['timeframe_unit'],'seconds');self.assertEqual(r['native_30s_available'],native)
                        self.assertEqual('30' in near['timeframes'],native)
                        for tf,x in far['timeframes'].items():
                            if tf=='3600':self.assertIsNone(x['removed']);continue
                            self.assertEqual([z['zone_id'] for z in x['removed']],['destination'] if offset<=0 else [])
                            self.assertEqual([z['delta_ticks'] for z in x['resized']],[-3] if offset==2 else [])
                            self.assertEqual([z['zone_id'] for z in x['added']],['outer'] if offset==10 else [])
                        self.assertFalse(r['execution_authorized']);self.assertEqual(r['review_sha256'],digest({k:v for k,v in r.items() if k!='review_sha256'}))
    def test_invalid(self):
        a=fixture('M3',1,2,True);a['direction']=-1
        with self.assertRaisesRegex(ValueError,'integrity'):review(a)
        for k,v in [('native_30s_available',False),('partial_minute_used_for_formation',True),('execution_authorized',True),('native_prefix_sha256',None)]:
            a=fixture('M3',1,2,True);a[k]=v
            with self.subTest(k=k),self.assertRaises(ValueError):review(seal(a))
        a=fixture('M3',1,2,True);a['paths']['entry_to_destination_far']['timeframes'].pop('30')
        with self.assertRaises(ValueError):review(seal(a))
        a=fixture('M3',1,2,True);a['paths']['entry_to_declared_tp']['timeframes']['30']['zones'].pop(0)
        with self.assertRaisesRegex(ValueError,'membership'):review(seal(a))
        a=fixture('M2',-1,2);a['directional_offset_ticks']=3
        with self.assertRaisesRegex(ValueError,'offset'):review(seal(a))

if __name__=='__main__':unittest.main()
