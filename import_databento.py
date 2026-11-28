"""Offline Databento CSV adapter: decimal prices and ISO UTC ts_event only."""
import argparse,csv,gzip,math,pathlib,re,os
from decimal import Decimal
from datetime import datetime,timezone
import pyarrow as pa
import pyarrow.parquet as pq
SCHEMA=pa.schema([('ts',pa.timestamp('ns',tz='UTC')),('price',pa.float64()),('volume',pa.int64()),('bid_sz',pa.int64()),('ask_sz',pa.int64()),('unknown_sz',pa.int64()),('symbol',pa.string())])
def timestamp_ns(s):
    m=re.fullmatch(r'(\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d)(?:\.(\d{1,9}))?(?:Z|\+00:00)',s)
    if not m: raise ValueError('explicit UTC ISO ts_event required')
    d=datetime.fromisoformat(m[1]).replace(tzinfo=timezone.utc)
    return int(d.timestamp())*10**9+int((m[2] or '').ljust(9,'0'))
def normalize(r,symbol):
    if r['symbol']!=symbol: raise ValueError('unexpected contract')
    if r.get('action','T')!='T': raise ValueError('not a trade')
    p=Decimal(r['price']); v=int(r['size'])
    if not p.is_finite() or p<=0 or p>1000000 or p%Decimal('.25') or v<=0: raise ValueError('invalid decimal NQ/MNQ trade')
    side=r['side']
    if side not in ('A','B','N'): raise ValueError('unknown side code')
    # Databento B = aggressive buy; A = aggressive sell. Existing engine uses ask_sz for buys.
    return dict(ts=timestamp_ns(r['ts_event']),price=float(p),volume=v,bid_sz=v if side=='A' else 0,ask_sz=v if side=='B' else 0,unknown_sz=v if side=='N' else 0,symbol=symbol)
def convert(source,dest,symbol):
    if not re.fullmatch(r'M?NQ[HMUZ]\d{1,2}',symbol): raise ValueError('dated outright NQ/MNQ only')
    if dest.exists(): raise FileExistsError(dest)
    tmp=dest.with_suffix(dest.suffix+'.tmp')
    if tmp.exists(): raise FileExistsError(tmp)
    total=unknown=count=0; last=-1; batch=[]
    opener=gzip.open if source.suffix=='.gz' else open
    try:
        with opener(source,'rt',encoding='utf-8-sig',newline='') as f, pq.ParquetWriter(tmp,SCHEMA) as w:
            reader=csv.DictReader(f)
            if not {'ts_event','price','size','side','symbol'}<=set(reader.fieldnames or []): raise ValueError('missing required columns')
            for r in reader:
                x=normalize(r,symbol)
                if x['ts']<last: raise ValueError('unordered event timestamps')
                last=x['ts']; total+=x['volume']; unknown+=x['unknown_sz']; count+=1; batch.append(x)
                if len(batch)>=65536: w.write_table(pa.Table.from_pylist(batch,schema=SCHEMA)); batch=[]
            if batch:w.write_table(pa.Table.from_pylist(batch,schema=SCHEMA))
            if not count:raise ValueError('empty file')
            if unknown:raise ValueError(f'unclassified volume {unknown}; excluded from strict delta replay')
        os.rename(tmp,dest)
    except BaseException:
        tmp.unlink(missing_ok=True);raise
    return count,total
def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('destination',type=pathlib.Path);p.add_argument('--symbol',required=True);a=p.parse_args()
    print(convert(a.source,a.destination,a.symbol))
if __name__=='__main__':main()

