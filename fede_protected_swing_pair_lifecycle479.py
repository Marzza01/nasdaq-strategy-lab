"""Section 479: bounded asynchronous pairing sensitivity and divergence lifecycle."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import pandas as pd
from fede_protected_swing_pair_geometry478 import OUT as PARENT, exact_pivot, comparison, SYMBOLS
from fede_protected_swing_data_readiness477 import RAW, RAW_HASHES, digest
from fede_b2026_poi_evidence import select_history, completed_candles
from fede_full_session_data import load_symbol
from fede_causal_swing_break_audit import audit_swing_break
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_protected_swing_pair_lifecycle_section479_2026-12-13.json'

def clock(v):
    if v is None: return None
    t=pd.Timestamp(v)
    if t.tzinfo is None: raise ValueError('naive clock')
    return t.tz_convert('America/New_York')

def lifecycle(nq,es,joint,freeze,decision):
    """First-breach state, not recurring SMT or source expiry."""
    n,e=clock(nq),clock(es)
    joint,freeze,decision=map(clock,(joint,freeze,decision))
    if not joint<=freeze<=decision or any(t>decision for t in (n,e) if t is not None):
        raise ValueError('invalid lifecycle chronology')
    def state(cut):
        x,y=n is not None and n<=cut,e is not None and e<=cut
        return 'both' if x and y else 'NQ_only' if x else 'ES_only' if y else 'neither'
    times=[t for t in (n,e) if t is not None]
    if not times: first=resolved=None
    else:
        first=min(times); resolved=max(times) if len(times)==2 else None
    return dict(at_joint_confirmation=state(joint),at_freeze=state(freeze),at_decision=state(decision),
        first_observed=first.isoformat() if first is not None else None,
        both_observed_at=resolved.isoformat() if resolved is not None else None,
        first_predates_joint=bool(first is not None and first<joint),
        first_after_freeze=bool(first is not None and first>freeze),
        one_sided_at_decision=state(decision) in ('NQ_only','ES_only'),
        transient_after_joint=bool(first is not None and resolved is not None and first<resolved and resolved>joint),
        same_completed_clock=bool(first is not None and resolved==first))

def audit_pair(bars,tf,side,nq,es,freeze,decision):
    joint=max(clock(nq['available_et']),clock(es['available_et']))
    observations={}
    for sym,p in [('NQ',nq),('ES',es)]:
        a=audit_swing_break(bars[sym,tf],p,side,tf,decision.isoformat())
        observations[sym]={k:(a[f'first_strict_{k}'] or {}).get('available_at_bar_close_et') for k in ('wick_breach','close_beyond')}
    return dict(nq_pivot_et=nq['pivot_et'],es_pivot_et=es['pivot_et'],joint_available_et=joint.isoformat(),
      wick=lifecycle(observations['NQ']['wick_breach'],observations['ES']['wick_breach'],joint,freeze,decision),
      close=lifecycle(observations['NQ']['close_beyond'],observations['ES']['close_beyond'],joint,freeze,decision))

def options(bars,tf,width,side,anchor,freeze):
    step=pd.Timedelta(minutes=tf)
    out=[]
    for offset in (-1,0,1):
        _,p=exact_pivot(bars,tf,width,side,anchor+offset*step,freeze)
        if p is not None: out.append((offset,p))
    return out

def build():
    parent=json.loads(PARENT.read_text(encoding='utf-8'))
    if parent['section']!=478 or parent['records']!=127 or parent['paired']!=77: raise ValueError('parent changed')
    for s in SYMBOLS:
        if digest(RAW/f'{s}_1m_sample.csv')!=RAW_HASHES[s]: raise ValueError('raw source changed')
    data={s:load_symbol(s)[0].set_index('timestamp_local') for s in SYMBOLS}
    rows=[]; cases=[]
    for case in parent['cases']:
        event=case['event_id']; group=[r for r in parent['rows'] if r['event_id']==event]
        first=group[0]; freeze=clock(first['freeze_et']); decision=clock(first['decision_et'])
        date=event.split('|')[0]
        hist={s:select_history(data[s],date,decision)[0] for s in SYMBOLS}
        if not all(hist[s].index.equals(hist['MNQ'].index) for s in SYMBOLS): raise ValueError('unaligned histories')
        bars={(s,tf):completed_candles(hist[s],tf) for s in SYMBOLS for tf in (15,60,240)}
        start=len(rows)
        for r in group:
            tf,width,side=r['timeframe'],r['width'],r['side']
            anchor=clock(r['pivot_et'])
            exact=r['wick_comparison']!='unpaired'
            pairs=[]
            for (no,np),(eo,ep) in product(options(bars['NQ',tf],tf,width,side,anchor,freeze),options(bars['ES',tf],tf,width,side,anchor,freeze)):
                # both within one bar of MNQ AND within one bar of each other.
                if abs(no-eo)>1: continue
                p=audit_pair(bars,tf,side,np,ep,freeze,decision)
                p.update(nq_offset=no,es_offset=eo)
                pairs.append(p)
            baseline=[p for p in pairs if p['nq_offset']==p['es_offset']==0]
            if bool(baseline)!=exact: raise ValueError('exact baseline mismatch')
            if baseline:
                for key in ('wick','close'):
                    expected={'both_observed':'both','neither_observed':'neither','NQ_only_by_cutoff':'NQ_only','ES_only_by_cutoff':'ES_only'}[r[key+'_comparison']]
                    if baseline[0][key]['at_decision']!=expected: raise ValueError('baseline lifecycle mismatch')
            rows.append(dict(event_id=event,timeframe=tf,width=width,side=side,mnq_pivot_et=r['pivot_et'],
                 freeze_et=r['freeze_et'],decision_et=r['decision_et'],exact_baseline=exact,
                 alternatives=pairs,scope='unassigned',source_selected=False))
        subset=rows[start:]
        cases.append(dict(event_id=event,records=len(subset),exact=sum(r['exact_baseline'] for r in subset),
            newly_pairable=sum(not r['exact_baseline'] and bool(r['alternatives']) for r in subset),
            still_unpaired=sum(not r['alternatives'] for r in subset),alternative_pairs=sum(len(r['alternatives']) for r in subset)))
    exact=[p for r in rows for p in r['alternatives'] if p['nq_offset']==p['es_offset']==0]
    asynchronous=[p for r in rows for p in r['alternatives'] if p['nq_offset']!=0 or p['es_offset']!=0]
    def summarize(pairs):
        return {key:dict(states_at_decision=dict(Counter(p[key]['at_decision'] for p in pairs)),
           one_sided_at_decision=sum(p[key]['one_sided_at_decision'] for p in pairs),
           one_sided_first_after_freeze=sum(p[key]['one_sided_at_decision'] and p[key]['first_after_freeze'] for p in pairs),
           first_predates_joint=sum(p[key]['first_predates_joint'] for p in pairs),
           transient_after_joint=sum(p[key]['transient_after_joint'] for p in pairs)) for key in ('wick','close')}
    return dict(section=479,parent_sha256=digest(PARENT),records=len(rows),exact_pairs=len(exact),
        asynchronous_pairs=len(asynchronous),newly_pairable=sum(c['newly_pairable'] for c in cases),
        still_unpaired=sum(c['still_unpaired'] for c in cases),cases=cases,exact_lifecycle=summarize(exact),
        asynchronous_lifecycle=summarize(asynchronous),rows=rows,
        limitations=['One completed HTF bar offset each direction from MNQ and between NQ/ES is a technical sensitivity, not a source rule.',
        'All alternatives retained, not a selected pairing. Widths and timeframes overlap; counts are not independent SMT events.',
        'First breach lifecycle only: both observed is not a certified source expiry; repeated sweeps and intrabar order are not assessed.',
        'Session anchor and public sample not authenticated; no external/internal scope or protected swing selected.'],
        protected_swings_selected=0,smt_adjudications=0,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists(): raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2),flush=True)
