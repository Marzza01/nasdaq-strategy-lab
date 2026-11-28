"""Exploratory context filters, not verified reproductions of trader rules."""
import json,pathlib
from fast_replay import fast_bars
from profile_replay import profiles
from amt_migration import migration,confirm
from smt_replay import smt,filtered
import backtest as e
ROOT=pathlib.Path(__file__).resolve().parent

def efficiency(bars,window=20):
    out=[]
    for i,b in enumerate(bars):
        if i<window:out.append(None);continue
        closes=[x['c'] for x in bars[i-window:i+1]]
        travel=sum(abs(y-x) for x,y in zip(closes,closes[1:]))
        out.append(abs(closes[-1]-closes[0])/travel if travel else 0.0)
    return out

def higher_context(bars):
    """Only previously completed five-minute buckets; require three contiguous buckets."""
    done=[]; current=[]; bucket=None; out=[]
    for b in bars:
        minute=int(b['t'].timestamp())//60
        key=minute//5
        if key!=bucket:
            if current and len(current)==5 and [t for t,_ in current]==list(range(bucket*5,bucket*5+5)):
                done.append((bucket,current[-1][1]))
            current=[];bucket=key
        recent=done[-3:]
        side=0
        if len(recent)==3 and [t for t,_ in recent]==list(range(key-3,key)):
            a,c,d=[v for _,v in recent]
            side=1 if a<c<d else -1 if a>c>d else 0
        out.append(side)
        current.append((minute,b['c']))
    return out

def filter_a(sigs,eff):
    return [(a if x is not None and x>=.30 else 0,0,0) for (a,_,_),x in zip(sigs,eff,strict=True)]
def filter_b(sigs,ctx):
    return [(0,b if b==x else 0,0) for (_,b,_),x in zip(sigs,ctx,strict=True)]

def main():
    data=ROOT/'data'/'sample'
    p=next(data.rglob('NQZ6*ticks.parquet'))
    n=fast_bars(p);s=fast_bars(next(data.rglob('ESZ6*ticks.parquet')))
    base=e.signals(n);a=confirm(base,migration(n,profiles(p)));b=filtered(base,smt(n,s))
    eff=efficiency(n);ctx=higher_context(n)
    for i in range(1,len(n)+1):
        assert efficiency(n[:i])==eff[:i] and higher_context(n[:i])==ctx[:i]
    models={k:e.simulate(n,v,j) for k,v,j in [('A_migration',a,0),('A_migration_efficiency',filter_a(a,eff),0),('B_SMT',b,1),('B_SMT_higher_context',filter_b(b,ctx),1)]}
    report=dict(status='exploratory_seen_session_not_validation',date='2026-11-09',instrument='NQZ6',parameters=dict(efficiency_window=20,efficiency_min=.30,higher_context='three completed 5-minute closes'),counts=dict(efficiency_blocked=sum(v is not None and v<.30 for v in eff),higher_bull=ctx.count(1),higher_bear=ctx.count(-1),higher_neutral=ctx.count(0)),models=models)
    (ROOT/'reports'/'context_filters.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in models.items()}},indent=2))
if __name__=='__main__':main()

