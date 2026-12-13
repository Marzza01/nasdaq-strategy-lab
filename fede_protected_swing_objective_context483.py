"""Section 483: causal objective-contact and HTF context bridge, not SMT expiry adjudication."""
from pathlib import Path
import json
import pandas as pd
from fede_protected_swing_endpoint482 import OUT as ENDPOINT
from fede_protected_swing_sequence481 import OUT as SEQUENCE, clock
from fede_protected_swing_pair_lifecycle479 import OUT as PAIRS
from fede_protected_swing_data_readiness477 import RAW, RAW_HASHES, digest
from fede_full_session_data import load_symbol
from fede_b2026_poi_evidence import select_history, completed_candles
ROOT=Path(__file__).resolve().parent
R=ROOT/'reports'
HIER=R/'fede_b2026_liquidity_hierarchy_inventory_2026-12-08.json'
PROTOCOL=R/'fede_protected_swing_source_protocol_2026-12-04.json'
BIAS=R/'fede_daily_bias_htf_context_review_2026-12-04.json'
OUT=R/'fede_protected_swing_objective_context_section483_2026-12-13.json'

def geometry(bars,tf,cutoff):
    step=pd.Timedelta(minutes=tf)
    past=bars.loc[bars.index+step<=clock(cutoff)]
    if len(past)<2: return {'state':'insufficient','last_completed_et':None}
    a,b=past.iloc[-2],past.iloc[-1]
    h='higher' if b.high>a.high else 'lower' if b.high<a.high else 'equal'
    l='higher' if b.low>a.low else 'lower' if b.low<a.low else 'equal'
    return dict(state='both_higher' if h==l=='higher' else 'both_lower' if h==l=='lower' else 'mixed_or_equal',
        high_relation=h,low_relation=l,last_completed_et=(past.index[-1]+step).isoformat(),
        close_vs_prior_range='above' if b.close>a.high else 'below' if b.close<a.low else 'inside_or_boundary')

def contact(bars,level,side,start,decision):
    start,decision=clock(start),clock(decision)
    if side not in ('low','high') or start>decision: raise ValueError('invalid contact parameters')
    step=pd.Timedelta(minutes=1)
    prefix=bars.loc[(bars.index>=start)&(bars.index<decision)]
    if not prefix.index.equals(pd.date_range(start,decision,freq='min',inclusive='left')):
        raise ValueError('incomplete observed interval')
    hit=prefix.low.le(level) if side=='low' else prefix.high.ge(level)
    ix=prefix.index[hit]
    return (ix[0]+step).isoformat() if len(ix) else None

def build():
    ep=json.loads(ENDPOINT.read_text(encoding='utf-8'))
    seq=json.loads(SEQUENCE.read_text(encoding='utf-8'))
    pairs=json.loads(PAIRS.read_text(encoding='utf-8'))
    hier=json.loads(HIER.read_text(encoding='utf-8'))
    protocol=json.loads(PROTOCOL.read_text(encoding='utf-8'))
    bias=json.loads(BIAS.read_text(encoding='utf-8'))
    if ep['section']!=482 or len(ep['cases'])!=2 or ep['parent_sha256']!=digest(SEQUENCE): raise ValueError('endpoint lineage changed')
    if not protocol['smt_confluence']['does_not_define_protected_swing_expiry'] or not bias['definitive_2026']['explicit_trend_hierarchy']: raise ValueError('source boundary changed')
    if digest(RAW/'MNQ_1m_sample.csv')!=RAW_HASHES['MNQ']: raise ValueError('source changed')
    minute=load_symbol('MNQ')[0].set_index('timestamp_local')
    cases=[]
    for e in ep['cases']:
        event=e['event_id']
        c=next(x for x in seq['cases'] if x['event_id']==event)
        h=next(x for x in hier['events'] if x['event_id']==event)
        if h['decision_et']!=c['decision_et'] or h['selected_target'] is not None or h['direction']!=c['direction']: raise ValueError('objective mismatch')
        freeze,decision=clock(c['freeze_et']),clock(c['decision_et'])
        history,_=select_history(minute,event[:10],decision)
        session=history[history.trading_date.astype(str)==event[:10]]
        if float(session.close.iloc[-1])!=h['decision_close']: raise ValueError('decision close mismatch')
        side='low' if c['direction']=='short' else 'high'
        stages={stage:{str(tf):geometry(completed_candles(history,tf),tf,cut) for tf in (15,60,240)}
            for stage,cut in [('freeze',freeze),('decision',decision)]}
        targets=[]
        for i,p in enumerate(h['directional_point_candidates'],1):
            prior=[r for r in p['references'] if r['kind']=='prior_period_level']
            pivots=[r for r in p['references'] if r['kind']=='htf_pivot_candidate']
            # Session contact is descriptive: a pivot may not yet have been confirmed then.
            seen=contact(session,p['price'],side,session.index[0],decision)
            after=contact(session,p['price'],side,freeze,decision)
            confirmed=[]
            for r in pivots:
                available=clock(r['available_et'])
                if available>decision: raise ValueError('future pivot')
                start=max(available,session.index[0])
                confirmed.append(dict(tf=r['tf_minutes'],width=r['pivot_width'],available_et=available.isoformat(),
                    first_contact_in_session_after_confirmation=contact(session,p['price'],side,start,decision)))
            for r in prior:
                if bool(seen)!=r['touched_in_observed_session']: raise ValueError('prior level contact mismatch')
            targets.append(dict(id=i,prior_period_names=[r['label'] for r in prior],htf_references=confirmed,
                existing_proxy=any(r['label']==h['existing_proxy'] for r in prior),before_proxy=p['strictly_before_proxy'],
                first_session_contact=seen,first_contact_from_freeze=after,source_selected=False))
        active=[]
        for r in pairs['rows']:
            if r['event_id']!=event: continue
            for p in r['alternatives']:
                if p['wick']['one_sided_at_decision']:
                    active.append(dict(timeframe=r['timeframe'],width=r['width'],side=r['side'],mnq_pivot_et=r['mnq_pivot_et'],
                        first_wick_et=p['wick']['first_observed'],state=p['wick']['at_decision']))
        cases.append(dict(event_id=event,htf_geometry=stages,objective_candidates=targets,
            daily_fvg_path_overlap=h['summary']['daily_fvgs_overlapping_proxy_path'],
            persistent_wick_records=active,source_htf_direction=None,source_objective=None,source_smt_expired=None,
            source_protected_swing=None,source_stop_reference=None))
    return dict(section=483,inputs={p.name:digest(p) for p in (ENDPOINT,SEQUENCE,PAIRS,HIER,PROTOCOL,BIAS)},cases=cases,
        summary=dict(cases=len(cases),objective_points=sum(len(c['objective_candidates']) for c in cases),
            points_touched_in_session=sum(bool(t['first_session_contact']) for c in cases for t in c['objective_candidates']),
            points_touched_from_freeze=sum(bool(t['first_contact_from_freeze']) for c in cases for t in c['objective_candidates']),
            proxy_touched=sum(t['existing_proxy'] and bool(t['first_session_contact']) for c in cases for t in c['objective_candidates']),
            persistent_wick_records=sum(len(c['persistent_wick_records']) for c in cases)),
        limitations=['Last-two completed-bar geometry is not a trend or Daily Bias selector; historical bias rule not promoted to 2026.',
            'MNQ objective contacts use inclusive extremes of completed 1m bars and observed session only; no NQ/ES source objective mapping.',
            'Session touches can precede pivot confirmation; separate after-confirmation fields prevent future reference use.',
            'Historical Day26 expiry requires intended objective; no objective selected, no expiry inferred from either contact or convergence.',
            'No protected swing, stop, source bias or trade adjudication.'],
        source_adjudications=0,trade_signals=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists(): raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(r,indent=2),flush=True)
