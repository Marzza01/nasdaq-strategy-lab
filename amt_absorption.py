"""Trade-print absorption candidate, not proof of passive resting orders or Fabio's rules."""
import json,pathlib,statistics
from collections import Counter
from fast_replay import fast_bars
from amt_migration import migration
from profile_replay import profiles
import backtest as e
ROOT=pathlib.Path(__file__).resolve().parent

def candidates(bars):
    out=[];diag=Counter()
    for i,b in enumerate(bars):
        side=0
        if i>=20 and b['v']>0:
            p=bars[i-20:i]
            span=b['h']-b['l']
            if span>0 and b['v']>=statistics.median(x['v'] for x in p):
                delta=b['d']/b['v']
                if abs(delta)>=.15:
                    diag['high_aggression']+=1
                    # Aggressive sellers fail to sustain new lows (or buyers new highs).
                    low=b['l']<min(x['l'] for x in p[-10:])
                    high=b['h']>max(x['h'] for x in p[-10:])
                    close_position=(b['c']-b['l'])/span
                    if low and delta<=-.15 and close_position>=.75 and b['c']>b['o']:
                        side=1
                    elif high and delta>=.15 and close_position<=.25 and b['c']<b['o']:
                        side=-1
                    if side:diag['candidate']+=1
        out.append((side,0,0))
    return out,diag

def main():
    path=next((ROOT/'data'/'sample').rglob('NQZ6*ticks.parquet'))
    bars=fast_bars(path);h=profiles(path)
    s,d=candidates(bars);r=migration(bars,h)
    assert all(candidates(bars[:i])[0]==s[:i] for i in range(1,len(bars)+1))
    filtered=[(a if a==q else 0,0,0) for (a,_,_),q in zip(s,r)]
    report=dict(status='seen_session_exploration_not_book_absorption',instrument='NQZ6',date='2026-11-09',parameters=dict(volume_window=20,extreme_window=10,min_delta_fraction=.15,close_recovery=.75),funnel=dict(d),models=dict(absorption_candidate=e.simulate(bars,s,0),with_migration=e.simulate(bars,filtered,0)))
    (ROOT/'reports'/'amt_absorption.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in report['models'].items()}},indent=2))
if __name__=='__main__':main()

