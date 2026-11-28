"""Exploratory causal SMT filter; engineering definition, not verified trader rules."""
import json,pathlib
from fast_replay import fast_bars
import backtest as e
from mnq_multiday import refined
ROOT=pathlib.Path(__file__).resolve().parent

def smt(nq,es):
    if len(nq)!=len(es) or any(a['t']!=b['t'] for a,b in zip(nq,es)):
        raise ValueError('unaligned markets')
    out=[]
    for i,(n,s) in enumerate(zip(nq,es)):
        if i<10:out.append(0);continue
        pn=nq[i-10:i];ps=es[i-10:i]
        bull=n['l']<min(x['l'] for x in pn) and s['l']>=min(x['l'] for x in ps)
        bear=n['h']>max(x['h'] for x in pn) and s['h']<=max(x['h'] for x in ps)
        out.append(1 if bull and not bear else -1 if bear and not bull else 0)
    return out

def filtered(signals,div):
    out=[]
    for i,(_,b,_) in enumerate(signals):
        recent=[x for x in div[max(0,i-4):i+1] if x]
        out.append((0,b if recent and recent[-1]==b else 0,0))
    return out

def main():
    data=ROOT/'data'/'sample'
    n=fast_bars(next(data.rglob('NQZ6*ticks.parquet')))
    s=fast_bars(next(data.rglob('ESZ6*ticks.parquet')))
    d=smt(n,s)
    b=e.signals(n);r=refined(n)
    for i in range(1,len(n)+1):
        assert smt(n[:i],s[:i])==d[:i]
        assert filtered(b[:i],d[:i])==filtered(b,d)[:i]
    models={k:e.simulate(n,v,1) for k,v in [('baseline',b),('baseline_smt',filtered(b,d)),('refined',r),('refined_smt',filtered(r,d))]}
    report=dict(status='one_previously_seen_session_exploratory',date='2026-11-09',instrument='NQZ6',reference='ESZ6',minutes=len(n),parameters={'lookback':10,'confirmation_window':5},bull=d.count(1),bear=d.count(-1),models=models)
    (ROOT/'reports'/'smt_replay.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in models.items()}},indent=2))
if __name__=='__main__':main()

