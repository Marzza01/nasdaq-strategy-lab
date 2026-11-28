"""Fixed SMT rules on five independent OHLCV sessions; adjusted prices, estimated execution."""
import io,zipfile,pathlib,json,hashlib
from datetime import timezone,timedelta
import pyarrow.parquet as pq
import backtest as e
import mnq_multiday as m
from smt_replay import smt,filtered
ROOT=pathlib.Path(__file__).resolve().parent

def paired(raw,day):
    result={k:[] for k in ('MNQ','NQ','ES')}
    for r in raw:
        t=r['timestamp'];sym=r['symbol']
        if sym not in result or not 570<=t.hour*60+t.minute<690:continue
        if t.date().isoformat()!=day:raise ValueError('wrong date')
        o,h,l,c,v=[float(r[x]) for x in ('open','high','low','close','volume')]
        if not l<=min(o,c)<=max(o,c)<=h or v<0:raise ValueError('invalid OHLCV')
        result[sym].append(dict(t=t.replace(tzinfo=timezone(timedelta(hours=-4))).astimezone(timezone.utc),o=o,h=h,l=l,c=c,v=v,d=0,pv=c*v))
    for b in result.values():
        b.sort(key=lambda x:x['t'])
        if len(b)!=120 or any((y['t']-x['t']).total_seconds()!=60 for x,y in zip(b,b[1:])):raise ValueError('incomplete session')
    if any(a['t']!=b['t'] for a,b in zip(result['MNQ'],result['NQ'])):raise ValueError('unaligned execution market')
    return result

def main():
    path=ROOT/'data'/'marketparquet'/'sample.zip'
    rows={k:[] for k in ('baseline','baseline_smt','refined','refined_smt')}
    old=(e.POINT,e.COST,e.SLIP)
    try:
        e.POINT,e.COST,e.SLIP=2.0,1.50,.25
        with zipfile.ZipFile(path) as z:
            for f in sorted(z.namelist()):
                if not (f.startswith('by_date/futures_1min/') and f.endswith('.parquet')):continue
                day=pathlib.PurePosixPath(f).stem
                r=paired(pq.read_table(io.BytesIO(z.read(f))).to_pylist(),day)
                b=r['MNQ'];d=smt(r['NQ'],r['ES'])
                a=e.signals(b);c=m.refined(b)
                for k,s in zip(rows,(a,filtered(a,d),c,filtered(c,d))):
                    res=e.simulate(b,s,1);res['date']=day;rows[k].append(res)
    finally:e.POINT,e.COST,e.SLIP=old
    report=dict(status='exploratory_cross_session_not_blind_holdout',source='MarketParquet public ratio-adjusted sample',source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),instrument='MNQ',reference='NQ and ES',sessions=len(rows['baseline']),parameters=dict(lookback=10,confirmation_window=5,round_trip_fee=1.5,slippage_points=.25),summary={k:m.summarize(v) for k,v in rows.items()},details=rows)
    (ROOT/'reports'/'smt_april.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='details'},indent=2))
if __name__=='__main__':main()

