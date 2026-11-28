"""Independent public OHLCV check. Ratio-adjusted bars; not actual fills."""
import io,zipfile,pathlib,json,hashlib
from datetime import timezone,timedelta
import pyarrow.parquet as pq
import mnq_multiday as m
import backtest as e
ROOT=pathlib.Path(__file__).resolve().parent

def main():
    e.POINT=2.0; e.COST=1.50; e.SLIP=.25
    path=ROOT/'data'/'marketparquet'/'sample.zip'
    rows={k:[] for k in ('baseline','sweep_inversion_retest')}
    with zipfile.ZipFile(path) as z:
        for f in sorted(z.namelist()):
            if not (f.startswith('by_date/futures_1min/') and f.endswith('.parquet')):continue
            raw=pq.read_table(io.BytesIO(z.read(f))).to_pylist()
            b=[]
            for r in raw:
                t=r['timestamp']
                if r['symbol']!='MNQ' or not (570<=t.hour*60+t.minute<690):continue
                o,h,l,c,v=[float(r[x]) for x in ('open','high','low','close','volume')]
                if not l<=min(o,c)<=max(o,c)<=h or v<0:raise ValueError('invalid bar')
                b.append(dict(t=t.replace(tzinfo=timezone(timedelta(hours=-4))).astimezone(timezone.utc),o=o,h=h,l=l,c=c,v=v,d=0,pv=c*v))
            b.sort(key=lambda x:x['t'])
            assert len(b)==120 and all((y['t']-x['t']).total_seconds()==60 for x,y in zip(b,b[1:])),(f,len(b))
            for name,s in zip(rows,(e.signals(b),m.refined(b))):
                res=e.simulate(b,s,1);res['date']=b[0]['t'].date().isoformat();rows[name].append(res)
    out=dict(status='independent_ohlcv_exploratory_ratio_adjusted',source='MarketParquet public sample',source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),sessions=len(rows['baseline']),summary={k:m.summarize(v) for k,v in rows.items()},details=rows)
    (ROOT/'reports'/'april_independent.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k!='details'},indent=2))
if __name__=='__main__': main()


