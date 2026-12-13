"""Section 487: causal target alternatives, no target ranking or risk policy."""
import json
from collections import defaultdict
from pathlib import Path
import pandas as pd
from fede_protected_low_path_lifecycle486 import OUT as PARENT, SOURCE, CHRON, read, clock, inventory, summarize
from fede_protected_swing_data_readiness477 import RAW, RAW_HASHES, digest
from fede_full_session_data import load_symbol
from fede_b2026_poi_evidence import select_history, completed_candles
from fede_smt_pivot_audit import _confirmed_pivots
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_protected_low_objective_ladder_section487_2026-12-13.json'
CONTEXT=ROOT/'reports/fede_b2026_priority_event_time_context_2026-11-30.csv'
STEP=pd.Timedelta(minutes=1)

def point_candidates(session, current, cut):
    """Confirmed highs above current close, retaining both reached and unreached."""
    out=[]
    for tf in (1,5):
        b=completed_candles(session,tf)
        records=[dict(t=t.to_pydatetime(),h=float(r.high),l=float(r.low)) for t,r in b.iterrows()]
        _,highs=_confirmed_pivots(records,tf,1,1)
        for p in highs:
            if p.price<=current:continue
            available=clock(p.available_at)
            if available>cut:raise ValueError('future pivot')
            after=session.loc[session.index>=available]
            hits=after.index[after.high.ge(p.price)]
            out.append((float(p.price),dict(kind='local_pivot',timeframe=tf,pivot_et=clock(p.timestamp).isoformat(),
                available_et=available.isoformat(),first_contact_after_confirmation=(hits[0]+STEP).isoformat() if len(hits) else None)))
    return out

def group_levels(refs):
    g=defaultdict(list)
    for price,r in refs:g[price].append(r)
    return sorted(g.items())

def build():
    p=json.loads(PARENT.read_text(encoding='utf-8'))
    if p['section']!=486 or p['source_clear_paths_selected']!=0:raise ValueError('parent changed')
    if digest(RAW/'MNQ_1m_sample.csv')!=RAW_HASHES['MNQ']:raise ValueError('raw input changed')
    if digest(SOURCE)!=p['source_review_sha256']:raise ValueError('source review changed')
    data=load_symbol('MNQ')[0].set_index('timestamp_local')
    chron={r['event_id']:r for r in read(CHRON)}
    ctx={r['event_id']:r for r in read(CONTEXT)}
    cases=[]
    for c in p['cases']:
        event=c['event_id']; cut=clock(c['cutoff_et']); row=chron[event]; context=ctx[event]
        history,_=select_history(data,event[:10],cut)
        session=history[history.trading_date.astype(str)==event[:10]]
        current=float(session.close.iloc[-1]); refs=point_candidates(session,current,cut)
        for name in ('prev_day_high','prev_week_high'):
            price=float(context[name])
            if price<=current:continue
            hits=session.index[session.high.ge(price)]
            refs.append((price,dict(kind='prior_period',name=name,
                first_contact_in_session=(hits[0]+STEP).isoformat() if len(hits) else None)))
        levels=group_levels(refs)
        proxy=float(row['candidate_target_price_proxy'])
        ladder=[]
        for n,(price,rs) in enumerate(levels,1):
            unreached=any((r['first_contact_after_confirmation'] is None if r['kind']=='local_pivot' else r['first_contact_in_session'] is None) for r in rs)
            ladder.append(dict(id=n,distance_rank=n,reference_count=len(rs),references=rs,has_unreached_reference=unreached,
                existing_proxy=price==proxy,source_selected=False))
        # Compare nearest unreached local, nearest unreached overall, and prior-period alternatives.
        candidates=defaultdict(list)
        for (price,rs),l in zip(levels,ladder):
            for r in rs:
                if r['kind']=='prior_period':candidates[price].append(r['name'])
        local=[price for price,rs in levels if any(r['kind']=='local_pivot' and r['first_contact_after_confirmation'] is None for r in rs)]
        if local:candidates[min(local)].append('nearest_unreached_local')
        all_unreached=[price for (price,_),l in zip(levels,ladder) if l['has_unreached_reference']]
        if all_unreached:candidates[min(all_unreached)].append('nearest_unreached_any')
        comparisons=[]
        for price,labels in sorted(candidates.items()):
            counts=[]
            for tf in (1,2,3,5):
                s=summarize(inventory(history,tf,price,cut))
                if price==proxy:
                    old=next(x for x in c['scopes']['six_observed_sessions'] if x['timeframe']==tf)
                    if any(s[k]!=old[k] for k in s):raise ValueError('proxy lifecycle mismatch')
                counts.append(dict(timeframe=tf,**s))
            comparisons.append(dict(level_id=next(l['id'] for (v,_),l in zip(levels,ladder) if v==price),
                comparator_roles=labels,counts=counts,source_target=None))
        cases.append(dict(event_id=event,cutoff_et=cut.isoformat(),levels=ladder,comparisons=comparisons,
            unique_levels=len(ladder),unreached_levels=len(all_unreached),source_intermediate=None,source_final=None))
    return dict(section=487,parent_sha256=digest(PARENT),context_sha256=digest(CONTEXT),source_review_sha256=digest(SOURCE),cases=cases,
        limitations=['Strict width-one local highs on completed 1m/5m bars are comparators, not source-clear swings.',
            'Unreached means no observed inclusive threshold after confirmation for local pivots, or within current session for prior levels; no full-history consumption claim.',
            'Price rank is not methodological priority. Target path lifecycle uses six observed sessions, not certified source scope.',
            'Intermediate, final, stop and break-even roles remain unassigned; no trade or backtest.'],
        source_selected=0,trade_signals=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists():raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps([dict(event=c['event_id'],levels=c['unique_levels'],unreached=c['unreached_levels'],comparisons=[dict(roles=x['comparator_roles'],rank=x['level_id'],counts=[(t['timeframe'],t['not_inverted'],t['not_inverted_without_minute_far_edge']) for t in x['counts']]) for x in c['comparisons']]) for c in r['cases']],indent=2),flush=True)
