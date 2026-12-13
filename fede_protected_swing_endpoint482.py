"""Section 482: local chart and endpoint integrity evidence for two priority cases."""
from pathlib import Path
import json
import pandas as pd
from fede_protected_swing_sequence481 import OUT as PARENT, CHRON, POI, read, clock
from fede_protected_swing_data_readiness477 import RAW, RAW_HASHES, digest
from fede_full_session_data import load_symbol
from fede_b2026_poi_evidence import select_history
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_protected_swing_endpoint_section482_2026-12-13.json'
LOCAL=ROOT/'local_replay_runs/protected_swing_section482'

def endpoint(bars,pen,reclaim,decision,side):
    """Compare penetration-bar and sweep-to-reclaim extreme; no stop recommendation."""
    step=pd.Timedelta(minutes=1)
    pen,reclaim,decision=map(clock,(pen,reclaim,decision))
    if side not in ('high','low') or not pen<=reclaim<decision: raise ValueError('invalid endpoint settings')
    path=bars.loc[(bars.index>=pen-step)&(bars.index<decision)]
    if not path.index.equals(pd.date_range(pen-step,decision,freq='min',inclusive='left')):
        raise ValueError('incomplete prefix')
    sweep=path.loc[path.index<reclaim]
    later=path.loc[path.index>=reclaim]
    level=float(sweep[side].max() if side=='high' else sweep[side].min())
    original=float(sweep[side].iloc[0])
    beyond=later[side].gt(level) if side=='high' else later[side].lt(level)
    equal=later[side].eq(level)
    close=later.close.gt(level) if side=='high' else later.close.lt(level)
    def first(mask):
        ix=later.index[mask]
        return (ix[0]+step).isoformat() if len(ix) else None
    hits=sweep.index[sweep[side].eq(level)]
    return dict(penetration_bar_is_interval_extreme=original==level,
        extreme_available_et=[(t+step).isoformat() for t in hits],
        extreme_tie_count=len(hits),sweep_minutes=len(sweep),post_reclaim_minutes=len(later),
        first_later_strict_wick=first(beyond),first_later_equal_touch=first(equal),first_later_strict_close=first(close),
        interval_extreme_unbreached_through_decision=not bool(beyond.any())),level

def chart(path,bars,case,level,pivot_price,poi,swept):
    """Private local SVG, no data published; every candle closed by decision."""
    from html import escape
    w,h=1200,440
    lo=min(float(bars.low.min()),level,pivot_price,float(poi['lower']),swept)
    hi=max(float(bars.high.max()),level,pivot_price,float(poi['upper']),swept)
    span=max(hi-lo,1); lo-=span*.05; hi+=span*.05
    y=lambda v: 380-(v-lo)/(hi-lo)*310
    x=lambda i: 70+(i+.5)*1080/len(bars)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="#101827"/>',
      f'<text x="25" y="28" fill="white" font-size="17">{escape(case["event_id"][:10])} MNQ 1m | completed prefix | research only</text>',
      f'<rect x="70" y="{y(float(poi["upper"])):.2f}" width="1080" height="{y(float(poi["lower"]))-y(float(poi["upper"])):.2f}" fill="#7958aa" opacity=".23"/>']
    for v,color,label in [(level,'#f59e0b','sweep interval extreme'),(pivot_price,'#38bdf8','directional pivot'),(swept,'#a3a3a3','prior period reference')]:
        parts.append(f'<path d="M70 {y(v):.2f} H1150" stroke="{color}" stroke-dasharray="5 4"/><text x="74" y="{y(v)-3:.2f}" fill="{color}" font-size="11">{label}</text>')
    bw=min(8,650/len(bars))
    for i,(_,b) in enumerate(bars.iterrows()):
        c='#34d399' if b.close>=b.open else '#fb7185'; xx=x(i)
        parts.append(f'<path d="M{xx:.2f} {y(b.low):.2f} V{y(b.high):.2f}" stroke="{c}"/><rect x="{xx-bw/2:.2f}" y="{min(y(b.open),y(b.close)):.2f}" width="{bw:.2f}" height="{max(1,abs(y(b.open)-y(b.close))):.2f}" fill="{c}"/>')
    marks=[('penetration',case['penetration_et']),('reclaim',case['reclaim_et']),('decision',case['decision_et'])]
    for k,(label,t) in enumerate(marks):
        t=clock(t); i=int(bars.index.searchsorted(t))-1
        if 0<=i<len(bars):
            xx=x(i); parts.append(f'<path d="M{xx:.2f} 65 V385" stroke="#e2e8f0" opacity=".5"/><text x="{min(xx,1050):.2f}" y="{400+14*k}" fill="#e2e8f0" font-size="11">{label} {t.strftime("%H:%M")}</text>')
    parts.append('</svg>')
    path.write_text(''.join(parts),encoding='utf-8')

def build(render=False):
    parent=json.loads(PARENT.read_text(encoding='utf-8'))
    if parent['section']!=481 or parent['summary']['cases_with_close_after_clean_exit']!=2: raise ValueError('wrong parent')
    if digest(RAW/'MNQ_1m_sample.csv')!=RAW_HASHES['MNQ']: raise ValueError('source changed')
    for p in (CHRON,POI):
        if digest(p)!=parent['inputs'][p.name]: raise ValueError('parent source changed')
    data=load_symbol('MNQ')[0].set_index('timestamp_local')
    chronology={r['event_id']:r for r in read(CHRON)}; pois=read(POI)
    cases=[]
    if render: LOCAL.mkdir(parents=True,exist_ok=True)
    for c in parent['cases']:
        if not c['close_after_clean_exit']: continue
        event=c['event_id']; row=chronology[event]; decision=clock(c['decision_et'])
        history,_=select_history(data,row['trading_date'],decision)
        session=history[history.trading_date.astype(str)==row['trading_date']]
        side='high' if c['direction']=='short' else 'low'
        e,level=endpoint(session,c['penetration_et'],c['reclaim_et'],c['decision_et'],side)
        candidates=[s for s in c['swings'] if any(z['close_vs_exit']=='after' for z in s['clean_poi_order'])]
        if len(candidates)!=1 or candidates[0]['timeframe']!=1: raise ValueError('priority candidate changed')
        s=candidates[0]; pivot=clock(s['pivot_et'])
        pivot_price=float(session.loc[pivot,'low' if side=='high' else 'high'])
        z=c['clean_pois'][0]
        zones=[p for p in pois if p['event_id']==event and int(p['poi_tf'])==z['timeframe'] and p['formed_et']==z['formed_et'] and p['first_contact_available_et']==z['contact_et'] and p['first_later_directional_exit_close_et']==z['exit_et']]
        if len(zones)!=1: raise ValueError('ambiguous POI')
        # Full interval and final 30 minutes, both causal decision prefixes.
        start=min(pivot,clock(c['penetration_et'])-pd.Timedelta(minutes=1))-pd.Timedelta(minutes=10)
        names=[]
        for suffix,begin in [('sequence',start),('decision_detail',decision-pd.Timedelta(minutes=30))]:
            frame=session.loc[(session.index>=begin)&(session.index<decision)]
            name=row['trading_date']+'_'+suffix+'.svg'
            if render: chart(LOCAL/name,frame,c,level,pivot_price,zones[0],float(row['level_price']))
            names.append(dict(file=name,bars=len(frame),first_start_et=frame.index[0].isoformat(),last_available_et=(frame.index[-1]+pd.Timedelta(minutes=1)).isoformat()))
        cases.append(dict(event_id=event,endpoint_side=side,endpoint=e,local_charts=names,
            directional_pivot_et=s['pivot_et'],first_close_et=s['first_close'],
            poi_timeframe=z['timeframe'],source_protected_swing=None,stop_reference=None))
    return dict(section=482,parent_sha256=digest(PARENT),cases=cases,
        summary=dict(cases=len(cases),local_charts=sum(len(c['local_charts']) for c in cases),
            unbreached_interval_extremes=sum(c['endpoint']['interval_extreme_unbreached_through_decision'] for c in cases),
            original_penetration_is_extreme=sum(c['endpoint']['penetration_bar_is_interval_extreme'] for c in cases)),
        limitations=['Sweep-to-reclaim extreme is a geometric candidate, not a protected swing or stop rule.',
        'Only through IFVG decision, no post-decision performance or intrabar ordering. Local SVGs are excluded from git.',
        'No source-specific adjudication, no authenticated native feed; visual files generated, not independent manual visual verification.'],
        source_protected_swings_selected=0,trade_signals=0,live_orders=0)
if __name__=='__main__':
    r=build(render=True)
    if OUT.exists(): raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(r,indent=2),flush=True)
