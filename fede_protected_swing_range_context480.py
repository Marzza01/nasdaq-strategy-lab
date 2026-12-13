"""Section 480: source-bounded liquidity reference evidence, not a swing selector."""
from collections import Counter
from pathlib import Path
from datetime import timedelta
import json
import pandas as pd
from fede_protected_swing_pair_lifecycle479 import OUT as PARENT, clock
from fede_protected_swing_data_readiness477 import RAW, RAW_HASHES, CANDIDATES, EXPECTED, digest
from fede_full_session_data import load_symbol, session_open_for
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_protected_swing_range_context_section480_2026-12-13.json'
CROSS=ROOT/'reports/fede_protected_swing_source_crosswalk_section476_2026-12-13.json'

def range_evidence(bars):
    if bars.empty: raise ValueError('empty reference range')
    return dict(low=float(bars.low.min()),high=float(bars.high.max()),
        high_times=list(bars.index[bars.high.eq(bars.high.max())]),
        low_times=list(bars.index[bars.low.eq(bars.low.min())]))

def relation(price,side,pivot,tf,ref):
    if side not in ('high','low') or tf<=0: raise ValueError('invalid candidate')
    if ref is None: return dict(position='unavailable',same_extreme_bar=False)
    lo,hi=ref['low'],ref['high']
    position='above' if price>hi else 'below' if price<lo else 'both_boundaries' if price==lo==hi else 'upper_boundary' if price==hi else 'lower_boundary' if price==lo else 'inside'
    same=price==ref[side] and any(pivot<=t<pivot+pd.Timedelta(minutes=tf) for t in ref[side+'_times'])
    return dict(position=position,same_extreme_bar=bool(same))

def session_status(bars,day):
    start=session_open_for(day)
    expected=pd.date_range(start,periods=len(bars),freq='min')
    return bool(len(bars) in (1140,1380) and bars.index.equals(expected))

def reference_ranges(minute,date,freeze):
    day=pd.Timestamp(date).date()
    prior=minute.loc[(minute.trading_date<day)&(minute.index<freeze)]
    dates=sorted(prior.trading_date.unique())
    if not dates: raise ValueError('no earlier observed session')
    last=dates[-1]; previous=prior[prior.trading_date==last]
    monday=day-timedelta(days=day.weekday())
    weekdays=[monday-timedelta(days=7)+timedelta(days=i) for i in range(5)]
    week=prior[prior.trading_date.isin(weekdays)]
    observed=sorted(week.trading_date.unique())
    current=minute.loc[(minute.trading_date==day)&(minute.index<freeze)]
    if not current.index.equals(pd.date_range(session_open_for(day),freeze,freq='min',inclusive='left')):
        raise ValueError('incomplete current prefix')
    day_ok=session_status(previous,last)
    week_ok=observed==weekdays and all(session_status(week[week.trading_date==d],d) for d in observed)
    refs={'prior_observed_day':range_evidence(previous) if day_ok else None,
          'prior_calendar_week':range_evidence(week) if week_ok else None,
          'current_session_prefix':range_evidence(current)}
    meta=dict(prior_observed_day=str(last),prior_day_contiguous=day_ok,prior_day_minutes=len(previous),
        prior_week_observed_dates=[str(x) for x in observed],prior_week_all_five_contiguous=week_ok,
        prior_week_minutes=len(week),current_prefix_minutes=len(current))
    return refs,meta

def build():
    parent=json.loads(PARENT.read_text(encoding='utf-8'))
    if parent['section']!=479 or parent['records']!=127 or parent['smt_adjudications']!=0: raise ValueError('invalid parent')
    if digest(CANDIDATES)!=EXPECTED['candidates'] or digest(RAW/'MNQ_1m_sample.csv')!=RAW_HASHES['MNQ']: raise ValueError('input changed')
    minute=load_symbol('MNQ')[0].set_index('timestamp_local')
    candidates=pd.read_csv(CANDIDATES,dtype=str,keep_default_na=False)
    lookup={(r['event_id'],r['timeframe'],r['width'],r['side'],r['mnq_pivot_et']):r for r in parent['rows']}
    if len(lookup)!=127: raise ValueError('duplicate parent')
    rows=[]; cases=[]
    for event,g in candidates.groupby('event_id',sort=True):
        first=g.iloc[0]; freeze=clock(first.freeze_et); decision=clock(first.decision_et)
        refs,meta=reference_ranges(minute,first.trading_date,freeze)
        ref_key='prior_observed_day' if first.level_name.startswith('prev_day') else 'prior_calendar_week'
        ref_side='high' if first.level_name.endswith('high') else 'low'
        ref=refs[ref_key]
        anchor_match=ref is not None and float(first.level_price)==ref[ref_side]
        start=len(rows)
        for c in g.to_dict('records'):
            tf=int(c['timeframe_minutes']); width=int(c['pivot_width_sensitivity']); side=c['candidate_side']; pivot=clock(c['pivot_et'])
            if not pivot<clock(c['candidate_available_et'])<=freeze<=decision: raise ValueError('future pivot')
            price=float(c['candidate_price'])
            p=lookup[(event,tf,width,side,c['pivot_et'])]
            if p['freeze_et']!=c['freeze_et'] or p['decision_et']!=c['decision_et']: raise ValueError('clock mismatch')
            context={k:relation(price,side,pivot,tf,v) for k,v in refs.items()}
            match=side==ref_side and price==float(c['level_price'])
            rows.append(dict(event_id=event,timeframe=tf,width=width,side=side,pivot_et=c['pivot_et'],
                reference_context=context,swept_reference_price_match=match,
                swept_reference_origin_match=bool(match and anchor_match and context[ref_key]['same_extreme_bar']),
                pairable=bool(p['alternatives']),
                one_sided_wick_at_decision=any(x['wick']['one_sided_at_decision'] for x in p['alternatives']),
                one_sided_close_at_decision=any(x['close']['one_sided_at_decision'] for x in p['alternatives']),
                source_scope=None,protected_swing=None))
        subset=rows[start:]
        cases.append(dict(event_id=event,reference_name=first.level_name,reference_reconstructed=anchor_match,
            reference_available=ref is not None,coverage=meta,records=len(subset),
            same_reference_price=sum(r['swept_reference_price_match'] for r in subset),
            same_reference_origin=sum(r['swept_reference_origin_match'] for r in subset),
            context_counts={k:dict(Counter(r['reference_context'][k]['position'] for r in subset)) for k in refs}))
    return dict(section=480,parent_sha256=digest(PARENT),source_crosswalk_sha256=digest(CROSS),candidate_sha256=digest(CANDIDATES),
        records=len(rows),cases=cases,summary=dict(reconstructed_references=sum(c['reference_reconstructed'] for c in cases),
            same_reference_price=sum(r['swept_reference_price_match'] for r in rows),
            same_reference_origin=sum(r['swept_reference_origin_match'] for r in rows),
            range_positions={k:dict(Counter(r['reference_context'][k]['position'] for r in rows)) for k in rows[0]['reference_context']},
            one_sided_wick_records=sum(r['one_sided_wick_at_decision'] for r in rows),
            one_sided_close_records=sum(r['one_sided_close_at_decision'] for r in rows),
            one_sided_wick_at_swept_origin=sum(r['one_sided_wick_at_decision'] and r['swept_reference_origin_match'] for r in rows),
            one_sided_close_at_swept_origin=sum(r['one_sided_close_at_decision'] and r['swept_reference_origin_match'] for r in rows)),
        rows=rows,limitations=['Range position relative to prior observed day/week or current session is geometry, not source-defined internal/external liquidity.',
            'Previous calendar week requires five observed contiguous sessions; holiday gaps are left unavailable rather than inferred.',
            'Price coincidence is distinct from original extreme within the candidate HTF bar; repeated extremes are retained.',
            'Current session range is frozen before penetration; a prior-session pivot can lie outside it without being external in Fede methodology.',
            'Historical source crosswalk does not authenticate 2026 selection; no source adjudication or raw OHLC publication.'],
        source_scope_assigned=0,protected_swings_selected=0,smt_adjudications=0,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists(): raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2),flush=True)
