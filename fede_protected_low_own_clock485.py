"""Section 485: own-clock bullish variant and repeated liquidity episode audit."""
from pathlib import Path
import json
import pandas as pd
from fede_protected_low_checklist484 import OUT as PARENT, SEQUENCE, CHRON, POI, read, clock, clean, inversions, prior_daily_geometry
from fede_protected_swing_endpoint482 import endpoint
from fede_protected_swing_data_readiness477 import RAW, RAW_HASHES, digest
from fede_full_session_data import load_symbol
from fede_b2026_poi_evidence import select_history, completed_candles, contact_evidence
from fede_2026_ifvg import detect_fvgs, detect_ifvg_events
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_protected_low_own_clock_section485_2026-12-13.json'
STEP=pd.Timedelta(minutes=1)

def episodes(bars,level,start,cutoff):
    """Strict penetration; first close strictly above reference ends an episode."""
    start,cutoff=clock(start),clock(cutoff)
    b=bars.loc[(bars.index>=start)&(bars.index<cutoff)]
    if not b.index.equals(pd.date_range(start,cutoff,freq='min',inclusive='left')):
        raise ValueError('missing minute coverage')
    active=None; result=[]
    for t,r in b.iterrows():
        if active is None and r.low<level:
            active={'start':t,'low':float(r.low),'times':[t],'n':0}
        if active is None: continue
        active['n']+=1
        if r.low<active['low']: active.update(low=float(r.low),times=[t])
        elif r.low==active['low'] and t not in active['times']: active['times'].append(t)
        if r.close>level:
            result.append((active,t+STEP)); active=None
    if active is not None: result.append((active,None))
    return result

def summarize_episode(e,end,bars,cutoff):
    later=bars.loc[(bars.index>=end)&(bars.index<cutoff)] if end is not None else bars.iloc[0:0]
    def first(mask):
        hits=later.index[mask]
        return (hits[0]+STEP).isoformat() if len(hits) else None
    return dict(penetration_et=(e['start']+STEP).isoformat(),reclaim_et=end.isoformat() if end is not None else None,
        minutes=e['n'],low_available_et=[(t+STEP).isoformat() for t in e['times']],
        later_strict_wick=first(later.low.lt(e['low'])),later_strict_close=first(later.close.lt(e['low'])),
        later_equal_touch=first(later.low.eq(e['low'])),source_selected=False)

def poi_context(history,pen,reclaim,cutoff):
    result=[]
    for tf in (5,15,30,60,240):
        candles=completed_candles(history,tf)
        rows=candles.rename_axis('timestamp').reset_index().to_dict('records')
        for z in detect_fvgs(rows,timeframe_minutes=tf):
            if z.direction!=1: continue
            avail=candles.index[z.created_index]+pd.Timedelta(minutes=tf)
            r=contact_evidence(z,avail,history,candles,tf,pen,reclaim,cutoff)
            if r is None: continue
            r.update(direction_aligned=True,poi_tf=tf)
            result.append(r)
    return result

def path_geometry(history,tf,target):
    """All formed zones intersecting open decision-close to proxy; first inversions separated."""
    candles=completed_candles(history,tf)
    rows=candles.rename_axis('timestamp').reset_index().to_dict('records')
    current=float(history.close.iloc[-1])
    if target<=current: return dict(timeframe=tf,status='proxy_not_above_decision',geometric=None,not_inverted=None)
    zs=detect_fvgs(rows,timeframe_minutes=tf)
    inv={(e.created_index,e.original_direction,e.lower,e.upper) for e in detect_ifvg_events(rows,timeframe_minutes=tf)}
    overlap=[z for z in zs if max(z.lower,current)<min(z.upper,target)]
    return dict(timeframe=tf,status='geometric_only',geometric=len(overlap),
        not_inverted=sum((z.created_index,z.direction,z.lower,z.upper) not in inv for z in overlap))

def build():
    parent=json.loads(PARENT.read_text(encoding='utf-8'))
    seq=json.loads(SEQUENCE.read_text(encoding='utf-8'))
    if parent['section']!=484 or parent['summary']['historical_tf_sequence_candidates']!=1: raise ValueError('parent changed')
    for p in (SEQUENCE,CHRON,POI):
        if digest(p)!=parent['inputs'][p.name]: raise ValueError('parent input changed')
    if digest(RAW/'MNQ_1m_sample.csv')!=RAW_HASHES['MNQ']: raise ValueError('raw input changed')
    minute=load_symbol('MNQ')[0].set_index('timestamp_local')
    chronology={r['event_id']:r for r in read(CHRON)}
    cases=[]
    for c in parent['cases']:
        event=c['event_id']; row=chronology[event]; original=next(x for x in seq['cases'] if x['event_id']==event)
        selected=[i for i in c['inversions'] if i['historical_tf_sequence_geometry']]
        if selected:
            if len(selected)!=1: raise ValueError('ambiguous variant')
            cutoff=clock(selected[0]['inverted_et']); tf=selected[0]['timeframe']; formed=selected[0]['formed_et']
        else:
            cutoff=clock(original['decision_et']); tf=int(row['ifvg_timeframe_minutes']); formed=row['fvg_created_available_at_et']
        pen,reclaim=map(clock,(original['penetration_et'],original['reclaim_et']))
        history,_=select_history(minute,event[:10],cutoff)
        session=history[history.trading_date.astype(str)==event[:10]]
        ref=float(row['level_price'])
        ep,low=endpoint(session,pen,reclaim,cutoff,'low')
        inv=[i for i in inversions(history,tf,pen,reclaim,cutoff) if i['formed_et']==formed and clock(i['inverted_et'])==cutoff]
        if len(inv)!=1: raise ValueError('own-clock inversion mismatch')
        cycles=episodes(session,ref,pen-STEP,cutoff)
        if not cycles or cycles[0][1]!=reclaim: raise ValueError('initial reclaim mismatch')
        summary=[summarize_episode(e,end,session,cutoff) for e,end in cycles]
        zones=poi_context(history,pen,reclaim,cutoff)
        clean_zones=[]
        for r in zones:
            if not clean(r):continue
            # Is the interval minimum candle actually touching that POI?
            at=[clock(t)-STEP for t in ep['extreme_available_et']]
            hit=any(session.loc[t,'low']<=r['upper'] and session.loc[t,'high']>=r['lower'] for t in at)
            later=session.loc[(session.index>=max(clock(t) for t in ep['extreme_available_et']))&(session.index<cutoff)]
            touches=later.high.ge(r['lower'])&later.low.le(r['upper'])
            exit_mask=later.close.gt(r['upper'])
            exit_after=bool(exit_mask.any())
            clean_zones.append(dict(timeframe=r['poi_tf'],formed_et=r['formed_et'],contact_et=r['first_contact_available_et'],
              first_exit_et=r['first_later_directional_exit_close_et'],interval_low_bar_touches_zone=bool(hit),
              later_recontact=bool(touches.any()),later_close_above_zone=exit_after))
        # Check provenance of each recurrent sweep relative to the prior episode low.
        for i in range(1,len(cycles)):
            summary[i]['lower_than_preceding_episode']=cycles[i][0]['low']<cycles[i-1][0]['low']
        cases.append(dict(event_id=event,cutoff_et=cutoff.isoformat(),ifvg_timeframe=tf,formed_et=formed,
            prior_daily_close_geometry=prior_daily_geometry(history,event[:10]),initial_endpoint=ep,
            same_reference_episodes=summary,clean_pois=clean_zones,aligned_contacts=len(zones),
            target_proxy_name=row['candidate_target_name_proxy'],
            path_geometry=[path_geometry(history,t,float(row['candidate_target_price_proxy'])) for t in (1,2,3,5)],
            source_protected_low=None,source_target=None,source_stop=None))
    return dict(section=485,parent_sha256=digest(PARENT),cases=cases,
        summary=dict(cases=len(cases),recurrent_episodes=sum(len(c['same_reference_episodes'])-1 for c in cases),
            low_bar_poi_matches=sum(z['interval_low_bar_touches_zone'] for c in cases for z in c['clean_pois'])),
        limitations=['All features recomputed with each variant own decision prefix. Reference episodes use strict low penetration and strict close above same prior period level; not source-certified sweep selection.',
            'Path counts include all formed geometric FVG intersections in observed history; non-inverted is not equivalent to unmitigated or visually clear.',
            'Clean POI and minimum-bar contact are technical comparators; no exact source stop, bias, target, or protected swing selected.',
            'No postdecision data, native feed, or trade authorization.'],source_selected=0,trade_signals=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists(): raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(r,indent=2),flush=True)
