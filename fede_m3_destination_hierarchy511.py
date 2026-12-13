"""Section 511: bounded M3 destination hierarchy and frozen-zone approach.
Nearest edge is a comparison, not a source target selector.
"""
from pathlib import Path
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,MIN
from fede_2026_source_schedule import NY
from fede_2026_m3_destination_poi_review import inventory,TFS
from fede_m3_sequence419 import catalog
from fede_day17_19_execution_review import ticks
OUT=ROOT/'reports/fede_m3_destination_hierarchy_section511_2026-12-13.json'

def rank(zones,close,side):
    if type(side) is not int or side not in (-1,1):raise ValueError('Explicit direction required')
    rows=[]
    for z in zones:
        if not z['unreached_ahead']:continue
        lo,hi=ticks(z['lower']),ticks(z['upper'])
        near=lo if side==1 else hi
        far=hi if side==1 else lo
        d=side*(near-ticks(close))
        if not 0<d or lo>=hi:raise ValueError('Inconsistent unreached zone')
        rows.append(dict(id=z['id'],tf=z['tf'],direction=z['direction'],formed_at=z['formed_at'],
            near_distance_ticks=d,far_distance_ticks=side*(far-ticks(close)),width_ticks=hi-lo))
    for pool in (rows,[r for r in rows if r['direction']==-side]):
        key='all_rank' if pool is rows else 'opposing_rank'
        for r in pool:
            d=r['near_distance_ticks']
            r[key]=1+sum(x['near_distance_ticks']<d for x in pool)
            r[key+'_ties']=sum(x['near_distance_ticks']==d for x in pool)
    return sorted(rows,key=lambda r:(r['near_distance_ticks'],r['tf'],r['id']))

def approach(zone,bars,cut,side):
    """Track fixed zone, separately from subsequent changes of candidate inventory."""
    lo,hi=ticks(zone['lower']),ticks(zone['upper'])
    near,far=(lo,hi) if side==1 else (hi,lo)
    if type(side) is not int or side not in (-1,1) or not lo<hi:raise ValueError('Invalid zone')
    out=dict(first_near_threshold=None,first_overlap=None,first_near_edge_in_range=None,
        first_far_threshold=None,first_far_edge_in_range=None,first_full_zone_range=None,
        first_strict_close_beyond_far=None)
    for i,b in enumerate(bars):
        if b['timestamp']!=cut+i*MIN:raise ValueError('Contiguous post-cut bars required')
        o,h,l,c=(ticks(b[k]) for k in ('open','high','low','close'))
        if not l<=min(o,c)<=max(o,c)<=h:raise ValueError('Invalid OHLC')
        extreme=h if side==1 else l
        checks=(side*(extreme-near)>=0,l<=hi and h>=lo,l<=near<=h,side*(extreme-far)>=0,
                l<=far<=h,l<=lo and h>=hi,side*(c-far)>0)
        for k,v in zip(out,checks):
            if v and out[k] is None:out[k]=(b['timestamp']+MIN).isoformat()
    return out

def build():
    src=catalog()
    start=datetime(2026,8,19,18,tzinfo=NY);morning=datetime(2026,8,20,8,tzinfo=NY)
    cut=datetime(2026,8,20,9,55,tzinfo=NY)
    syms={};hashes={}
    for sym in ('NQ','MNQ'):
        p=DATA.with_name(sym+'_1m_sample.csv');h=sha256(p.read_bytes()).hexdigest();data=load(p)
        full=contiguous(data,start,965)
        if full is None:raise ValueError('Missing source-case minutes')
        short=contiguous(data,morning,125)
        if short is None or full[-125:]!=short:raise ValueError('Prefix mismatch')
        scopes={}
        for name,b in [('morning',short),('session',full)]:
            prefix=b[:-10];later=b[-10:]
            r,z=inventory(bars=prefix,decision=cut,direction=1)
            selected=next(x for x in z if x['tf']==3 and x['direction']==-1 and
                          datetime.fromisoformat(x['formed_at']).astimezone(NY)==datetime(2026,8,20,9,51,tzinfo=NY))
            ranked=rank(z,r[-1]['close'],1)
            chosen=next(x for x in ranked if x['id']==selected['id'])
            frozen=approach(selected,later,cut,1)
            # Crosscheck existing inventory lifecycle at cutoff, no use of later data for ranks.
            if not selected['unreached_ahead'] or any(selected['destination_approach'].values()):raise ValueError('Previously reached')
            scopes[name]=dict(prefix_minutes=len(prefix),candidate_count=len(ranked),
                opposing_candidate_count=sum(x['direction']==-1 for x in ranked),selected_comparator=chosen,
                ranked_candidates=ranked,post_cut_frozen_zone=frozen)
        if scopes['morning']['selected_comparator']!=scopes['session']['selected_comparator']:
            # The two scope ranks need not agree, but identity and geometry must.
            a,b=(scopes[k]['selected_comparator'] for k in ('morning','session'))
            for k in ('id','near_distance_ticks','far_distance_ticks','width_ticks'):
                if a[k]!=b[k]:raise ValueError('Selected geometry changed across prefixes')
        if scopes['morning']['post_cut_frozen_zone']!=scopes['session']['post_cut_frozen_zone']:raise ValueError('Frozen zone mismatch')
        if sha256(p.read_bytes()).hexdigest()!=h:raise ValueError('Input changed')
        hashes[sym]=h;syms[sym]=scopes
    return dict(section=511,case_date='2026-08-20',context_cut_ny='09:55',post_cut_end_ny='10:05',
        source_report_digests=src,input_hashes=hashes,timeframes=list(TFS),symbols=syms,
        scope='one exposed case, correlated archives; 115 vs 955 contiguous minutes',
        source_destination_selected=None,source_nearest_rule_certified=False,source_mitigation_rule_certified=False,
        source_target_selected=None,source_trigger_selected=None,native_august_30s_verified=False,
        limitations=['Rank by directional distance to near edge, with competition ranks for ties; not a source hierarchy.',
          'Finite hour-aligned prefixes only, not complete historical inventory. Opposing filter is an engineering comparator.',
          'Post-cut observations evaluated separately for frozen selected zone; no future data used for ranking.',
          'OHLC ranges do not authenticate individual trades or exact intrabar path. Threshold crossing without overlap is not observed contact.',
          'Earlier source visual reconciliation only; no new frame/audio review or source adjudication.'],
        source_model_certified=False,execution_authorized=False,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    result=build()
    with OUT.open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
    for sym,scopes in result['symbols'].items():
        for name,s in scopes.items():
            print(sym,name,s['candidate_count'],s['opposing_candidate_count'],s['selected_comparator'],s['post_cut_frozen_zone'],flush=True)
