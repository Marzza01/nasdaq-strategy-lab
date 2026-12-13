"""Section 488: protected-low risk reference geometry, without executable plans."""
from pathlib import Path
from fractions import Fraction
import json
import pandas as pd
from fede_protected_low_objective_ladder487 import OUT as PARENT, CONTEXT, SOURCE, CHRON, read, clock, point_candidates, group_levels
from fede_protected_low_own_clock485 import OUT as EPISODES, episodes, summarize_episode, STEP
from fede_protected_swing_sequence481 import OUT as SEQUENCE
from fede_protected_swing_data_readiness477 import RAW, RAW_HASHES, digest
from fede_full_session_data import load_symbol
from fede_b2026_poi_evidence import select_history, completed_candles
from fede_smt_pivot_audit import _confirmed_pivots
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_protected_low_risk_geometry_section488_2026-12-13.json'

def ticks(value):
    q=Fraction(str(value))*4
    if q.denominator!=1:raise ValueError('not on quarter point grid')
    return int(q)

def ratio(entry,low,target,buffer):
    if type(buffer) is not int or buffer<0:raise ValueError('invalid buffer')
    risk=entry-low+buffer; reward=target-entry
    if risk<=0 or reward<=0:return None
    return dict(buffer_ticks=buffer,reference_distance_ticks=entry-low,
        risk_distance_ticks=risk,reward_distance_ticks=reward,reward_to_risk_exact=str(Fraction(reward,risk)))

def build():
    parent=json.loads(PARENT.read_text(encoding='utf-8'))
    ep=json.loads(EPISODES.read_text(encoding='utf-8'))
    seq=json.loads(SEQUENCE.read_text(encoding='utf-8'))
    if parent['section']!=487 or ep['section']!=485 or parent['source_selected']!=0:raise ValueError('parent mismatch')
    if digest(SOURCE)!=parent['source_review_sha256'] or digest(CONTEXT)!=parent['context_sha256']:raise ValueError('source changed')
    if digest(RAW/'MNQ_1m_sample.csv')!=RAW_HASHES['MNQ']:raise ValueError('raw input changed')
    source=SOURCE.read_text(encoding='utf-8')
    for phrase in ('stop is placed below the last low','discretionary management choice','not a universal risk rule'):
        if phrase not in source:raise ValueError('source boundary changed')
    data=load_symbol('MNQ')[0].set_index('timestamp_local')
    chron={r['event_id']:r for r in read(CHRON)}
    ctx={r['event_id']:r for r in read(CONTEXT)}
    cases=[]
    for c in parent['cases']:
        event=c['event_id']; cut=clock(c['cutoff_et']); row=chron[event]
        old=next(x for x in ep['cases'] if x['event_id']==event)
        original=next(x for x in seq['cases'] if x['event_id']==event)
        if old['cutoff_et']!=c['cutoff_et']:raise ValueError('cutoff changed')
        history,_=select_history(data,event[:10],cut)
        session=history[history.trading_date.astype(str)==event[:10]]
        current=float(session.close.iloc[-1]); entry=ticks(current)
        pen=clock(original['penetration_et'])
        cycles=episodes(session,float(row['level_price']),pen-STEP,cut)
        if len(cycles)!=len(old['same_reference_episodes']):raise ValueError('episode count mismatch')
        lows=[]
        for i,((e,end),prior) in enumerate(zip(cycles,old['same_reference_episodes']),1):
            obs=summarize_episode(e,end,session,cut)
            if any(obs[k]!=prior[k] for k in obs):raise ValueError('episode parity')
            lows.append((ticks(e['low']),dict(kind='sweep_episode',episode=i,available_et=obs['low_available_et'],
                reclaim_et=obs['reclaim_et'],later_strict_wick=obs['later_strict_wick'],later_strict_close=obs['later_strict_close'],
                observed_unbreached=not bool(obs['later_strict_wick']),post_reclaim_minutes=int((cut-end)/STEP) if end is not None else None)))
        for tf in (1,5):
            b=completed_candles(session,tf)
            records=[dict(t=t.to_pydatetime(),h=float(r.high),l=float(r.low)) for t,r in b.iterrows()]
            pivots,_=_confirmed_pivots(records,tf,1,1)
            local=[p for p in pivots if clock(p.timestamp)>=pen-STEP]
            if local:
                p=local[-1]; available=clock(p.available_at)
                after=session.loc[session.index>=available]
                def first(mask):
                    hits=after.index[mask]
                    return (hits[0]+STEP).isoformat() if len(hits) else None
                wick=first(after.low.lt(p.price)); close=first(after.close.lt(p.price))
                lows.append((ticks(p.price),dict(kind='last_confirmed_local_low',timeframe=tf,
                    pivot_et=clock(p.timestamp).isoformat(),available_et=[available.isoformat()],
                    later_strict_wick=wick,later_strict_close=close,observed_unbreached=wick is None)))
        # Price identity reconstructed without publishing market prices.
        refs=point_candidates(session,current,cut)
        for name in ('prev_day_high','prev_week_high'):
            price=float(ctx[event][name])
            if price>current:
                hits=session.index[session.high.ge(price)]
                refs.append((price,dict(kind='prior_period',name=name,first_contact_in_session=(hits[0]+STEP).isoformat() if len(hits) else None)))
        levels=group_levels(refs)
        if len(levels)!=c['unique_levels']:raise ValueError('target count changed')
        for (_,rs),l in zip(levels,c['levels']):
            if rs!=l['references']:raise ValueError('target reference parity')
        stops=[]; comparisons=[]
        for sid,(level,rs) in enumerate(group_levels(lows),1):
            stops.append(dict(id=sid,reference_distance_ticks=entry-level,refs=rs,source_selected=None))
            for target in c['comparisons']:
                tid=target['level_id']; price=ticks(levels[tid-1][0])
                comparisons.append(dict(stop_id=sid,target_id=tid,target_roles=target['comparator_roles'],
                    geometry=[ratio(entry,level,price,b) for b in (0,1,4)],source_plan=None))
        cases.append(dict(event_id=event,cutoff_et=cut.isoformat(),stop_references=stops,comparisons=comparisons,
            source_stop=None,source_intermediate=None,source_final=None,source_break_even=None))
    return dict(section=488,inputs={p.name:digest(p) for p in (PARENT,EPISODES,SEQUENCE,SOURCE,CONTEXT,CHRON)},cases=cases,
        summary=dict(cases=len(cases),distinct_stop_prices=sum(len(c['stop_references']) for c in cases),
            stop_target_comparisons=sum(len(c['comparisons']) for c in cases),
            source_plans=0),
        source_scope=dict(historical_2025='stop below last low; discretionary break-even at first swing high; personal sizing is not universal',
            definitive_2026_rule_inferred=False),
        limitations=['Decision close is an arithmetic anchor, not a fill. Zero buffer means distance to reference, not a valid below-low stop.',
            'One and four tick buffers are engineering sensitivities, not source recommendations. Gross ratios exclude execution costs and slippage.',
            'Episode and last confirmed local lows are geometric alternatives; absence of later breach is only through cutoff.',
            'No post-decision replay, sizing, order, source-selected target or automatic break-even.'],
        trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists():raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(dict(summary=r['summary'],cases=r['cases']),indent=2),flush=True)
