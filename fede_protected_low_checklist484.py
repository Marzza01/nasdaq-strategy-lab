"""Section 484: version-scoped 2025 Protected Low review and omitted timeframe coverage."""
from pathlib import Path
import json
import pandas as pd
from fede_protected_swing_sequence481 import OUT as SEQUENCE, CHRON, POI, read, clock
from fede_protected_swing_endpoint482 import endpoint
from fede_protected_swing_data_readiness477 import RAW, RAW_HASHES, digest
from fede_full_session_data import load_symbol
from fede_b2026_poi_evidence import select_history, completed_candles, contact_evidence
from fede_2026_ifvg import detect_fvgs, detect_ifvg_events
ROOT=Path(__file__).resolve().parent
R=ROOT/'reports'
PROTOCOL=R/'fede_protected_swing_source_protocol_2026-12-04.json'
REVIEW=ROOT/'FEDE_2025_FOUR_STEP_CHECKLIST_PRIMARY_REVIEW_2026-12-04.md'
OUT=R/'fede_protected_low_checklist_section484_2026-12-13.json'

def prior_daily_geometry(history,day):
    dates=sorted(d for d in history.trading_date.astype(str).unique() if d<day)
    if len(dates)<2: return 'unavailable'
    a,b=[history.loc[history.trading_date.astype(str)==d] for d in dates[-2:]]
    close=float(b.close.iloc[-1])
    return 'bullish_close_above_prior_high' if close>a.high.max() else 'bearish_close_below_prior_low' if close<a.low.min() else 'neither_strict_condition'

def extra_poi(history,pen,reclaim,decision):
    candles=completed_candles(history,30)
    records=candles.rename_axis('timestamp').reset_index().to_dict('records')
    rows=[]
    for z in detect_fvgs(records,timeframe_minutes=30):
        available=candles.index[z.created_index]+pd.Timedelta(minutes=30)
        e=contact_evidence(z,available,history,candles,30,pen,reclaim,decision)
        if e is not None:
            e.update(poi_tf=30,direction_aligned=z.direction==1)
            rows.append(e)
    return rows

def yes(v): return v is True or v=='True'
def clean(r):
    return (yes(r['direction_aligned']) and yes(r['formed_before_penetration_bar'])
        and not yes(r['prior_far_edge_reached']) and not yes(r['prior_tf_body_close_beyond'])
        and bool(r['first_later_directional_exit_close_et']) and not r['first_opposite_close_from_contact_et'])

def inversions(history,tf,pen,reclaim,decision):
    b=completed_candles(history,tf)
    step=pd.Timedelta(minutes=tf)
    out=[]
    for e in detect_ifvg_events(b.rename_axis('timestamp').reset_index().to_dict('records'),timeframe_minutes=tf):
        formed=b.index[e.created_index]+step
        inverted=b.index[e.inverted_index]+step
        if e.signal_direction!=1 or not pen<=inverted<=decision: continue
        if not formed<inverted: raise ValueError('noncausal inversion')
        out.append(dict(timeframe=tf,formed_et=formed.isoformat(),inverted_et=inverted.isoformat(),
            phase='before_reclaim' if inverted<reclaim else 'same_reclaim_clock' if inverted==reclaim else 'after_reclaim',
            historical_checklist_tf=tf in (1,2,3)))
    return out

def build():
    seq=json.loads(SEQUENCE.read_text(encoding='utf-8'))
    protocol=json.loads(PROTOCOL.read_text(encoding='utf-8'))
    if seq['section']!=481 or protocol['protected_low']['symmetric_rule_confirmed'] or len(protocol['protected_low']['positive_sequence'])!=4: raise ValueError('source lineage changed')
    if digest(RAW/'MNQ_1m_sample.csv')!=RAW_HASHES['MNQ']: raise ValueError('source changed')
    for p in (CHRON,POI):
        if digest(p)!=seq['inputs'][p.name]: raise ValueError('parent input changed')
    minute=load_symbol('MNQ')[0].set_index('timestamp_local')
    chrono={r['event_id']:r for r in read(CHRON)}; pois=read(POI)
    cases=[]
    for c in seq['cases']:
        if c['direction']!='long': continue
        event=c['event_id']; row=chrono[event]; day=row['trading_date']
        freeze,pen,reclaim,decision=map(clock,(c['freeze_et'],c['penetration_et'],c['reclaim_et'],c['decision_et']))
        history,_=select_history(minute,day,decision)
        session=history[history.trading_date.astype(str)==day]
        ep,level=endpoint(session,pen,reclaim,decision,'low')
        ref=float(row['level_price'])
        if not session.loc[freeze,'low']<ref or not session.loc[reclaim-pd.Timedelta(minutes=1),'close']>ref:
            raise ValueError('sweep/reclaim geometry mismatch')
        prior=[r for r in pois if r['event_id']==event]
        extra=extra_poi(history,pen,reclaim,decision)
        zones=prior+extra
        clean_zones=[dict(timeframe=int(r['poi_tf']),formed_et=r['formed_et'],
            contact_et=r['first_contact_available_et'],exit_et=r['first_later_directional_exit_close_et'])
            for r in zones if clean(r)]
        if sum(z['timeframe']!=30 for z in clean_zones)!=c['clean_exit']: raise ValueError('POI baseline mismatch')
        iv=[e for tf in (1,2,3,5) for e in inversions(history,tf,pen,reclaim,decision)]
        primary=[e for e in iv if e['timeframe']==int(row['ifvg_timeframe_minutes']) and e['formed_et']==row['fvg_created_available_at_et'] and e['inverted_et']==c['decision_et']]
        if len(primary)!=1: raise ValueError('primary inversion not reproduced')
        for i in iv:
            t=clock(i['inverted_et'])
            i['clean_poi_exit_strictly_before']=sum(clock(z['exit_et'])<t for z in clean_zones)
            i['clean_poi_exit_same_clock']=sum(clock(z['exit_et'])==t for z in clean_zones)
            i['historical_tf_sequence_geometry']=bool(i['historical_checklist_tf'] and i['phase']=='after_reclaim' and i['clean_poi_exit_strictly_before'])
        cases.append(dict(event_id=event,endpoint=ep,prior_daily_close_geometry=prior_daily_geometry(history,day),
            penetration_close_below_reference=bool(session.loc[freeze,'close']<ref),
            extra_30m_contacts=len(extra),extra_30m_clean_exit=sum(clean(r) for r in extra),
            clean_pois=clean_zones,inversions=iv,primary_ifvg_reproduced=True,
            primary_ifvg_timeframe=int(row['ifvg_timeframe_minutes']),
            primary_ifvg_in_historical_checklist_tf=primary[0]['historical_checklist_tf'],
            historical_tf_sequence_candidates=sum(i['historical_tf_sequence_geometry'] for i in iv),
            source_protected_low=None,source_stop_reference=None))
    if len(cases)!=2: raise ValueError('unexpected bullish cohort')
    return dict(section=484,inputs={p.name:digest(p) for p in (SEQUENCE,CHRON,POI,PROTOCOL,REVIEW)},cases=cases,
        summary=dict(cases=len(cases),unbreached_interval_lows=sum(c['endpoint']['interval_extreme_unbreached_through_decision'] for c in cases),
            extra_30m_contacts=sum(c['extra_30m_contacts'] for c in cases),extra_30m_clean_exit=sum(c['extra_30m_clean_exit'] for c in cases),
            historical_tf_sequence_candidates=sum(c['historical_tf_sequence_candidates'] for c in cases),
            primary_in_historical_tf=sum(c['primary_ifvg_in_historical_checklist_tf'] for c in cases)),
        limitations=['Historical 2025 checklist specifies 1m/2m/3m IFVG and 5m+ POI; 5m primary retained separately. No universal 2026 veto.',
          'Added 30m FVG contact coverage; existing 5/15/60/240m evidence reused. Clean exit is engineering sensitivity, not source POI selector.',
          'Prior daily close comparison is historical geometry using observed sessions, not certified Daily Bias. No mandatory BOS/SMT added to historical checklist.',
          'Strict post-reclaim and post-exit ordering is a technical comparator; same-clock order unknown. Interval low is not source-protected low or stop.',
          'No native-feed authentication, no post-decision outcomes. October morning label is legacy, not verified evening Asia.'],
        source_protected_lows_selected=0,trade_signals=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists(): raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(r,indent=2),flush=True)
