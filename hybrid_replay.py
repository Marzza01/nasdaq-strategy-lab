"""Hybrid research only. Same-bar agreement vs AMT context gating IFVG/SMT."""
import json,pathlib
from fast_replay import fast_bars
from profile_replay import profiles
from amt_migration import migration,confirm
from smt_replay import smt,filtered
import backtest as e
ROOT=pathlib.Path(__file__).resolve().parent

def combine(a,b,regimes):
    strict=[];context=[]
    for (x,_,_),(_,y,_),r in zip(a,b,regimes,strict=True):
        strict.append((0,0,y if x==y else 0))
        context.append((0,0,y if r==y else 0))
    return strict,context

def main():
    data=ROOT/'data'/'sample'
    p=next(data.rglob('NQZ6*ticks.parquet'))
    n=fast_bars(p);s=fast_bars(next(data.rglob('ESZ6*ticks.parquet')))
    base=e.signals(n);r=migration(n,profiles(p));a=confirm(base,r);b=filtered(base,smt(n,s))
    strict,ctx=combine(a,b,r)
    for i in range(1,len(n)+1):
        assert combine(a[:i],b[:i],r[:i])==(strict[:i],ctx[:i])
    models={k:e.simulate(n,v,j) for k,v,j in [('A_migration',a,0),('B_SMT',b,1),('C_strict',strict,2),('C_context',ctx,2)]}
    report=dict(status='exploratory_seen_session_not_validation',instrument='NQZ6',date='2026-11-09',models=models,signal_counts=dict(a=sum(bool(x[0]) for x in a),b=sum(bool(x[1]) for x in b),strict=sum(bool(x[2]) for x in strict),context=sum(bool(x[2]) for x in ctx)))
    (ROOT/'reports'/'hybrid_replay.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in models.items()}},indent=2))
if __name__=='__main__':main()

