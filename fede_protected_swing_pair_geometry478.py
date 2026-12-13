"""Section 478: compare same-clock MNQ candidates with NQ/ES without selecting SMT."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import pandas as pd
from fede_b2026_poi_evidence import select_history, completed_candles
from fede_full_session_data import load_symbol
from fede_causal_swing_break_audit import audit_swing_break
from fede_protected_swing_data_readiness477 import RAW, RAW_HASHES, CANDIDATES, EXPECTED, PUBLIC, digest
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_protected_swing_pair_geometry_section478_2026-12-13.json'
SYMBOLS=('MNQ','NQ','ES')

def exact_pivot(bars, tf, width, side, pivot, freeze):
    """Strict unique same-clock pivot, with a contiguous confirmation window."""
    step=pd.Timedelta(minutes=tf)
    pivot=pd.Timestamp(pivot).tz_convert("America/New_York")
    freeze=pd.Timestamp(freeze).tz_convert("America/New_York")
    if side not in ('high','low') or width not in (1,2):
        raise ValueError('invalid pivot settings')
    if pivot.tzinfo is None or freeze.tzinfo is None:
        raise ValueError('naive pivot/cutoff')
    available=pivot+(width+1)*step
    if available>freeze:
        return 'not_confirmed_by_freeze',None
    times=pd.date_range(pivot-width*step,pivot+width*step,freq=step)
    if not times.isin(bars.index).all():
        return 'incomplete_pivot_window',None
    values=bars.loc[times,side]
    price=float(values.iloc[width])
    neighbors=values.drop(pivot)
    strict=bool((neighbors<price).all() if side=='high' else (neighbors>price).all())
    if not strict:
        return 'not_strict_pivot',None
    return 'strict_pivot',dict(price=price,pivot_et=pivot.isoformat(),available_et=available.isoformat())

def comparison(a,b,field):
    if a is None or b is None:
        return 'unpaired'
    x,y=a[field],b[field]
    if x and y:
        return 'both_observed'
    if x: return 'NQ_only_by_cutoff'
    if y: return 'ES_only_by_cutoff'
    return 'neither_observed'

def build():
    if digest(CANDIDATES)!=EXPECTED['candidates']:
        raise ValueError('candidate inventory changed')
    parent=json.loads(PUBLIC.read_text(encoding='utf-8'))
    if parent['section']!=477 or parent['coverage']['cases']!=6:
        raise ValueError('incorrect readiness parent')
    for sym in SYMBOLS:
        if digest(RAW/f'{sym}_1m_sample.csv')!=RAW_HASHES[sym]:
            raise ValueError('source sample changed')
    data={s:load_symbol(s)[0].set_index('timestamp_local') for s in SYMBOLS}
    candidates=pd.read_csv(CANDIDATES,dtype=str,keep_default_na=False)
    if len(candidates)!=127 or candidates.event_id.nunique()!=6:
        raise ValueError('wrong cohort')
    rows=[]; cases=[]
    for event,group in candidates.groupby('event_id',sort=True):
        first=group.iloc[0]
        freeze=pd.Timestamp(first.freeze_et).tz_convert("America/New_York"); decision=pd.Timestamp(first.decision_et).tz_convert("America/New_York")
        histories={}; dates={}; unavailable={}
        for s in SYMBOLS:
            try:
                histories[s],dates[s]=select_history(data[s],first.trading_date,decision)
            except ValueError as exc:
                unavailable[s]=str(exc)
        bars={(s,tf):completed_candles(history,tf) for s,history in histories.items() for tf in (15,60,240)}
        aligned=all(s in histories for s in SYMBOLS) and all(histories[s].index.equals(histories['MNQ'].index) for s in SYMBOLS)
        if 'MNQ' not in histories:
            raise ValueError('parent MNQ history missing')
        start=len(rows)
        for c in group.to_dict('records'):
            tf=int(c['timeframe_minutes']); width=int(c['pivot_width_sensitivity']); side=c['candidate_side']
            outcomes={}; observations={}
            for s in SYMBOLS:
                if s not in histories or (s!='MNQ' and not aligned):
                    outcomes[s]='unaligned_or_unavailable_history'; continue
                status,p=exact_pivot(bars[s,tf],tf,width,side,c['pivot_et'],freeze)
                outcomes[s]=status
                if p is None: continue
                pre=audit_swing_break(bars[s,tf],p,side,tf,freeze.isoformat())
                at=audit_swing_break(bars[s,tf],p,side,tf,decision.isoformat())
                observations[s]={
                    'freeze_status':pre['wick_vs_close_observation'],
                    'decision_status':at['wick_vs_close_observation'],
                    'first_wick':(at['first_strict_wick_breach'] or {}).get('available_at_bar_close_et'),
                    'first_close':(at['first_strict_close_beyond'] or {}).get('available_at_bar_close_et'),
                    'wick_after_freeze':bool(at['first_strict_wick_breach'] and not pre['first_strict_wick_breach']),
                    'close_after_freeze':bool(at['first_strict_close_beyond'] and not pre['first_strict_close_beyond'])}
                if s=='MNQ' and (p['price']!=float(c['candidate_price']) or pd.Timestamp(p['available_et'])!=pd.Timestamp(c['candidate_available_et']) or pre['wick_vs_close_observation']!=c['pre_penetration_status'] or at['wick_vs_close_observation']!=c['at_decision_status']):
                    raise ValueError('MNQ parent reconstruction differs')
            if outcomes['MNQ']!='strict_pivot':
                raise ValueError('MNQ parent pivot missing')
            nq,es=observations.get('NQ'),observations.get('ES')
            rows.append(dict(event_id=event,timeframe=tf,width=width,side=side,pivot_et=c['pivot_et'],
                freeze_et=c['freeze_et'],decision_et=c['decision_et'],pivot_status=outcomes,observations=observations,
                wick_comparison=comparison(nq,es,'first_wick'),close_comparison=comparison(nq,es,'first_close'),
                new_wick_comparison=comparison(nq,es,'wick_after_freeze'),new_close_comparison=comparison(nq,es,'close_after_freeze'),
                scope='unassigned',source_selected=False))
        subset=rows[start:]
        cases.append(dict(event_id=event,history_dates={s:[str(d) for d in v] for s,v in dates.items()},aligned=aligned,unavailable=unavailable,
            records=len(subset),paired=sum(r['wick_comparison']!='unpaired' for r in subset),
            new_wick_comparisons=dict(Counter(r['new_wick_comparison'] for r in subset)),new_close_comparisons=dict(Counter(r['new_close_comparison'] for r in subset))))
    return dict(section=478,parent_sha256=digest(PUBLIC),candidate_sha256=digest(CANDIDATES),raw_hashes=RAW_HASHES,
        cases=cases,records=len(rows),paired=sum(r['wick_comparison']!='unpaired' for r in rows),
        unique_case_tf_side_clock=len({(r['event_id'],r['timeframe'],r['side'],r['pivot_et']) for r in rows}),
        comparisons={key:dict(Counter(r[key] for r in rows)) for key in ('wick_comparison','close_comparison','new_wick_comparison','new_close_comparison')},
        rows=rows,limitations=['Exact same HTF bar clock and strict width 1/2 only; unmatched does not exclude other SMT pairings.',
        'Same-clock pivot and one-sided breach are geometry, not a certified SMT divergence, protected swing, external scope or entry.',
        'Session-anchored full-duration bars and public sample, no tick ordering or original feed authentication.',
        'New comparison means first breach observed after freeze, not a new breach of an already breached level. Sensitivity rows overlap.'],
        source_selector_certified=False,protected_swings_selected=0,smt_adjudications=0,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    report=build()
    if OUT.exists(): raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(report,indent=2,sort_keys=True)+'\n').encode('utf-8'))
    print(json.dumps({k:v for k,v in report.items() if k not in ('rows','raw_hashes','limitations')},indent=2),flush=True)
