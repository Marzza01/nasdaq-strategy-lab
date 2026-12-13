"""Section 493: observed support geometry and explicit OB boundary comparisons."""
import json
from pathlib import Path
import pandas as pd
from fede_october_trailing_alignment492 import OUT as PARENT, clock, STEP, ticks, NATIVE, MONTHS, file_hash, compare, coverage, aggregate_complete, load_symbol, digest, QUEUE, EXPECTED
from fede_october_trailing_visual491 import OUT as VISUAL, D, HASHES
from fede_2026_ifvg import detect_fvgs
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_october_trailing_support_section493_2026-12-13.json'
OB=ROOT/'FEDE_ORDER_BLOCK_PRIMARY_REVIEW_2026-12-04.md'

def lifecycle(bars,lo,hi,available,cut,step):
    if lo>=hi or available>cut:raise ValueError('Invalid zone or clock')
    b=bars.loc[(bars.index>=available)&(bars.index+step<=cut)]
    def first(mask):
        ix=b.index[mask]
        return (ix[0]+step).isoformat() if len(ix) else None
    return dict(first_contact=first(b.low.le(hi)&b.high.ge(lo)),first_far_edge=first(b.low.le(lo)),first_close_below=first(b.close.lt(lo)))
def relation(lo,hi,price):
    return 'below' if price<lo else 'above' if price>hi else 'inside_or_boundary'
def zone(lo,hi,available,one,cut,visual,stop):
    return dict(width_ticks=ticks(hi,lo),stop_relation=relation(lo,hi,stop),
        low_0939_relation=relation(lo,hi,float(one.loc[clock('09:39'),'low'])),
        low_0941_relation=relation(lo,hi,float(one.loc[clock('09:41'),'low'])),
        visual_overlap=bool(max(lo,visual[0])<min(hi,visual[1])),
        visual_edges_within_1point=bool(abs(lo-visual[0])<=1 and abs(hi-visual[1])<=1),
        lifecycle=lifecycle(one,lo,hi,available,cut,STEP))
def build():
    p=json.loads(PARENT.read_text(encoding='utf-8')); v=json.loads(VISUAL.read_text(encoding='utf-8'))
    if p['section']!=492 or digest(VISUAL)!=p['parent_sha256'] or digest(QUEUE)!=EXPECTED['queue']:raise ValueError('Parent mismatch')
    if digest(D/'frame_22.jpg')!=HASHES['frame_22.jpg']:raise ValueError('Visual evidence changed')
    if 'body only' not in OB.read_text(encoding='utf-8'):raise ValueError('OB scope changed')
    onepath=ROOT/'data/multialphas_sample/MNQ_1m_sample.csv'; tenpath=MONTHS/'cme.mnq.bars.10s.2026-10.parquet'
    for path in (onepath,tenpath):
        if file_hash(path)!=p['input_hashes'][path.name]:raise ValueError('Input changed')
    start,cut=clock('09:28'),clock('09:43'); a,b=start.tz_convert('UTC'),cut.tz_convert('UTC')
    raw=pd.read_parquet(tenpath,filters=[('ts','>=',a),('ts','<',b)])
    minute,_=aggregate_complete(raw,60); half,_=aggregate_complete(raw,30)
    d=load_symbol('MNQ')[0].set_index('timestamp_local')
    one=d.loc[(d.index>=start)&(d.index<cut),['open','high','low','close','volume']]
    parity=compare(minute,one.tz_convert('UTC'))
    if parity['matched']!=15 or any(parity['mismatches'].values()):raise ValueError('Local parity changed')
    ten=raw.set_index('ts').tz_convert('America/New_York'); half=half.tz_convert('America/New_York')
    # Approximate manual screen measurement of frame22, using stop/target line anchors.
    stop=float(v['displayed_after']['stop']); target=float(v['displayed_after']['target'])
    ystop,ytarget=554,76
    def pixel_price(y):return stop+(ystop-y)*(target-stop)/(ystop-ytarget)
    visual=(pixel_price(588),pixel_price(497))
    rows=[]
    for seconds,frame in ((60,one),(30,half),(10,ten)):
        step=pd.Timedelta(seconds=seconds)
        if not frame.index.equals(pd.date_range(start,cut,freq=step,inclusive='left')):raise ValueError('Noncontiguous bars')
        for z in detect_fvgs(frame[['open','high','low','close']].to_dict('records')):
            if z.direction!=1:continue
            t=frame.index[z.created_index]; available=t+step
            # Minute-based lifecycle only uses complete minute bars starting at/after availability;
            # native cadence below preserves subminute events without pretending minute bar ordering.
            r=zone(z.lower,z.upper,available,one,cut,visual,stop)
            r['native_cadence_lifecycle']=lifecycle(frame,z.lower,z.upper,available,cut,step)
            rows.append(dict(seconds=seconds,formed_et=available.isoformat(),**r,source_selected=None))
    blocks=[]
    # Explicit candles for comparison, not a detector or claim of causal BOS.
    for hm in ('09:33','09:38','09:40'):
        t=clock(hm); r=one.loc[t]
        if r.close>=r.open:raise ValueError('Expected opposing candle')
        for variant,lo,hi in [('body',r.close,r.open),('full_candle',r.low,r.high)]:
            blocks.append(dict(candle_start_et=t.isoformat(),boundary_variant=variant,
                available_et=(t+STEP).isoformat(),**zone(lo,hi,t+STEP,one,cut,visual,stop),source_selected=None))
    summaries=[]
    for seconds in (60,30,10):
        x=[r for r in rows if r['seconds']==seconds]
        summaries.append(dict(seconds=seconds,count=len(x),overlaps_visual=sum(r['visual_overlap'] for r in x),
          edges_within_1point=sum(r['visual_edges_within_1point'] for r in x),
          far_edge_reached=sum(bool(r['native_cadence_lifecycle']['first_far_edge']) for r in x),
          close_below=sum(bool(r['native_cadence_lifecycle']['first_close_below']) for r in x),
          contains_0941_low=sum(r['low_0941_relation']=='inside_or_boundary' for r in x)))
    return dict(section=493,parent_sha256=digest(PARENT),visual_report_sha256=digest(VISUAL),historical_ob_review_sha256=digest(OB),
        local_window=dict(start_et=start.isoformat(),cutoff_et=cut.isoformat(),minute_parity=parity),
        visual_estimate=dict(frame_offset=22,frame_sha256=HASHES['frame_22.jpg'],stop_y=ystop,target_y=ytarget,rectangle_top_y=497,rectangle_bottom_y=588,
          approximate_height_ticks=round((visual[1]-visual[0])*4,2),edge_tolerance_points=1,source_boundary_confirmed=False),
        fvg_summary=summaries,fvg_candidates=rows,ob_boundary_comparisons=blocks,
        source_support_fvg=None,source_order_block=None,source_protected_low=None,source_trailing_rule=None,
        limitations=['Screen coordinates manually approximated; one point tolerance is a comparison, not exact zone recovery.',
            'Only bullish FVGs formed in the bounded 09:28-09:43 window; not full-session POI inventory. No native 15s derived.',
            'OB body/full candle boundaries from historical lesson tested on three explicit opposing candles; no BOS-qualified OB detector.',
            'Minute lifecycle of subminute zones excludes straddling partial minute; native cadence lifecycle reported separately.',
            'No source clock, exact contract, original audio or causal structure selector certified. No trades or orders.'],trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists():raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(dict(summary=r['fvg_summary'],visual=r['visual_estimate'],blocks=r['ob_boundary_comparisons'],minute_fvgs=[x for x in r['fvg_candidates'] if x['seconds']==60]),indent=2),flush=True)
