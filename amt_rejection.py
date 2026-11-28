"""AMT rejection hypothesis: not a verified reproduction of Fabio's rules."""
import json,pathlib,statistics
from collections import Counter
import backtest as e
from profile_replay import profiles,value_area,signals as profile_signals
from fast_replay import fast_bars
ROOT=pathlib.Path(__file__).resolve().parent

def rejection(bars,histories):
    out=[];diag=Counter()
    for i,b in enumerate(bars):
        side=0
        if i>=20:
            m=int(b['t'].timestamp())//60
            hist=Counter()
            for j in range(m-20,m):hist.update(histories.get(j,{}))
            if hist and b['v']>0:
                poc,lo,hi=value_area(hist)
                if hi>lo and lo<=b['c']<=hi:
                    bull=b['l']<lo and b['c']>lo and b['h']<=hi
                    bear=b['h']>hi and b['c']<hi and b['l']>=lo
                    candidate=1 if bull else -1 if bear else 0
                    if candidate:
                        diag['reentry']+=1
                        if (b['c']-b['o'])*candidate>0 and b['d']/b['v']*candidate>=.15:
                            diag['delta_confirmed']+=1
                            if b['v']>=statistics.median(x['v'] for x in bars[i-20:i]):
                                side=candidate;diag['relative_volume_confirmed']+=1
        out.append((side,0,0))
    return out,diag

def main():
    path=next((ROOT/'data'/'sample').rglob('NQZ6*ticks.parquet'))
    b=fast_bars(path);h=profiles(path)
    r,d=rejection(b,h)
    assert all(rejection(b[:i],h)[0]==r[:i] for i in range(1,len(b)+1))
    p,_=profile_signals(b,h)
    report=dict(status='one_seen_session_not_validation',instrument='NQZ6',date='2026-11-09',parameters=dict(window=20,delta=.15,relative_volume='prior_median',value_area=.7),funnel=dict(d),models={k:e.simulate(b,s,0) for k,s in [('A_original',e.signals(b)),('A_continuation',p),('A_rejection',r)]})
    (ROOT/'reports'/'amt_rejection.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in report['models'].items()}},indent=2))
if __name__=='__main__':main()

