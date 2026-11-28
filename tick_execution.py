"""Chronological tick execution, with explicit estimated fills; no quote data."""
import pathlib,json
from bisect import bisect_left
from datetime import datetime,timezone
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import backtest as e
from fast_replay import fast_bars
import profile_replay as pr
ROOT=pathlib.Path(__file__).resolve().parent

def execute(bars,sigs,k,times,prices):
    trades=[]; i=0
    while i<len(bars)-1:
        side=sigs[i][k]
        if not side: i+=1; continue
        start=int(bars[i+1]['t'].timestamp())*10**9
        end=int(bars[min(i+15,len(bars)-1)]['t'].timestamp()+60)*10**9
        j=bisect_left(times,start); limit=bisect_left(times,end)
        if j>=limit: i+=1; continue
        entry=prices[j]+side*e.SLIP
        stop=entry-side*e.STOP; target=entry+side*e.TARGET
        reason='time_or_session'; q=limit-1; raw=prices[q]
        for n in range(j+1,limit):
            p=prices[n]
            if (p-stop)*side<=0:
                q=n; raw=p; reason='stop'; break
            if (p-target)*side>=0:
                q=n; raw=target; reason='target'; break
        net=round((raw-side*e.SLIP-entry)*side*e.POINT-e.COST,2)
        trades.append(dict(signal=bars[i]['t'].isoformat(),entry_ns=times[j],exit_ns=times[q],entry_price=entry,exit_price=raw-side*e.SLIP,side=side,reason=reason,net=net))
        while i<len(bars) and int(bars[i]['t'].timestamp())*10**9<=times[q]: i+=1
    pnl=peak=dd=0
    for r in trades:
        pnl+=r['net']; peak=max(peak,pnl); dd=max(dd,peak-pnl)
    return dict(trades=len(trades),wins=sum(r['net']>0 for r in trades),net_usd=round(pnl,2),closed_drawdown_usd=round(dd,2),ledger=trades)

def main():
    path=next((ROOT/'data'/'sample').rglob('NQZ6*ticks.parquet'))
    bars=fast_bars(path); baseline=e.signals(bars); prof,_=pr.signals(bars,pr.profiles(path))
    hybrid=[(0,0,a[0] if a[0]==b[1] else 0) for a,b in zip(prof,baseline)]
    t=pq.read_table(path,columns=['ts','price'])
    times=pc.cast(t['ts'],pa.int64()).to_pylist(); prices=t['price'].to_pylist()
    assert all(a<=b for a,b in zip(times,times[1:]))
    models={name:execute(bars,s,k,times,prices) for name,s,k in [('A_original',baseline,0),('B_original',baseline,1),('C_original',baseline,2),('A_profile',prof,0),('C_profile',hybrid,2)]}
    for m in models.values():
        for r in m['ledger']:
            assert r['entry_ns']<r['exit_ns']
            assert int(datetime.fromisoformat(r['signal']).timestamp()+60)*10**9<=r['entry_ns']
    report=dict(status='exploratory_same_session_trade_prints_not_quote_fills',instrument='NQZ6',date='2026-11-09',source_rows=len(times),models=models)
    (ROOT/'reports'/'tick_execution.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in models.items()}},indent=2))
if __name__=='__main__':main()

