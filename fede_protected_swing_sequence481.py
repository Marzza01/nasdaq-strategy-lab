"""Section 481: join sweep, POI reaction and directional structure chronology."""
from collections import Counter
from pathlib import Path
import csv,json
import pandas as pd
from fede_protected_swing_pair_lifecycle479 import clock
from fede_protected_swing_range_context480 import OUT as PARENT
from fede_protected_swing_data_readiness477 import CANDIDATES,EXPECTED,RAW,RAW_HASHES,digest
from fede_b2026_poi_evidence import build_event,select_history,completed_candles
from fede_full_session_data import load_symbol
from fede_smt_pivot_audit import _confirmed_pivots
ROOT=Path(__file__).resolve().parent
R=ROOT/'reports'
CHRON=R/'fede_b2026_priority_chronology_audit_2026-11-30.csv'
POI=R/'fede_b2026_poi_contact_evidence_2026-12-03.csv'
SOURCE=R/'fede_structure_external_internal_primary_review_2026-12-04.json'
OUT=R/'fede_protected_swing_sequence_section481_2026-12-13.json'

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

def phase(t,freeze,penetration,reclaim,decision):
    if not t: return 'not_observed'
    t=clock(t)
    if t>decision: raise ValueError('future observation')
    if t<=freeze: return 'by_freeze'
    if t<=penetration: return 'penetration_bar'
    if t<=reclaim: return 'through_reclaim'
    return 'after_reclaim'

def order(a,b):
    if not a or not b: return 'unavailable'
    a,b=clock(a),clock(b)
    return 'before' if a<b else 'after' if a>b else 'same_completed_clock'

def local_candidates(session,tf,side,freeze,decision):
    """Last two strict width-one pivots on completed local bars; no causal label."""
    b=completed_candles(session,tf)
    step=pd.Timedelta(minutes=tf)
    pre=b.loc[b.index+step<=freeze]
    bars=[dict(t=t.to_pydatetime(),l=r.low,h=r.high) for t,r in pre.iterrows()]
    if len(bars)<3: return []
    lows,highs=_confirmed_pivots(bars,tf,1,1)
    rows=[]
    for p in (highs if side=='high' else lows)[-2:]:
        available=clock(p.available_at)
        observed=b.loc[(b.index>=available)&(b.index+step<=decision)]
        wick=observed.high.gt(p.price) if side=='high' else observed.low.lt(p.price)
        close=observed.close.gt(p.price) if side=='high' else observed.close.lt(p.price)
        def first(mask):
            ix=observed.index[mask]
            return (ix[0]+step).isoformat() if len(ix) else None
        rows.append(dict(timeframe=tf,width=1,pivot_et=clock(p.timestamp).isoformat(),available_et=available.isoformat(),
            first_wick=first(wick),first_close=first(close),inventory='local_current_session'))
    return rows

def build():
    parent=json.loads(PARENT.read_text(encoding='utf-8'))
    if parent['section']!=480 or parent['records']!=127 or parent['source_scope_assigned']!=0: raise ValueError('parent changed')
    if digest(CANDIDATES)!=EXPECTED['candidates'] or digest(RAW/'MNQ_1m_sample.csv')!=RAW_HASHES['MNQ']: raise ValueError('input changed')
    candidates=read(CANDIDATES); chron={r['event_id']:r for r in read(CHRON)}; poi=read(POI)
    source=json.loads(SOURCE.read_text(encoding='utf-8'))
    if not any(x['topic']=='Causal swing' for x in source['confirmed']): raise ValueError('source review missing')
    minute=load_symbol('MNQ')[0].set_index('timestamp_local')
    cases=[]
    for pc in parent['cases']:
        event=pc['event_id']; c=chron[event]; group=[r for r in candidates if r['event_id']==event]
        freeze=clock(group[0]['freeze_et']); pen=clock(c['penetration_available_at_et']); reclaim=clock(c['reclaim_available_at_et']); decision=clock(c['ifvg_available_at_et'])
        if not freeze==pen-pd.Timedelta(minutes=1) or not freeze<pen<=reclaim<decision: raise ValueError('clock mismatch')
        side='high' if c['candidate_trade_direction']=='long' else 'low'
        history,_=select_history(minute,c['trading_date'],decision)
        session=history[history.trading_date.astype(str)==c['trading_date']]
        zones=[r for r in poi if r['event_id']==event]
        # Reproduce existing POI evidence, including the zero-contact case.
        rebuilt,_=build_event(minute,c)
        def zone_key(r):
            return (int(r['poi_tf']),r['formed_et'],float(r['lower']),float(r['upper']),r['zone_direction'])
        def evidence_key(r):
            return (zone_key(r),str(r['direction_aligned']),str(r['formed_before_penetration_bar']),str(r['prior_far_edge_reached']),str(r['prior_tf_body_close_beyond']),r['first_contact_available_et'],r['first_later_directional_exit_close_et'],r['first_opposite_close_from_contact_et'])
        if sorted(map(evidence_key,zones))!=sorted(map(evidence_key,rebuilt)): raise ValueError('POI evidence changed')
        intact=[r for r in zones if r['direction_aligned']=='True' and r['formed_before_penetration_bar']=='True' and r['prior_far_edge_reached']=='False' and r['prior_tf_body_close_beyond']=='False']
        exits=[r for r in intact if r['first_later_directional_exit_close_et']]
        clean=[r for r in exits if not r['first_opposite_close_from_contact_et']]
        swings=[dict(timeframe=int(r['timeframe_minutes']),width=int(r['pivot_width_sensitivity']),pivot_et=r['pivot_et'],available_et=r['candidate_available_et'],
            first_wick=r['first_wick_available_at_et'] or None,first_close=r['first_close_available_at_et'] or None,inventory='HTF_parent') for r in group if r['candidate_side']==side]
        for tf in (1,5): swings.extend(local_candidates(session,tf,side,freeze,decision))
        contacts=[]
        for i,z in enumerate(clean,1):
            contact=z['first_contact_available_et']; exit=z['first_later_directional_exit_close_et']
            if not clock(z['formed_et'])<=freeze<clock(contact)<clock(exit)<=decision: raise ValueError('invalid POI timing')
            contacts.append(dict(id=i,timeframe=int(z['poi_tf']),formed_et=z['formed_et'],contact_et=contact,exit_et=exit,contact_phase=phase(contact,freeze,pen,reclaim,decision)))
        for s in swings:
            if not clock(s['pivot_et'])<clock(s['available_et'])<=freeze: raise ValueError('future swing')
            s['wick_phase']=phase(s['first_wick'],freeze,pen,reclaim,decision)
            s['close_phase']=phase(s['first_close'],freeze,pen,reclaim,decision)
            s['clean_poi_order']=[dict(poi_id=z['id'],wick_vs_contact=order(s['first_wick'],z['contact_et']),wick_vs_exit=order(s['first_wick'],z['exit_et']),
                close_vs_contact=order(s['first_close'],z['contact_et']),close_vs_exit=order(s['first_close'],z['exit_et'])) for z in contacts]
            s['source_causal_swing']=None
        cases.append(dict(event_id=event,direction=c['candidate_trade_direction'],freeze_et=freeze.isoformat(),penetration_et=pen.isoformat(),reclaim_et=reclaim.isoformat(),decision_et=decision.isoformat(),
            contacts=len(zones),preexisting_aligned_intact=len(intact),later_exit=len(exits),clean_exit=len(clean),clean_pois=contacts,
            directional_candidates=len(swings),new_wick=sum(s['wick_phase'] not in ('not_observed','by_freeze') for s in swings),
            new_close=sum(s['close_phase'] not in ('not_observed','by_freeze') for s in swings),
            close_after_clean_exit=sum(any(x['close_vs_exit']=='after' for x in s['clean_poi_order']) for s in swings),
            close_same_clean_exit=sum(any(x['close_vs_exit']=='same_completed_clock' for x in s['clean_poi_order']) for s in swings),
            swings=swings,source_adjudicated=False))
    keys=('contacts','preexisting_aligned_intact','later_exit','clean_exit','directional_candidates','new_wick','new_close','close_after_clean_exit','close_same_clean_exit')
    return dict(section=481,inputs={p.name:digest(p) for p in (PARENT,CANDIDATES,CHRON,POI,SOURCE)},cases=cases,
        summary={**{k:sum(c[k] for c in cases) for k in keys},'cases_with_clean_exit':sum(c['clean_exit']>0 for c in cases),
            'cases_with_new_close':sum(c['new_close']>0 for c in cases),'cases_with_close_after_clean_exit':sum(c['close_after_clean_exit']>0 for c in cases)},
        limitations=['Historical source describes causal swing and POI context, not a deterministic 2026 rule.',
        'Directional candidate means high for long or low for short; does not establish causal swing. Local 1m/5m last-two width-one pivots are technical sensitivity only.',
        'Clean POI means preexisting aligned FVG not previously far-edge reached or HTF invalidated, later directional exit and no opposite close through decision; not source-approved POI.',
        'Same completed-clock events cannot establish intrabar order; all counts overlap and no source selection or execution is implied.'],
        protected_swings_selected=0,source_causal_swings_selected=0,smt_adjudications=0,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists(): raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps({'summary':r['summary'],'cases':[{k:v for k,v in c.items() if k not in ('swings','clean_pois')} for c in r['cases']]},indent=2),flush=True)
