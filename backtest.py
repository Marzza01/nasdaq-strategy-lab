"""Experimental NQ proxies, not verified reproductions of either trader."""
import pathlib, json, statistics, unittest
from datetime import timezone
import pyarrow.parquet as pq

ROOT=pathlib.Path(__file__).resolve().parent
STOP=20.0
TARGET=30.0
SLIP=0.25
COST=5.0
POINT=20.0

def bars_from_ticks(path):
    table=pq.read_table(path,columns=['ts','price','volume','bid_sz','ask_sz'])
    result=[]
    for batch in table.to_batches(max_chunksize=65536):
        for r in batch.to_pylist():
            t=r['ts'].replace(second=0,microsecond=0)
            p=float(r['price']); v=int(r['volume'])
            d=int(r['ask_sz'])-int(r['bid_sz'])
            if not result or result[-1]['t']!=t:
                if result and t<result[-1]['t']: raise ValueError('unordered timestamps')
                result.append(dict(t=t,o=p,h=p,l=p,c=p,v=0,d=0,pv=0.0))
            b=result[-1]; b['h']=max(b['h'],p); b['l']=min(b['l'],p); b['c']=p
            b['v']+=v; b['d']+=d; b['pv']+=p*v
    return [b for b in result if (14,30)<=(b['t'].hour,b['t'].minute)<(16,30)]

def signals(bars):
    out=[]; gaps=[]; pv=vol=0
    for i,b in enumerate(bars):
        pv+=b['pv']; vol+=b['v']; vwap=pv/vol if vol else b['c']
        a=f=0
        if i>=20:
            prev=bars[i-20:i]
            if b['v']>=statistics.median(x['v'] for x in prev) and b['v']:
                ratio=b['d']/b['v']
                if ratio>=.15 and b['c']>vwap and b['c']>b['o']: a=1
                elif ratio<=-.15 and b['c']<vwap and b['c']<b['o']: a=-1
        # Previously formed three-bar gaps, invalidation by close through far edge.
        keep=[]
        for j,side,lo,hi in gaps:
            if i-j>30: continue
            if side==1 and b['c']<lo: f=-1 if not f else f
            elif side==-1 and b['c']>hi: f=1 if not f else f
            else: keep.append((j,side,lo,hi))
        gaps=keep
        if i>=2:
            old=bars[i-2]
            if b['l']>old['h']: gaps.append((i,1,old['h'],b['l']))
            elif b['h']<old['l']: gaps.append((i,-1,b['h'],old['l']))
        out.append((a,f,a if a==f else 0))
    return out

def simulate(bars,sigs,k):
    trades=[]; i=0
    while i<len(bars)-1:
        side=sigs[i][k]
        if not side: i+=1; continue
        j=i+1; entry=bars[j]['o']+side*SLIP
        stop=entry-side*STOP; target=entry+side*TARGET
        for q in range(j,min(j+15,len(bars))):
            b=bars[q]
            stop_hit=b['l']<=stop if side==1 else b['h']>=stop
            target_hit=b['h']>=target if side==1 else b['l']<=target
            if stop_hit:
                raw=min(stop,b['o']) if side==1 else max(stop,b['o']); reason='stop'; break
            if target_hit: raw=target; reason='target'; break
        else: raw=bars[q]['c']; reason='time_or_session'
        exit_price=raw-side*SLIP
        net=(exit_price-entry)*side*POINT-COST
        trades.append(dict(signal=bars[i]['t'].isoformat(),entry=bars[j]['t'].isoformat(),exit=bars[q]['t'].isoformat(),side=side,net=round(net,2),reason=reason))
        i=q+1
    equity=peak=draw=0
    for t in trades:
        equity+=t['net']; peak=max(peak,equity); draw=max(draw,peak-equity)
    return dict(trades=len(trades),net_usd=round(equity,2),max_drawdown_usd=round(draw,2),wins=sum(t['net']>0 for t in trades),ledger=trades)

def main():
    path=next((ROOT/'data'/'sample').rglob('NQZ6*ticks.parquet'))
    bars=bars_from_ticks(path); sig=signals(bars)
    assert len(bars)==120, len(bars)
    assert all(signals(bars[:i])==sig[:i] for i in range(1,len(bars)+1))
    report=dict(status='one_session_exploratory_not_validated',instrument='NQZ6',date='2026-11-09',session_utc='14:30-16:30',bars=len(bars),source_rows=pq.ParquetFile(path).metadata.num_rows,assumptions=dict(stop_points=STOP,target_points=TARGET,slippage_points_per_side=SLIP,round_trip_fee_usd=COST,point_value_usd=POINT),models={name:simulate(bars,sig,k) for k,name in enumerate(['A_order_flow_proxy','B_ifvg_invalidation_proxy','C_same_bar_agreement'])})
    for m in report['models'].values():
        assert all(t['signal']<t['entry']<=t['exit'] for t in m['ledger'])
    (ROOT/'reports'/'initial.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in report['models'].items()}},indent=2))
if __name__=='__main__': main()

