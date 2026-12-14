"""M3 case data acquisition inventory and conservative local bar reconciliation."""
import argparse,json
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
from decimal import Decimal,InvalidOperation
import csv
import pandas as pd
import pyarrow.parquet as pq
import pyarrow.compute as pc
from fede_2026_asia_pm_candidates import ROOT,DATA

PUBLIC=ROOT/"reports/fede_2026_m3_subminute_intake_2026-12-10.json"
START=pd.Timestamp("2026-08-20T12:00:00Z")
CUT=pd.Timestamp("2026-08-20T13:55:00Z")
END=pd.Timestamp("2026-08-20T15:00:00Z")
SYMBOLS={"NQU6":"NQ","MNQU6":"MNQ"}
COLS=("open","high","low","close","volume")
FIELDS={"timestamp","raw_symbol",*COLS}

def hash_file(p):
    h=sha256()
    with Path(p).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()

def stamp(x):
    t=pd.Timestamp(x)
    if pd.isna(t) or t.tzinfo is None:raise ValueError("Aware timestamp required")
    return t.tz_convert("UTC")

MAX_TICKS=2**53  # exact subsequent tick-to-float price representation
MAX_VOLUME=2**63-1  # signed int64 aggregation bound

def exact_units(x,*,factor,minimum,maximum,message):
    # Decimal multiplication can round at the current context precision.
    # Inspect its exact integer ratio instead, before accepting a tick/count.
    try:v=Decimal(str(x))
    except (InvalidOperation,ValueError,TypeError) as e:raise ValueError(message) from e
    if not v.is_finite() or not Decimal(minimum)/factor<=v<=Decimal(maximum)/factor:
        raise ValueError(message)
    numerator,denominator=v.as_integer_ratio()
    n,remainder=divmod(numerator*factor,denominator)
    if remainder or not minimum<=n<=maximum:raise ValueError(message)
    return n

def quarter(x):
    return exact_units(x,factor=4,minimum=1,maximum=MAX_TICKS,message="Raw quarter-tick price required")

def vol(x,*,allow_zero=False):
    return exact_units(x,factor=1,minimum=0 if allow_zero else 1,maximum=MAX_VOLUME,
                       message="Exact integer traded volume required")

def check_volume_sum(values):
    # pandas int64 group sums must not wrap into apparently matching volumes.
    if sum(int(v) for v in values)>MAX_VOLUME:raise ValueError("Total volume exceeds aggregation representation")

def read_normalized(path,symbol,seconds):
    if symbol not in SYMBOLS or type(seconds) is not int or seconds not in (1,10,30):
        raise ValueError("Explicit dated contract and 1/10/30s duration required")
    rows=[]
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if set(reader.fieldnames or [])!=FIELDS or len(reader.fieldnames)!=len(FIELDS):
            raise ValueError("Exact normalized CSV fields required")
        for r in reader:
            if None in r or r["raw_symbol"]!=symbol:raise ValueError("Mixed or wrong dated contract")
            t=stamp(r["timestamp"])
            if t.value%(seconds*10**9) or not START<=t<END:raise ValueError("Timestamp off grid or outside requested window")
            if rows and t<=rows[-1]["timestamp"]:raise ValueError("Duplicate or unordered timestamp")
            o,h,l,c=(quarter(r[k]) for k in COLS[:4])
            if not l<=min(o,c)<=max(o,c)<=h:raise ValueError("Invalid OHLC")
            rows.append(dict(timestamp=t,open=o,high=h,low=l,close=c,volume=vol(r["volume"])))
    check_volume_sum(r["volume"] for r in rows)
    return pd.DataFrame(rows,columns=["timestamp",*COLS]).set_index("timestamp")

def aggregate(frame,seconds,bucket):
    """No synthetic no-trade seconds or forward fill; report observed density."""
    if len(frame)==0:return pd.DataFrame(columns=[*COLS,"observed","all_slots_present","available_at"],index=pd.DatetimeIndex([],tz="UTC"))
    g=frame.groupby(frame.index.floor(f"{bucket}s")).agg(open=("open","first"),high=("high","max"),
        low=("low","min"),close=("close","last"),volume=("volume","sum"),observed=("volume","size"))
    g["all_slots_present"]=g.observed==bucket//seconds
    g["available_at"]=g.index+pd.Timedelta(seconds=bucket)
    return g

def reconcile(frame,baseline):
    """Compare actual observed minute aggregates; no estimated roll adjustment applied."""
    # Read the baseline as original decimal strings, never inferred floats.
    # Both feeds are then compared in integer ticks and integer contracts.
    rows=[]
    with Path(baseline).open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        names=reader.fieldnames or []
        if not {"timestamp",*COLS}<=set(names) or len(names)!=len(set(names)):
            raise ValueError("Invalid baseline fields")
        for r in reader:
            if None in r:raise ValueError("Invalid baseline row")
            t=stamp(r["timestamp"])
            if not START<=t<END:continue
            if t.value%(60*10**9):raise ValueError("Baseline minute off grid")
            o,h,l,c=(quarter(r[k]) for k in COLS[:4])
            if not l<=min(o,c)<=max(o,c)<=h:raise ValueError("Invalid baseline OHLC")
            rows.append(dict(timestamp=t,open=o,high=h,low=l,close=c,volume=vol(r["volume"],allow_zero=True)))
    base=pd.DataFrame(rows,columns=["timestamp",*COLS]).set_index("timestamp")
    if base.index.duplicated().any():raise ValueError("Duplicate baseline minute")
    j=frame.merge(base,how="inner",left_index=True,right_index=True,suffixes=("_raw","_base"),validate="one_to_one")
    exact=pd.Series(True,index=j.index,dtype=bool)
    for k in COLS[:4]:exact &= j[k+"_raw"]==j[k+"_base"]
    volume=j.volume_raw==j.volume_base
    full=exact&volume
    return {"baseline_minutes":len(base),"matched_minutes":len(j),
      "exact_ohlc_minutes":int(exact.sum()),"exact_ohlcv_minutes":int(full.sum()),
      "exact_ohlcv_prefix_minutes":int((full & (j.index<CUT)).sum()),
      "offset_applied":False,"same_feed_authenticated":False}

def audit_csv(*,path,symbol,seconds,provider,delivery_ref,baseline=None):
    if not isinstance(provider,str) or not provider.strip() or not isinstance(delivery_ref,str) or not delivery_ref.strip():
        raise ValueError("Provider and delivery provenance required")
    before=hash_file(path)
    frame=read_normalized(path,symbol,seconds)
    half=aggregate(frame,seconds,30);minute=aggregate(frame,seconds,60)
    base=Path(baseline) if baseline is not None else DATA.with_name(SYMBOLS[symbol]+"_1m_sample.csv")
    bh=hash_file(base)
    checks=reconcile(minute,base)
    if hash_file(path)!=before or hash_file(base)!=bh:raise ValueError("Input changed during review")
    prefix=half[half.index<CUT];expected=230
    result={"raw_contract":symbol,"provider":provider,"delivery_ref":delivery_ref,"input_sha256":before,
      "baseline_sha256":bh,"input_seconds":seconds,"observed_input_rows":len(frame),
      "expected_input_slots":10800//seconds,"observed_30s_buckets":len(half),
      "fully_observed_30s_buckets":int(half.all_slots_present.sum()),
      "observed_30s_prefix_buckets":len(prefix),"fully_observed_30s_prefix_buckets":int(prefix.all_slots_present.sum()),
      "expected_30s_prefix_buckets":expected,"expected_30s_window_buckets":360,
      "missing_input_slots_not_imputed":True,"minute_reconciliation":checks,
      "strict_prefix_geometry_available":len(prefix)==expected and bool(prefix.all_slots_present.all()) and checks["exact_ohlcv_prefix_minutes"]==115,
      "provider_delivery_authenticated":False,"source_contract_authenticated":False,
      "source_trigger_adjudicated":False,"execution_authorized":False,"signals":0,"backtest_trades":0}
    return result

def build():
    files=[]
    paths=sorted((ROOT/"data/mnq").glob("*.parquet"))+sorted((ROOT/"data/sample").rglob("*.parquet"))
    paths+=[ROOT/"data/derived/fede_full_session/MNQ_observed_30s.parquet"]
    for p in paths:
        f=pq.ParquetFile(p);col="bucket" if "bucket" in f.schema_arrow.names else "ts"
        mm=pc.min_max(pq.read_table(p,columns=[col]).column(col)).as_py()
        a,b=stamp(mm["min"]),stamp(mm["max"])
        files.append({"file":p.relative_to(ROOT).as_posix(),"sha256":hash_file(p),"rows":f.metadata.num_rows,
          "first_utc":a.isoformat(),"last_utc":b.isoformat(),"overlaps_requested_window":bool(a<END and b>=START)})
    old=ROOT/"reports/fede_2026_subminute_coverage_2026-12-08.json"
    r=json.loads(old.read_text(encoding="utf-8"))
    assert r["source_examples"]["2026-08-20"]["30s_bars_0915_1100"]==0
    assert not r["source_examples"]["2026-08-20"]["tick_file_range_overlaps_window"]
    return {"source_case":"IzV6U0RjU7k M3 2026-08-20","requested_contract_candidates":list(SYMBOLS),
      "request_start_utc":START.isoformat(),"context_cut_utc":CUT.isoformat(),"request_end_exclusive_utc":END.isoformat(),
      "requested_ny_window":"08:00-11:00","expected_30s_prefix":230,"expected_30s_window":360,
      "earlier_overnight_context_requires_separate_coverage":True,
      "inventory_scope":"repo data/mnq, data/sample and prior derived 30s artifact; not entire computer",
      "files":files,"overlapping_inventory_files":sum(x["overlaps_requested_window"] for x in files),
      "prior_coverage_report_sha256":hash_file(old),
      "providers":[{"name":"Databento","dataset":"GLBX.MDP3","schema":"ohlcv-1s or trades",
        "symbol_type":"raw_symbol","docs":"https://databento.com/docs/schemas/ohlcv",
        "cost_estimate":"https://databento.com/docs/api-historical/metadata/metadata-get-cost?lang=python",
        "access_or_cost_verified":False},
        {"name":"Historical Futures Data","catalog":"https://historicalfuturesdata.com/en/browse/NQ",
        "mnq_catalog":"https://historicalfuturesdata.com/es/browse/MNQ",
        "public_samples_cover_case":False,"advertised_full_archive_usd":59,"access_verified":False}],
      "new_dataset_downloaded":False,"purchase_made":False,"source_trigger_adjudicated":False,
      "execution_authorized":False,"signals":0,"backtest_trades":0}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--manifest",action="store_true")
    p.add_argument("--csv",type=Path);p.add_argument("--symbol",choices=SYMBOLS)
    p.add_argument("--seconds",type=int,choices=(1,10,30))
    p.add_argument("--provider");p.add_argument("--delivery-ref")
    a=p.parse_args()
    if a.manifest:
        PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8");return
    if any(getattr(a,k) is None for k in ("csv","symbol","seconds","provider","delivery_ref")):p.error("CSV, symbol, seconds, provider and delivery-ref required")
    print(json.dumps(audit_csv(path=a.csv,symbol=a.symbol,seconds=a.seconds,provider=a.provider,delivery_ref=a.delivery_ref),indent=2))

if __name__=="__main__":main()
