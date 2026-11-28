"""Fixed hypotheses; continuous MNQ OHLCV, no bid/ask delta; B only."""
import json, pathlib
from datetime import datetime,timezone
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import backtest as engine

ROOT=pathlib.Path(__file__).resolve().parent

def load():
    days={}; total=0
    for f in sorted((ROOT/'data'/'mnq').glob('*.parquet')):
        t=pq.read_table(f)
        total+=len(t)
        sec=pc.cast(pc.cast(t['ts'],pa.timestamp('s',tz='UTC'),safe=False),pa.int64()).to_pylist()
        cols=[t[k].to_pylist() for k in ('open','high','low','close','volume')]
        last=-1
        for s,o,h,l,c,v in zip(sec,*cols,strict=True):
            if s<=last: raise ValueError('duplicate or unordered 10s bar')
            last=s
            if not (l<=min(o,c)<=max(o,c)<=h and v>=0): raise ValueError('invalid OHLCV')
            if not 810<=s%86400//60<990: continue
            dt=datetime.fromtimestamp(s,timezone.utc)
            if dt.weekday()>=5: continue
            start=810 if dt.month<11 else 870
            if not start<=s%86400//60<start+120: continue
            d=days.setdefault(dt.date().isoformat(),{})
            m=s//60
            if m not in d: d[m]=dict(t=dt.replace(second=0),o=o,h=h,l=l,c=c,v=0,d=0,pv=0)
            b=d[m]; b['h']=max(b['h'],h); b['l']=min(b['l'],l); b['c']=c; b['v']+=v
            b['pv']+=c*v
    good={}
    for day,d in days.items():
        if len(d)==120 and max(d)-min(d)==119: good[day]=list(d.values())
    return good,total,sorted(set(days)-set(good))

def refined(bars):
    gaps=[]; pending=[]; sweep={1:-100,-1:-100}; out=[]
    for i,b in enumerate(bars):
        signal=0
        if i>=10:
            lo=min(x['l'] for x in bars[i-10:i]); hi=max(x['h'] for x in bars[i-10:i])
            if b['l']<lo and b['c']>lo: sweep[1]=i
            if b['h']>hi and b['c']<hi: sweep[-1]=i
        keep=[]
        for j,side,lo,hi in pending:
            if i-j>8: continue
            if side==1 and b['c']<lo or side==-1 and b['c']>hi: continue
            if b['l']<=hi and b['h']>=lo and (b['c']>hi if side==1 else b['c']<lo):
                signal=side if signal in (0,side) else 0
            else: keep.append((j,side,lo,hi))
        pending=keep; keep=[]
        for j,side,lo,hi in gaps:
            if i-j>30: continue
            inv=(side==1 and b['c']<lo) or (side==-1 and b['c']>hi)
            if inv:
                if 0<=i-sweep[-side]<=10: pending.append((i,-side,lo,hi))
            else: keep.append((j,side,lo,hi))
        gaps=keep
        if i>=2:
            old=bars[i-2]
            if b['l']>old['h']: gaps.append((i,1,old['h'],b['l']))
            elif b['h']<old['l']: gaps.append((i,-1,b['h'],old['l']))
        out.append((0,signal,0))
    return out

def summarize(rows):
    pnl=peak=draw=0; trades=wins=0
    for row in rows:
        for t in row['ledger']:
            net=t['net']; pnl+=net; peak=max(peak,pnl); draw=max(draw,peak-pnl); trades+=1; wins+=net>0
    return dict(sessions=len(rows),trades=trades,wins=wins,net_usd=round(pnl,2),drawdown_closed_usd=round(draw,2))

def main():
    engine.POINT=2.0; engine.COST=1.50; engine.SLIP=.25
    days,total,excluded=load()
    results={k:[] for k in ('baseline','sweep_inversion_retest')}
    for day,bars in sorted(days.items()):
        a=engine.signals(bars); b=refined(bars)
        assert all(refined(bars[:i])==b[:i] for i in (1,20,60,119))
        for name,s in zip(results,(a,b)):
            row=engine.simulate(bars,s,1); row['date']=day; results[name].append(row)
    summary={name:{'sep_oct_development':summarize([r for r in rows if r['date']<'2026-11-01']),'november_temporal_check':summarize([r for r in rows if r['date']>='2026-11-01'])} for name,rows in results.items()}
    report=dict(status='exploratory_continuous_ohlcv_not_verified_fills',source_rows=total,sessions=len(days),excluded=excluded,fees_round_trip_usd=engine.COST,slippage_points_each_side=engine.SLIP,stop_points=engine.STOP,target_points=engine.TARGET,summary=summary,details=results)
    (ROOT/'reports'/'mnq_multiday.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='details'},indent=2))
if __name__=='__main__': main()


