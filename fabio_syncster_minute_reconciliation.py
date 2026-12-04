"""Same-provider reconciliation: preserve tied endpoints and raw rows."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import pandas as pd
from fabio_syncster_sample_audit import FILES,OUT as AUDIT
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_syncster_minute_reconciliation_2026-12-03.json"

def reconcile(t,b):
    if t.empty or not t.ts.is_monotonic_increasing or t.symbol.nunique()!=1:
        raise ValueError("single ordered source required")
    t=t.copy()
    t["minute"]=t.ts.dt.floor("min")
    g=t.groupby("minute",sort=True)
    x=g.agg(high=("price","max"),low=("price","min"),volume=("volume","sum"))
    y=b.loc[b.ts.isin(x.index)].set_index("ts").sort_index()
    if not y.index.is_unique or not y.index.equals(x.index):raise ValueError("minute identity mismatch")
    equal={k:np.isclose(x[k],y[k],rtol=0,atol=1e-8) for k in ("high","low","volume")}
    endpoints={}
    for k,which in (("open","min"),("close","max")):
        e=t.loc[t.ts.eq(g.ts.transform(which))].copy()
        e["matches"]=np.isclose(e.price,e.minute.map(y[k]),rtol=0,atol=1e-8)
        a=e.groupby("minute").matches.any().reindex(x.index)
        endpoints[k]=dict(possible_price_matches=int(a.sum()),ambiguous_price_minutes=int(e.groupby("minute").price.nunique().gt(1).sum()))
    collapsed=t.drop_duplicates().groupby("minute").volume.sum().reindex(x.index)
    return dict(minutes=len(x),matching={k:int(v.sum()) for k,v in equal.items()},
      all_high_low_volume_matching=int(np.logical_and.reduce(list(equal.values())).sum()),
      max_abs_difference={k:float((x[k]-y[k]).abs().max()) for k in equal},
      published_volume=float(y.volume.sum()),raw_volume=int(x.volume.sum()),
      collapsed_volume=int(collapsed.sum()),collapsed_volume_match_minutes=int(np.isclose(collapsed,y.volume,rtol=0,atol=1e-8).sum()),
      endpoints=endpoints,approved_for_delta=False,approved_for_backtest=False)

def main(root):
    audit=json.loads(AUDIT.read_text())
    rows=[]
    for sym in ("NQ","ES"):
        parts=[]
        for f in audit["files"]:
            if f["symbol"]!=sym:continue
            p=Path(root)/f["file"]
            if hashlib.sha256(p.read_bytes()).hexdigest()!=f["sha256"]:raise ValueError("tick hash mismatch")
            parts.append(pd.read_parquet(p))
        t=pd.concat(parts,ignore_index=True).sort_values("ts",kind="stable")
        local=t.ts.dt.tz_convert("America/New_York")
        valid_dates={s["date"] for f in audit["files"] if f["symbol"]==sym for s in f["sessions"] if s["complete_observed_minutes"]}
        minute=local.dt.hour*60+local.dt.minute
        t=t.loc[local.dt.date.astype(str).isin(valid_dates)&minute.ge(570)&minute.lt(960)]
        p=Path(root)/(sym+"_published_1m.parquet")
        b=pd.read_parquet(p)
        if set(b.symbol.unique())!={sym}:raise ValueError("bar symbol mismatch")
        r=reconcile(t,b)
        if r["minutes"]!=390*len(valid_dates):raise ValueError("coverage mismatch")
        r.update(symbol=sym,dates=sorted(valid_dates),bar_source="https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/main/data/futures/1m/"+sym+".parquet",bar_bytes=p.stat().st_size,bar_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        rows.append(r);print(r,flush=True)
    OUT.write_text(json.dumps(dict(rows=rows,quarantined=True,independent_exchange_validation=False,source_validated=False),indent=2)+chr(10),encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");a=p.parse_args();main(a.root)
