"""Separate observed tick crossings from completed-bar IFVG comparisons.
Exposed vendor archive; timestamps are not authenticated source execution clocks.
"""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json
import numpy as np
import pandas as pd
from fede_first_ifvg_chronology432 import PUBLIC as PARENT,source,review,views,historical_tape
from fede_october_native_data414 import TICKS,SAMPLE_SHA,file_hash,TICK_COLUMNS,buckets,validate_frame
from fede_2026_ifvg import detect_fvgs
from fede_ifvg_version_scope import cues,window
from fede_2026_october_source_review409 import DIR,TRACKS
from fede_2026_bound_context_review import digest
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_ifvg_tick_clock_section472_2026-12-13.json"
PARENT_SHA="025f9cc3064afa4e1dd5376dbac582e8a6d37e56f4ee52093f6111f83e4e3d61"
FLAGS=dict(source_model_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def relation(a,b):
    if a is None or b is None:return "unobserved"
    return "before" if a<b else "after" if a>b else "equal_timestamp_unresolved"
def crossing(ts,prices,start,end,side,threshold_twice):
    """Strict crossing, integer twice-tick threshold supports half ticks."""
    if side not in (-1,1) or start>=end:raise ValueError("Invalid crossing request")
    a,b=np.searchsorted(ts,[pd.Timestamp(start).value,pd.Timestamp(end).value],side="left")
    hits=np.flatnonzero(side*(2*prices[a:b]-threshold_twice)>0)
    return int(ts[a+hits[0]]) if len(hits) else None
def iso(ns):return None if ns is None else pd.Timestamp(ns,unit="ns",tz="UTC").isoformat()
def compare(tape,ticks,parent):
    r=review(tape)
    if r!=parent:raise ValueError("Parent replay mismatch")
    rows,start,cut,opening,end,series=views(tape)
    validate_frame(ticks,expected_symbol="MNQZ6")
    f=buckets(ticks,15,start,cut)
    if len(f)!=len(rows):raise ValueError("Missing reconstructed bucket")
    for (t,b),row in zip(f.iterrows(),rows):
        if t!=pd.Timestamp(row["timestamp"]) or any(int(round(b[k]*4))!=row[k] for k in ("open","high","low","close")):raise ValueError("Tick OHLC mismatch")
    ts=ticks.ts.astype("int64").to_numpy();px=np.rint(ticks.price.to_numpy()*4).astype("int64")
    gaps={}
    for sec,bs in series.items():
        for g in detect_fvgs(bs):
            i=g.created_index;side=-g.direction
            id=digest(dict(instrument=tape["instrument"],feed_id=tape["feed_id"],cadence=sec,formation=bs[i]["timestamp"],side=side,lo=int(g.lower),hi=int(g.upper)))
            gaps[id]=(g,side)
    refs={}
    for x in r["local_liquidity_references"]:
        i=(pd.Timestamp(x["bar"])-pd.Timestamp(start))//pd.Timedelta(minutes=1)
        z=series[60][i];level=z["high" if x["side"]==1 else "low"]
        n=crossing(ts,px,opening,pd.Timestamp(x["first_penetration"]),x["side"],2*level)
        if n is None:raise ValueError("Declared reference crossing absent")
        refs[x["id"]]=n
    out=[]
    for e in r["events"]:
        g,side=gaps[e["id"]];observed=pd.Timestamp(e["observed_at"]);available=pd.Timestamp(e["available"])
        threshold=int(g.lower+g.upper) if e["criterion"]=="midpoint_close" else 2*int(g.upper if side==1 else g.lower)
        first=crossing(ts,px,available,observed,side,threshold)
        if first is None:raise ValueError("Completed observation without crossing")
        bucket_start=observed-pd.Timedelta(seconds=e["cadence_seconds"])
        current=crossing(ts,px,max(available,bucket_start),observed,side,threshold)
        if current is None:raise ValueError("Observation bucket without crossing")
        same=[dict(reference_id=id,liquidity_crossing_at=iso(refs[id]),liquidity_vs_first_threshold=relation(refs[id],first),
            liquidity_vs_observation_bucket_threshold=relation(refs[id],current)) for id in e["same_close_local_liquidity_refs"]]
        out.append(dict(id=e["id"],criterion=e["criterion"],cadence_seconds=e["cadence_seconds"],side=side,
            observed_at=e["observed_at"],first_strict_tick_at=iso(first),first_tick_in_observation_bucket_at=iso(current),
            first_threshold_to_close_ns=int(observed.value-first),threshold_before_observation_bucket=first<bucket_start.value,
            same_completed_clock_refs=same))
    return dict(parent_review_sha256=r["review_sha256"],reconciled_15s_bars=len(rows),events=out,
        same_clock_pairs=sum(len(e["same_completed_clock_refs"]) for e in out),
        pair_order_counts=dict(Counter(x["liquidity_vs_first_threshold"] for e in out for x in e["same_completed_clock_refs"])),
        pre_bucket_threshold_counts=dict(Counter(e["criterion"] for e in out if e["threshold_before_observation_bucket"])),
        source_clock_authenticated=False,provider_timestamp_semantics_authenticated=False,source_acceptance_time=None,
        tick_crossing_is_not_close_confirmation=True,**FLAGS)
def build():
    p=json.loads(PARENT.read_text(encoding="utf-8"))
    if digest(p)!=PARENT_SHA or file_hash(TICKS)!=SAMPLE_SHA:raise ValueError("Input identity mismatch")
    a=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    o=(DIR/"f95Gt3-iIvo.es-orig.vtt").read_bytes()
    if sha256(a).hexdigest()!="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e" or sha256(o).hexdigest()!=TRACKS["f95Gt3-iIvo"][2]:raise ValueError("Caption identity")
    if "apenas cierra" not in window(cues(a),1160,1191) or "cierra por encima del 50%" not in window(cues(o),969,990):raise ValueError("Caption anchor")
    q=historical_tape();ticks=pd.read_parquet(TICKS,columns=list(TICK_COLUMNS),filters=[("ts",">=",pd.Timestamp(q["start"])),("ts","<",pd.Timestamp(q["cut"]))])
    return dict(section=472,source=source(),august_seconds=[1160,1191],october_28_seconds=[969,990],source_versions_separate=True,
        parent_sha256=PARENT_SHA,sample_sha256=SAMPLE_SHA,market_date="2026-11-09",market=compare(q,ticks,p["historical"]),
        exposed_sample=True,raw_prices_published=False,source_model_certified=False,**{k:v for k,v in FLAGS.items() if k!="source_model_certified"})
if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    m=r["market"];print("SUMMARY",m["reconciled_15s_bars"],len(m["events"]),m["same_clock_pairs"],m["pair_order_counts"],m["pre_bucket_threshold_counts"],"SHA",digest(r),flush=True)
