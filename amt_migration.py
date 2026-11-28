"""Experimental value migration, not Fabio's proprietary rules."""
import json,pathlib
from collections import Counter
from fast_replay import fast_bars
from profile_replay import profiles,value_area
import backtest as e
ROOT=pathlib.Path(__file__).resolve().parent

def migration(bars,histories):
    out=[]
    for i,b in enumerate(bars):
        side=0
        if i>=20:
            m=int(b['t'].timestamp())//60
            windows=[]
            for start in (m-20,m-10):
                hist=Counter()
                for j in range(start,start+10):
                    if not histories.get(j):break
                    hist.update(histories[j])
                else:
                    windows.append(value_area(hist))
            if len(windows)==2:
                old,new=windows
                if all(n>o for o,n in zip(old,new)):side=1
                elif all(n<o for o,n in zip(old,new)):side=-1
        out.append(side)
    return out

def confirm(sig,regimes):
    if len(sig)!=len(regimes):raise ValueError('length mismatch')
    return [(a if a==r else 0,0,0) for (a,b,c),r in zip(sig,regimes)]

def main():
    path=next((ROOT/'data'/'sample').rglob('NQZ6*ticks.parquet'))
    b=fast_bars(path);h=profiles(path)
    r=migration(b,h);s=e.signals(b);f=confirm(s,r)
    assert all(migration(b[:i],h)==r[:i] for i in range(1,len(b)+1))
    report=dict(status='exploratory_seen_session',date='2026-11-09',instrument='NQZ6',parameters=dict(windows_minutes=10,comparison='strict shift of POC VAH VAL'),regimes=dict(up=r.count(1),down=r.count(-1),neutral=r.count(0)),models=dict(original=e.simulate(b,s,0),migration_filtered=e.simulate(b,f,0)))
    (ROOT/'reports'/'amt_migration.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in report['models'].items()}},indent=2))
if __name__=='__main__':main()

