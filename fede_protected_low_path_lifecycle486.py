"""Section 486: distinguish FVG contact, far-edge reach and strict inversion on target path."""
from pathlib import Path
from collections import Counter
import json
import pandas as pd
from fede_protected_low_own_clock485 import OUT as PARENT, CHRON, read, clock
from fede_protected_swing_data_readiness477 import RAW, RAW_HASHES, digest
from fede_full_session_data import load_symbol
from fede_b2026_poi_evidence import select_history, completed_candles
from fede_2026_ifvg import detect_fvgs, detect_ifvg_events, fvg_mitigation_status
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_protected_low_path_lifecycle_section486_2026-12-13.json'
SOURCE=ROOT/'FEDE_2025_FOUR_STEP_CHECKLIST_PRIMARY_REVIEW_2026-12-04.md'
STEP=pd.Timedelta(minutes=1)

def observations(bars,lower,upper,direction,available,step):
    """Independent intersection and far-edge clocks; gap-through is not inferred contact."""
    b=bars.loc[bars.index>=available]
    touch=b.high.ge(lower)&b.low.le(upper)
    far=b.low.le(lower) if direction==1 else b.high.ge(upper)
    def first(mask):
        ix=b.index[mask]
        return (ix[0]+step).isoformat() if len(ix) else None
    return dict(first_intersection=first(touch),first_far_edge=first(far),
        far_edge_without_intersection=bool(far.any() and (not touch.any() or b.index[far][0]<b.index[touch][0])))

def summarize(rows):
    active=[r for r in rows if r['first_strict_inversion_et'] is None]
    return dict(geometric=len(rows),not_inverted=len(active),
        not_inverted_without_minute_intersection=sum(not r['minute']['first_intersection'] for r in active),
        not_inverted_without_minute_far_edge=sum(not r['minute']['first_far_edge'] for r in active),
        not_inverted_partial_contact=sum(bool(r['minute']['first_intersection']) and not r['minute']['first_far_edge'] for r in active),
        not_inverted_far_edge_reached=sum(bool(r['minute']['first_far_edge']) for r in active),
        not_inverted_opposing_direction=sum(r['direction']=='bearish' for r in active),
        not_inverted_opposing_without_far_edge=sum(r['direction']=='bearish' and not r['minute']['first_far_edge'] for r in active),
        far_edge_without_intersection=sum(r['minute']['far_edge_without_intersection'] for r in rows),
        minute_vs_tf_far_edge_difference=sum(bool(r['minute']['first_far_edge'])!=bool(r['timeframe_observation']['first_far_edge']) for r in rows))

def inventory(history,tf,target,cut):
    if history.empty or history.index[-1]+STEP!=cut: raise ValueError('invalid decision prefix')
    if target<=history.close.iloc[-1]:raise ValueError('proxy not directional')
    b=completed_candles(history,tf); step=pd.Timedelta(minutes=tf)
    if (b.index+step>cut).any():raise ValueError('future completed candle')
    records=b.rename_axis('timestamp').reset_index().to_dict('records')
    inv={(e.created_index,e.original_direction,e.lower,e.upper):b.index[e.inverted_index]+step for e in detect_ifvg_events(records,timeframe_minutes=tf)}
    current=float(history.close.iloc[-1])
    rows=[]
    for z in detect_fvgs(records,timeframe_minutes=tf):
        if max(z.lower,current)>=min(z.upper,target):continue
        available=b.index[z.created_index]+step
        inversion=inv.get((z.created_index,z.direction,z.lower,z.upper))
        m=observations(history,z.lower,z.upper,z.direction,available,STEP)
        t=observations(b,z.lower,z.upper,z.direction,available,step)
        if inversion is not None and not t['first_far_edge']:raise ValueError('inversion without far edge')
        # Cross-check original mitigation primitive on the non-inverted inventory.
        if inversion is None:
            existing=fvg_mitigation_status(z,records,as_of_index=len(records)-1)
            if existing['fully_filled']!=bool(t['first_far_edge']):raise ValueError('far edge parity')
        rows.append(dict(formed_et=available.isoformat(),direction='bullish' if z.direction==1 else 'bearish',
            first_strict_inversion_et=inversion.isoformat() if inversion is not None else None,
            minute=m,timeframe_observation=t,source_clear=None))
    return rows

def build():
    p=json.loads(PARENT.read_text(encoding='utf-8'))
    if p['section']!=485 or len(p['cases'])!=2 or p['source_selected']!=0:raise ValueError('parent changed')
    if digest(RAW/'MNQ_1m_sample.csv')!=RAW_HASHES['MNQ']:raise ValueError('raw source changed')
    if 'one unique FVG' not in SOURCE.read_text(encoding='utf-8'):raise ValueError('historical review changed')
    data=load_symbol('MNQ')[0].set_index('timestamp_local')
    chron={r['event_id']:r for r in read(CHRON)}
    cases=[]
    for c in p['cases']:
        event=c['event_id']; cut=clock(c['cutoff_et']); row=chron[event]; target=float(row['candidate_target_price_proxy'])
        history,_=select_history(data,event[:10],cut)
        session=history[history.trading_date.astype(str)==event[:10]]
        scopes={}
        for name,h in [('six_observed_sessions',history),('current_session',session)]:
            reports=[]
            for tf in (1,2,3,5):
                zones=inventory(h,tf,target,cut)
                counts=summarize(zones)
                if name=='six_observed_sessions':
                    base=next(x for x in c['path_geometry'] if x['timeframe']==tf)
                    if any(counts[k]!=base[k] for k in ('geometric','not_inverted')):raise ValueError('parent path counts differ')
                reports.append(dict(timeframe=tf,**counts,non_inverted_zones=[z for z in zones if z['first_strict_inversion_et'] is None]))
            scopes[name]=reports
        cases.append(dict(event_id=event,cutoff_et=cut.isoformat(),proxy_name=row['candidate_target_name_proxy'],
            scopes=scopes,source_target=None,source_clear_path=None,source_timeframe=None))
    return dict(section=486,parent_sha256=digest(PARENT),source_review_sha256=digest(SOURCE),cases=cases,
        limitations=['Historical 2025 checklist describes one unique clear FVG; exact lifecycle and history scope not established.',
            'Far-edge threshold is inclusive, not proof of executed fill. Intersection and far-edge clocks are separate; gap-through may skip intersection.',
            'Strict inversion on completed FVG timeframe; minute observations may include a partial higher-timeframe tail.',
            'No target selected, no visual clarity certified, no 2026 gate added. No postdecision data or native authentication.'],
        source_clear_paths_selected=0,trade_signals=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists():raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps([dict(event=c['event_id'],scopes={k:[{a:b for a,b in x.items() if a!='non_inverted_zones'} for x in v] for k,v in c['scopes'].items()}) for c in r['cases']],indent=2),flush=True)
