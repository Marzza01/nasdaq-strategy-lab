"""Exploratory AMT proxy using actual NQ executed volume by price.
Not a reproduction of proprietary tools. No resting book or absorption inference.
Fixed engineering parameters, single previously inspected day, no validation.
"""
import json,pathlib,statistics
from collections import Counter,deque
from datetime import datetime,timezone
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import backtest as engine
from fast_replay import fast_bars
ROOT=pathlib.Path(__file__).resolve().parent

def profiles(path):
    t=pq.read_table(path,columns=['ts','price','volume'])
    secs=pc.cast(pc.cast(t['ts'],pa.timestamp('s',tz='UTC'),safe=False),pa.int64()).to_pylist()
    result={}
    for s,p,v in zip(secs,t['price'].to_pylist(),t['volume'].to_pylist(),strict=True):
        m=s//60
        if 850<=m%1440<990:
            h=result.setdefault(m,Counter())
            h[round(float(p)/2)*2]+=int(v)
    return result

def value_area(hist):
    poc=min(hist,key=lambda p:(-hist[p],p))
    lo=hi=poc; total=hist[poc]; goal=sum(hist.values())*.7
    while total<goal and (lo>min(hist) or hi<max(hist)):
        left=hist.get(lo-2,0) if lo>min(hist) else -1
        right=hist.get(hi+2,0) if hi<max(hist) else -1
        if right>left: hi+=2; total+=max(right,0)
        else: lo-=2; total+=max(left,0)
    return poc,lo,hi

def signals(bars,histories):
    out=[]; diag=Counter()
    for i,b in enumerate(bars):
        a=0
        if i>=20:
            m=int(b['t'].timestamp())//60
            hist=Counter()
            for j in range(m-20,m): hist.update(histories.get(j,{}))
            if hist and b['v']:
                poc,lo,hi=value_area(hist)
                side=1 if b['c']>hi else -1 if b['c']<lo else 0
                if side:
                    diag['outside_value']+=1
                    boundary=hi if side==1 else lo
                    near=b['l']<=boundary+4 if side==1 else b['h']>=boundary-4
                    nodes=[p for p in hist if abs(p-boundary)<=6 and hist[p]<hist.get(p-2,0) and hist[p]<hist.get(p+2,0)]
                    if near and nodes:
                        diag['location_lvn']+=1
                        ratio=b['d']/b['v']
                        if ratio*side>=.15 and b['v']>=statistics.median(x['v'] for x in bars[i-20:i]):
                            a=side; diag['aggression_confirmed']+=1
        out.append((a,0,0))
    return out,diag

def main():
    path=next((ROOT/'data'/'sample').rglob('NQZ6*ticks.parquet'))
    bars=fast_bars(path); hist=profiles(path)
    assert sum(sum(hist[int(b['t'].timestamp())//60].values()) for b in bars)==sum(b['v'] for b in bars)
    sig,diag=signals(bars,hist)
    for i in (20,40,60,80,100,119):
        cutoff=int(bars[i]['t'].timestamp())//60
        assert signals(bars[:i],{k:v for k,v in hist.items() if k<cutoff})[0]==sig[:i]
    baseline=engine.signals(bars)
    hybrid=[(0,0,a[0] if a[0]==b[1] else 0) for a,b in zip(sig,baseline)]
    report=dict(status='exploratory_one_previously_seen_session',instrument='NQZ6',date='2026-11-09',source_rows=pq.ParquetFile(path).metadata.num_rows,parameters=dict(profile_window_minutes=20,bin_points=2,value_area=.7,location_tolerance_points=4,delta_fraction=.15),funnel=dict(diag),models={'baseline_A':engine.simulate(bars,baseline,0),'A_profile_proxy':engine.simulate(bars,sig,0),'C_profile_ifvg_agreement':engine.simulate(bars,hybrid,2)})
    (ROOT/'reports'/'profile_replay.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in report['models'].items()}},indent=2))
if __name__=='__main__':main()


