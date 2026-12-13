"""Section 492: source replay alignment candidates and causal structure comparators."""
from pathlib import Path
import json
import pandas as pd
from fede_october_trailing_visual491 import OUT as PARENT, ticks
from fede_october_native_data414 import PUBLIC as NATIVE, MONTHS, file_hash, compare, coverage
from fede_2026_subminute_coverage import aggregate_complete
from fede_full_session_data import load_symbol
from fede_protected_swing_source_crosswalk476 import digest, QUEUE, EXPECTED
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_october_trailing_alignment_section492_2026-12-13.json'
STEP=pd.Timedelta(minutes=1)
def clock(hm):return pd.Timestamp('2026-10-02 '+hm,tz='America/New_York')
def observations(bars,price,available,cutoff,step,side):
    if side not in ('high','low') or available>cutoff:raise ValueError('Invalid observation')
    b=bars.loc[(bars.index>=available)&(bars.index+step<=cutoff)]
    def first(mask):
        ix=b.index[mask]
        return (ix[0]+step).isoformat() if len(ix) else None
    return dict(first_strict_wick=first(b.high.gt(price) if side=='high' else b.low.lt(price)),
        first_strict_close=first(b.close.gt(price) if side=='high' else b.close.lt(price)),
        first_equal_touch=first(b.high.eq(price) if side=='high' else b.low.eq(price)))
def build():
    p=json.loads(PARENT.read_text(encoding='utf-8'))
    native=json.loads(NATIVE.read_text(encoding='utf-8'))
    if p['section']!=491 or p['chart']['displayed_date']!='2026-10-02' or digest(QUEUE)!=EXPECTED['queue']:raise ValueError('Parent changed')
    onepath=ROOT/'data/multialphas_sample/MNQ_1m_sample.csv'
    tenpath=MONTHS/'cme.mnq.bars.10s.2026-10.parquet'
    for path in (onepath,tenpath):
        if file_hash(path)!=native['source_files'][path.name]:raise ValueError('Input changed')
    start,cut=clock('08:30'),clock('09:43')
    a,b=start.tz_convert('UTC'),cut.tz_convert('UTC')
    raw=pd.read_parquet(tenpath,filters=[('ts','>=',a),('ts','<',b)])
    minute,_=aggregate_complete(raw,60)
    thirty,_=aggregate_complete(raw,30)
    data=load_symbol('MNQ')[0].set_index('timestamp_local')
    one=data.loc[(data.index>=start)&(data.index<cut)]
    one_utc=one.tz_convert('UTC')
    parity=compare(minute,one_utc)
    if not coverage(raw.set_index('ts'),a,b,10)['complete'] or len(one)!=73 or any(parity['mismatches'][k] for k in ('open','high','low','close')) or parity['left_only'] or parity['right_only']:raise ValueError('Incomplete or differing archive')
    j=minute.join(one_utc,lsuffix='_10s',rsuffix='_1m')
    volume_disagreements=[dict(bar_start_et=t.tz_convert('America/New_York').isoformat(),delta=int(r.volume_10s-r.volume_1m)) for t,r in j.loc[j.volume_10s!=j.volume_1m].iterrows()]
    ten=raw.set_index('ts').tz_convert('America/New_York')
    thirty=thirty.tz_convert('America/New_York')
    # Visual latest candle start inferred from x-axis spacing. Not authenticated replay clock.
    anchors=[]
    for frame,hm,quote in [(4,'09:39','31124.50'),(10,'09:41','31127.75'),(16,'09:42','31146.75'),(22,'09:42','31146.75'),(28,'09:42','31146.75'),(34,'09:42','31146.75')]:
        t=clock(hm);bar=one.loc[t]
        anchors.append(dict(frame_offset=frame,candidate_bar_start_et=t.isoformat(),candidate_available_et=(t+STEP).isoformat(),
            quote_minus_minute_close_ticks=ticks(quote,bar.close),quote_within_minute_range=bool(bar.low<=float(quote)<=bar.high)))
    refs=[]
    for hm,side in [('09:35','high'),('09:37','high'),('09:39','low'),('09:41','low')]:
        t=clock(hm); price=float(one.loc[t,side])
        left,right=one.loc[t-STEP,side],one.loc[t+STEP,side]
        strict=bool(price>max(left,right) if side=='high' else price<min(left,right))
        confirmed=t+2*STEP if strict else None
        ref=dict(bar_start_et=t.isoformat(),side=side,strict_width_one=strict,
            pivot_available_et=confirmed.isoformat() if confirmed is not None else None,
            stop_minus_reference_ticks=ticks(p['displayed_after']['stop'],price) if side=='low' else None,
            observations_from_reference_bar_close={str(s):observations(frame,price,t+STEP,cut,pd.Timedelta(seconds=s),side) for s,frame in [(10,ten),(30,thirty),(60,one)]},
            observations_after_pivot_confirmation=observations(one,price,confirmed,cut,STEP,side) if confirmed is not None else None)
        refs.append(ref)
    return dict(section=492,parent_sha256=digest(PARENT),native_report_sha256=digest(NATIVE),
        input_hashes={path.name:file_hash(path) for path in (onepath,tenpath)},queue_sha256=digest(QUEUE),
        window=dict(start_et=start.isoformat(),cutoff_et=cut.isoformat(),candidate_clock_only=True),
        coverage=dict(ten_seconds=coverage(raw.set_index('ts'),a,b,10),thirty_seconds=coverage(thirty.tz_convert('UTC'),a,b,30),minute_parity=parity,volume_disagreements=volume_disagreements),
        visual_anchors=anchors,structural_references=refs,
        source_contract_identity_confirmed=False,source_clock_confirmed=False,source_structural_reference=None,source_protected_low=None,source_stop_buffer=None,
        limitations=['Window inferred from sampled chart time labels, not authenticated source clock; generic MNQ archives are not proof of exact MNQZ2026 contract identity.',
            'Frame quotes are UI observations, not necessarily completed candle closes. Repeated frames are not independent samples.',
            'Strict width-one pivots and threshold observations are engineering comparators, not source selections. A break after the reference bar close may precede pivot confirmation; both clocks kept separate.',
            'No observations beyond candidate decision cutoff; 10s vendor receive-time bars do not establish exchange event sequence or native 15s.',
            'No new price publication apart from prior UI labels; no fills or live orders inferred.'],
        trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists():raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(dict(coverage=r['coverage'],anchors=r['visual_anchors'],refs=r['structural_references']),indent=2),flush=True)
