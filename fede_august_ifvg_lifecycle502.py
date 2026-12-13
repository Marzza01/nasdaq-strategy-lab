"""Section 502: causal post-inversion lifecycle; explicit selected gap, no source expiry."""
from pathlib import Path
from datetime import timedelta
from hashlib import sha256
import json
from fede_structure_liquidity_poi_tool import clock
from fede_2026_ifvg import detect_fvgs
from fede_day17_19_execution_review import ticks
from fede_m2_sequence416 import case, review as legacy
from fede_august_trigger_clock501 import OUT as PARENT
from fede_local_journal_store import digest
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_august_ifvg_lifecycle_section502_2026-12-13.json'
STEP=timedelta(minutes=1)

def lifecycle(bars,cut,formation,side):
    """All observations become available at completed minute end, not intrabar."""
    cut,formation=clock(cut),clock(formation)
    if type(side) is not int or side not in (-1,1) or not bars:raise ValueError('Explicit side and prefix required')
    start=clock(bars[0]['timestamp'])
    if start+len(bars)*STEP!=cut:raise ValueError('Exact completed prefix required')
    data=[]
    for i,b in enumerate(bars):
        t=clock(b['timestamp'])
        if t!=start+i*STEP:raise ValueError('Noncontiguous prefix')
        o,h,l,c=(ticks(b[k]) for k in ('open','high','low','close'))
        if not l<=min(o,c)<=max(o,c)<=h:raise ValueError('Invalid OHLC')
        data.append(dict(open=o,high=h,low=l,close=c))
    g=next((g for g in detect_fvgs(data) if start+g.created_index*STEP==formation and g.direction==-side),None)
    if g is None:raise ValueError('Selected opposing FVG absent')
    lo,hi=int(g.lower),int(g.upper)
    near,far=(hi,lo) if side==1 else (lo,hi)
    at=lambda i:(start+(i+1)*STEP).isoformat()
    first=next((i for i in range(g.created_index+1,len(data)) if side*(data[i]['close']-near)>0),None)
    identity=digest(dict(formation=formation.isoformat(),side=side,lower_ticks=lo,upper_ticks=hi))
    result=dict(gap_geometry_sha256=identity,formation=formation.isoformat(),available_at=at(g.created_index),
        cut=cut.isoformat(),width_ticks=hi-lo,side=side,first_inversion_close=at(first) if first is not None else None,
        post_inversion_bars=[],first_overlap=None,first_far_threshold_reached=None,first_far_edge_contact=None,first_far_strict_wick=None,first_reverse_close=None,
        first_reinversion_close=None,source_expiry=None,source_reentry_valid=None,intrabar_order_resolved=False)
    reverse=False
    for i in range(first+1 if first is not None else len(data),len(data)):
        b=data[i];t=at(i)
        extreme=b['low'] if side==1 else b['high']
        overlap=b['low']<=hi and b['high']>=lo
        far_touch=side*(extreme-far)<=0
        far_wick=side*(extreme-far)<0
        reverse_close=side*(b['close']-far)<0
        signal_close=side*(b['close']-near)>0
        close_state='signal_side' if signal_close else 'original_side' if reverse_close else 'inside_or_boundary'
        for name,ok in [('first_overlap',overlap),('first_far_threshold_reached',far_touch),('first_far_edge_contact',b['low']<=far<=b['high']),('first_far_strict_wick',far_wick),('first_reverse_close',reverse_close)]:
            if ok and result[name] is None:result[name]=t
        if reverse and signal_close and result['first_reinversion_close'] is None:result['first_reinversion_close']=t
        reverse=reverse or reverse_close
        result['post_inversion_bars'].append(dict(available_at=t,overlap=overlap,far_threshold_reached=far_touch,
            strict_wick_beyond_far=far_wick,close_state=close_state,
            far_edge_contact=b["low"]<=far<=b["high"],full_range_return=b["low"]<=lo and b["high"]>=hi,far_threshold_without_overlap=far_touch and not overlap))
    result['post_inversion_count']=len(result['post_inversion_bars'])
    result['state']='unobserved' if first is None else 'first_close_at_cut' if not result['post_inversion_bars'] else 'historical'
    result['execution_authorized']=False
    return result

def build():
    p=json.loads(PARENT.read_text(encoding='utf-8'))
    if p['section']!=501:raise ValueError('Parent changed')
    rows=[]
    for sym in ('NQ','MNQ'):
        q=case(sym,170)
        full=legacy(**q)
        for n in (166,167,168,169,170):
            bars=q['bars'][:n];cut=clock(bars[-1]['timestamp'])+STEP
            r=lifecycle(bars,cut,q['selection']['trigger_bar'],q['side'])
            old=next(x['review']['timing'] for x in p['m2_clock_comparisons'] if x['instrument']==sym and x['completed_minutes']==n)
            if old['strict_close_at']!=r['first_inversion_close'] or old['cut']!=r['cut']:raise ValueError('Prior clock mismatch')
            rows.append(dict(instrument=sym,completed_minutes=n,lifecycle=r))
        if rows[-1]['lifecycle']['first_inversion_close']!=full['chronology']['close']:raise ValueError('Legacy mismatch')
    latest=[x['lifecycle'] for x in rows if x['completed_minutes']==170]
    return dict(section=502,parent_sha256=sha256(PARENT.read_bytes()).hexdigest(),rows=rows,
        summary=dict(rows=len(rows),distinct_exposed_cases=1,full_return_after_inversion=sum(any(b['full_range_return'] for b in r['post_inversion_bars']) for r in latest),
            reverse_close_observed=sum(r['first_reverse_close'] is not None for r in latest),
            reinversion_observed=sum(r['first_reinversion_close'] is not None for r in latest)),
        limitations=['NQ/MNQ are correlated archives, not independent cases. Only selected August 19 M2 gap and bounded cutoffs.',
            'A far-threshold crossing without overlap is not an observed touch; OHLC cannot establish intrabar sequence.',
            'Retest, opposite-side close and renewed strict close are descriptive, not source-certified expiry or reuse rules.',
            'No source labels, executions, data purchase or changes to existing review outputs.'],source_model_certified=False,
        execution_authorized=False,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    with OUT.open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
    print(r['summary'],flush=True)
