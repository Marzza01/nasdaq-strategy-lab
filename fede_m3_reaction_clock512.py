"""Section 512: distinguish M3 reaction contact, exit and native close.
Descriptive minute/aggregate comparisons only; no 30s synthesis or source gate.
"""
from datetime import datetime
from hashlib import sha256
import json
from fede_m3_sequence419 import case,catalog
from fede_2026_m3_destination_poi_review import inventory
from fede_2026_asia_pm_candidates import ROOT,DATA,MIN,aggregate
from fede_day17_19_execution_review import ticks
from fede_structure_liquidity_poi_tool import clock
OUT=ROOT/'reports/fede_m3_reaction_clock_section512_2026-12-13.json'

def reaction(bars,cut,zone,side):
    cut=clock(cut);start=clock(bars[0]['timestamp'])
    tf=zone['tf'];formed=clock(datetime.fromisoformat(zone['formed_at']))
    if type(side) is not int or side not in (-1,1) or zone['direction']!=side or type(tf) is not int or tf<1:
        raise ValueError('Explicit matching zone required')
    if start+len(bars)*MIN!=cut or not start<=formed<=cut or (formed-start)%(tf*MIN):
        raise ValueError('Exact completed prefix and formation required')
    lo,hi=ticks(zone['lower']),ticks(zone['upper'])
    if lo>=hi:raise ValueError('Invalid zone')
    near,far=(hi,lo) if side==1 else (lo,hi)
    clean=[]
    for i,b in enumerate(bars):
        if clock(b['timestamp'])!=start+i*MIN:raise ValueError('Noncontiguous minute prefix')
        o,h,l,c=(ticks(b[k]) for k in ('open','high','low','close'))
        if not l<=min(o,c)<=max(o,c)<=h:raise ValueError('Invalid OHLC')
        clean.append(dict(timestamp=start+i*MIN,open=o,high=h,low=l,close=c))
    def scan(rows,step):
        r=dict(first_contact=None,first_far_threshold=None,first_far_wick=None,
          first_close_beyond_far=None,first_directional_close_at_or_after_contact=None,
          first_directional_close_strictly_after_contact=None,max_contact_penetration_ticks=None,
          first_contact_close_state=None)
        for b in rows:
            if b['timestamp']<formed:continue
            t=(b['timestamp']+step).isoformat()
            extreme=b['low' if side==1 else 'high'];contact=b['low']<=hi and b['high']>=lo
            directional=side*(b['close']-near)>0
            if contact:
                depth=max(0,side*(near-extreme))
                r['max_contact_penetration_ticks']=max(r['max_contact_penetration_ticks'] or 0,depth)
                if r['first_contact'] is None:
                    r['first_contact']=t
                    r['first_contact_close_state']='directional_outside' if directional else 'beyond_far' if side*(b['close']-far)<0 else 'inside_or_boundary'
            for k,v in [('first_far_threshold',side*(extreme-far)<=0),('first_far_wick',side*(extreme-far)<0),
                ('first_close_beyond_far',side*(b['close']-far)<0),
                ('first_directional_close_at_or_after_contact',r['first_contact'] is not None and directional),
                ('first_directional_close_strictly_after_contact',r['first_contact'] is not None and t>r['first_contact'] and directional)]:
                if v and r[k] is None:r[k]=t
        return r
    native=aggregate(clean[:len(clean)//tf*tf],tf) if len(clean)>=tf else []
    return dict(zone_id=zone['id'],tf=tf,formed_at=formed.isoformat(),cut=cut.isoformat(),width_ticks=hi-lo,
        minute=scan(clean,MIN),native=scan(native,tf*MIN),source_reaction_certified=False,
        same_bar_order_resolved=False)

def build():
    sources=catalog();results={};hashes={}
    for sym in ('NQ','MNQ'):
        q=case(sym);b=q['bars'];cut=q['cut'];_,zones=inventory(bars=b,decision=cut,direction=1)
        z=next(x for x in zones if x['id']==q['selection']['reaction_id'])
        selected=reaction(b,cut,z,1)
        if selected['minute']['first_contact']!=z['native_return_geometry']['first_overlap']:raise ValueError('Contact reconciliation')
        # Sweep reference explicitly from the existing case selection, not reselected after outcome.
        ref=next(x for x in b if x['timestamp']==q['selection']['liquidity_bar'])
        after=[x for x in b if x['timestamp']>ref['timestamp']]
        breach=next(x for x in after if x['low']<ref['low'])
        recovery=next(x for x in after if x['timestamp']>=breach['timestamp'] and x['close']>ref['low'])
        dates=lambda x:(x['timestamp']+MIN).isoformat()
        if dates(recovery)!=selected['minute']['first_contact']:raise ValueError('Case clock mismatch')
        # Explicitly distinguish alternative aligned zones, not a rank or source eligibility rule.
        others=[]
        for x in zones:
            if x['direction']!=1 or x['native_return_geometry']['first_overlap'] is None:continue
            r=reaction(b,cut,x,1)
            if r['minute']['first_contact']>=dates(breach):others.append(r)
        results[sym]=dict(selected=selected,reference_breach_available=dates(breach),
            reference_recovery_available=dates(recovery),aligned_first_contacts_at_or_after_breach=others,
            source_trigger=None,source_poi_selected=None)
        p=DATA.with_name(sym+'_1m_sample.csv');hashes[sym]=sha256(p.read_bytes()).hexdigest()
    return dict(section=512,source_report_digests=sources,input_hashes=hashes,results=results,
        limitations=['Minute and derived native 5m clocks, not original feed receipts or 30s trigger.',
            'First directional close is a comparator, not universal reaction eligibility. Same bar sequence is unresolved.',
            'Alternative contacts are limited to the original 115-minute inventory; no source POI rank.',
            'No new audiovisual inspection, source selection or independent validation case.'],
        source_model_certified=False,execution_authorized=False,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    with OUT.open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
    for s,v in r['results'].items():print(s,v['selected'],len(v['aligned_first_contacts_at_or_after_breach']),flush=True)
