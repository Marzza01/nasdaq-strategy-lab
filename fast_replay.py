from datetime import datetime, timezone
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

def fast_bars(path):
    table=pq.read_table(path, columns=['ts','price','volume','bid_sz','ask_sz'])
    raw=pc.cast(pc.cast(table['ts'],pa.timestamp('s',tz=table['ts'].type.tz),safe=False),pa.int64()).to_pylist()
    price=table['price'].to_pylist()
    volume=table['volume'].to_pylist()
    bid=table['bid_sz'].to_pylist()
    ask=table['ask_sz'].to_pylist()
    out=[]
    last=None
    for s,p,v,b,a in zip(raw,price,volume,bid,ask,strict=True):
        if last is not None and s<last: raise ValueError('unordered data')
        last=s
        m=s//60
        if not 870<=m%1440<990: continue
        p=float(p); v=int(v); d=int(a)-int(b)
        if not out or out[-1]['minute']!=m:
            out.append(dict(minute=m,t=datetime.fromtimestamp(m*60,timezone.utc),o=p,h=p,l=p,c=p,v=0,d=0,pv=0.0))
        row=out[-1]; row['h']=max(row['h'],p); row['l']=min(row['l'],p); row['c']=p
        row['v']+=v; row['d']+=d; row['pv']+=p*v
    for row in out: del row['minute']
    return out

if __name__=='__main__':
    import backtest
    backtest.bars_from_ticks=fast_bars
    backtest.main()
