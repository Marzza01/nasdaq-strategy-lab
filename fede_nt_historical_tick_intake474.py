"""Offline NinjaTrader Last tick text intake for the August M3 source case.
No platform login, download, permission authentication or execution.
"""
from pathlib import Path
from datetime import datetime,timezone
import re,json
import pandas as pd
from fede_2026_m3_subminute_intake import ROOT,DATA,START,CUT,END,SYMBOLS,quarter,vol,hash_file,reconcile,check_volume_sum
from fede_local_journal_store import canonical,digest
from fede_local_journal_backup import write_new
PUBLIC=ROOT/"reports/fede_nt_historical_tick_intake_section474_2026-12-13.json"
FORMATS={"second":re.compile(r"\d{8} \d{6}"),"100ns":re.compile(r"\d{8} \d{6} \d{7}")}
FIELDS={"symbol","provider","permission_ref","delivery_ref","clock_basis","format","input_sha256","start","end","declared_rows"}
def parse(path,fmt):
    if fmt not in FORMATS:raise ValueError("Explicit tick format required")
    rows=[];last=None
    with Path(path).open(encoding="utf-8-sig") as f:
        for line in f:
            parts=line.rstrip("\r\n").split(";")
            if len(parts)!=3 or not FORMATS[fmt].fullmatch(parts[0]):raise ValueError("Expected documented Last tick format")
            s=parts[0];base=datetime.strptime(s[:15],"%Y%m%d %H%M%S").replace(tzinfo=timezone.utc)
            t=pd.Timestamp(base)+pd.Timedelta(nanoseconds=int(s[16:])*100 if fmt=="100ns" else 0)
            if last is not None and t<last:raise ValueError("Unordered tick timestamps")
            last=t
            rows.append((t,quarter(parts[1]),vol(parts[2])))
    if not rows:raise ValueError("Empty delivery")
    check_volume_sum(r[2] for r in rows)
    return pd.DataFrame(rows,columns=["timestamp","price","volume"]).set_index("timestamp")
def buckets(frame,sec):
    if sec not in (15,30,60):raise ValueError("Unsupported cadence")
    g=frame.groupby(frame.index.floor(f"{sec}s"),sort=True).agg(open=("price","first"),high=("price","max"),low=("price","min"),close=("price","last"),volume=("volume","sum"),records=("price","size"))
    return g
def audit(path,manifest,baseline=None):
    if set(manifest)!=FIELDS or manifest["symbol"] not in SYMBOLS:raise ValueError("Exact dated-contract manifest required")
    for k in ("provider","permission_ref","delivery_ref"):
        if not isinstance(manifest[k],str) or not manifest[k].strip():raise ValueError("Missing declared provenance")
    if manifest["clock_basis"] not in ("vendor_receive","exchange_event","platform_tick_clock_unknown"):raise ValueError("Declare timestamp semantics explicitly")
    if manifest["start"]!=START.isoformat() or manifest["end"]!=END.isoformat():raise ValueError("Wrong source window")
    h=hash_file(path)
    if h!=manifest["input_sha256"]:raise ValueError("Input hash mismatch")
    f=parse(path,manifest["format"])
    if type(manifest["declared_rows"]) is not int or len(f)!=manifest["declared_rows"]:raise ValueError("Record count mismatch")
    # Export may include full UTC days; filter the declared half-open research window.
    x=f[(f.index>=START)&(f.index<END)]
    if x.empty:raise ValueError("No rows in requested window")
    b=Path(baseline) if baseline is not None else DATA.with_name(SYMBOLS[manifest["symbol"]]+"_1m_sample.csv")
    bh=hash_file(b);m=buckets(x,60);r=reconcile(m,b)
    counts={}
    for sec in (15,30,60):
        g=buckets(x,sec);p=pd.date_range(START,CUT,freq=f"{sec}s",inclusive="left");w=pd.date_range(START,END,freq=f"{sec}s",inclusive="left")
        counts[str(sec)]=dict(prefix_expected=len(p),prefix_observed=int(p.isin(g.index).sum()),window_expected=len(w),window_observed=int(w.isin(g.index).sum()))
    if hash_file(path)!=h or hash_file(b)!=bh:raise ValueError("Input changed")
    return dict(format="fede_nt_last_tick_audit/v1",symbol=manifest["symbol"],input_sha256=h,baseline_sha256=bh,
        declared_clock_basis=manifest["clock_basis"],tick_format=manifest["format"],total_records=len(f),window_records=len(x),
        equal_timestamp_records=int(x.index.duplicated().sum()),coverage=counts,minute_reconciliation=r,
        geometry_prefix_available=counts["30"]["prefix_observed"]==230 and r["exact_ohlcv_prefix_minutes"]==115,
        source_row_order_retained=True,record_count_is_not_exchange_trade_count=True,missing_buckets_not_imputed=True,
        manifest_is_declaration=True,permission_authenticated=False,provider_authenticated=False,exchange_order_authenticated=False,
        source_trigger_adjudicated=False,holdout_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False)
def plan():
    from datetime import date
    today=date(2026,12,13)
    dates=["2026-08-17","2026-08-19","2026-08-20","2026-10-09"]
    return dict(section=474,checked_date=today.isoformat(),source_dates=[dict(day=d,age_days=(today-date.fromisoformat(d)).days,inside_documented_90_day_replay_limit=(today-date.fromisoformat(d)).days<=90) for d in dates],
      provider_routes=[
      dict(name="HFD",url="https://historicalfuturesdata.com/en/browse/MNQ",free_months=["2026-09","2026-10","2026-11"],cadence_seconds=10,august_sample_available=False,october_15s_reconstructible=False),
      dict(name="NinjaTrader historical ticks",url="https://static.ninjatrader.com/support/helpGuides/nt8/exporting.htm",format_url="https://static.ninjatrader.com/support/helpGuides/nt8/importing.htm",replay_limit_url="https://support.ninjatrader.com/eu/s/article/How-Do-I-Connect-to-NinjaTrader-Desktop-s-Playback-Feature?language=en_US",native_export_documented=True,access_and_permission_unverified=True),
      dict(name="Databento",url="https://databento.com/docs/faqs/usage-pricing-and-data-credits",payment_url="https://databento.com/blog/why-payment-information-required/",advertised_new_account_credits_usd=125,card_required=True,quote_obtained=False,account_authorized=False),
      dict(name="CME DataMine",url="https://www.cmegroup.com/market-data/real-time-and-historical-data.html",exact_free_source_window_established=False)],
      m3_window=dict(start=START.isoformat(),cut=CUT.isoformat(),end=END.isoformat(),symbols=list(SYMBOLS),required_30s_prefix=230,required_minutes=115),
      new_data_acquired=False,account_created=False,paid_service_used=False,source_model_certified=False,execution_authorized=False)
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--path");p.add_argument("--manifest");p.add_argument("--output",required=True);a=p.parse_args()
    if bool(a.path)!=bool(a.manifest):raise ValueError("Path and manifest required together")
    r=audit(a.path,json.loads(Path(a.manifest).read_text(encoding="utf-8"))) if a.path else plan()
    write_new(a.output,canonical(r).encode("utf-8"));print(digest(r),flush=True)
