"""Six-case NQ/ES/MNQ data-readiness audit; no swing selection or SMT signal."""
from pathlib import Path
from hashlib import sha256
import csv, io, json
import pandas as pd

ROOT=Path(__file__).resolve().parent
RAW=ROOT/"data/multialphas_sample"
DER=ROOT/"data/derived/fede_full_session"
REPORTS=ROOT/"reports"
QUEUE=REPORTS/"fede_b2026_protected_swing_review_2026-12-03.csv"
CANDIDATES=REPORTS/"fede_protected_swing_candidates_section475_2026-12-13.csv"
COMMON=DER/"NQ_ES_1m_common.parquet"
AUDIT=REPORTS/"fede_full_session_audit_132.json"
MANIFEST=DER/"MNQ_B2026_candidate_review_manifest.parquet"
SNAPSHOT_OUT=REPORTS/"fede_protected_swing_case_bar_snapshots_section477_2026-12-13.csv"
HTF_OUT=REPORTS/"fede_protected_swing_case_htf_availability_section477_2026-12-13.csv"
PUBLIC=REPORTS/"fede_protected_swing_data_readiness_section477_2026-12-13.json"
SYMBOLS=("MNQ","NQ","ES")
TIMEFRAMES=(15,60,240)
RAW_HASHES={
 "MNQ":"5826e18ced6e922d0af461c7038e7d1dfcc77f9040e9fa6d7944fcdc2c69000f",
 "NQ":"57c6feec8e8478d9b67178d1eb9612d5899dcec6a461028d179871aae06dca1d",
 "ES":"4915d35d7de73bfcc9c5be8dbecfac0aef78611e83e3a7266c690be65f105e84",
}
EXPECTED={
 "queue":"1daf4655a56c6144fce49398731237457fd5399f99c960ca7ae24503fad935bc",
 "candidates":"fd464dfaa830f9a8f6055896a85f085d8b3cc6e147e5c4b56a2aabece08ed8de",
 "common":"5362052bb1686f1733da89c1d1c3fe2847d11cc4820445c3442b035a332f456a",
 "audit":"6b7e5f4d077c2b37f1aa1fe6c0edf55e90868069b5b7f92933d77c79f1c2d2a4",
 "manifest":"cf6bec3e86b662b60605ec23d152e80e2db0e12f157b05270a56dba3413e9a52",
 "MNQ_15":"9cf7333a47c520c8ee441157b82c282525295f2c014bec84cef4642b036eabec",
 "NQ_15":"5778398c4f7ad307b2b48e1dc06e66df45f401c1eefc3f9c5db21e6de93e949d",
 "ES_15":"43d3961544c226db7366d0abc0fd938948900f07e412bdad45c47e67fadf6cbe",
 "MNQ_60":"710c869f2122bc83fc36f765696a388599728dace87b532c4e4b8736c18ab5ac",
 "NQ_60":"474a83f9b99db86592e0f3f70a70fb341af2cb99354d45dc2b2da0a9617eee84",
 "ES_60":"fe50c36c9a5daff28ac62afb3915bb8dc54983e77998f4307be0570609ba7f82",
 "MNQ_240":"72608e639ff7184191baf7a42138aa0cc86fe5309f0d158c9090e51ac8a3261d",
 "NQ_240":"36de2a1e40d37f4be59acddbe784e91345cd38576be20ec06aac74e2504fdca5",
 "ES_240":"c2a2597dd4137bc522487d60fdacaf709a6fb4aea3f4c6d1d5cdfdf32c20f9ac",
}
BIAS_FIELDS=("daily_bias_direction","trade_direction","day_conditions_good","higher_timeframe_clear",
 "liquidity_context_confirmed","ifvg_confirmed","clear_liquidity_target","single_clear_fvg_on_path",
 "manipulation_opportunity_present","manipulation_sweep_confirmed","manipulation_poi_reaction_confirmed")

def digest(p): return sha256(Path(p).read_bytes()).hexdigest()

def csv_bytes(rows, fields):
 out=io.StringIO(newline="")
 w=csv.DictWriter(out,fieldnames=fields,extrasaction="ignore",lineterminator="\n")
 w.writeheader();w.writerows(rows)
 return out.getvalue().encode("utf-8")

def as_iso(v):
 return pd.Timestamp(v).isoformat()

def build():
 for key,path in [("queue",QUEUE),("candidates",CANDIDATES),("common",COMMON),("audit",AUDIT),("manifest",MANIFEST)]:
  if digest(path)!=EXPECTED[key]: raise ValueError(f"Pinned input changed: {key}")
 for sym,expected in RAW_HASHES.items():
  p=RAW/f"{sym}_1m_sample.csv"
  if digest(p)!=expected: raise ValueError(f"Pinned raw sample changed: {sym}")
 for sym in SYMBOLS:
  for tf in TIMEFRAMES:
   key=f"{sym}_{tf}"
   if digest(DER/f"{key}m.parquet")!=EXPECTED[key]: raise ValueError(f"Pinned HTF input changed: {key}")
 audit=json.loads(AUDIT.read_text(encoding="utf-8"))
 if audit["source"]!="MultiAlphas public ES/NQ/MNQ 1-minute CSV samples": raise ValueError("Unexpected source provenance")
 if audit["timestamp_convention"]!="UTC, bar start; converted to America/New_York using timezone database": raise ValueError("Unexpected timestamp convention")
 if audit["expected_full_session_minutes"]!=1380: raise ValueError("Unexpected full session length")
 queue=pd.read_csv(QUEUE,dtype=str,keep_default_na=False)
 candidates=pd.read_csv(CANDIDATES,dtype=str,keep_default_na=False)
 common=pd.read_parquet(COMMON)
 common["timestamp_utc"]=pd.to_datetime(common["timestamp_utc"],utc=True)
 common["trading_date"]=common["trading_date"].astype(str)
 common=common.sort_values("timestamp_utc").set_index("timestamp_utc")
 if common.index.has_duplicates: raise ValueError("Common NQ/ES timestamps contain duplicates")
 raw={}
 for sym in SYMBOLS:
  d=pd.read_csv(RAW/f"{sym}_1m_sample.csv")
  d["timestamp"]=pd.to_datetime(d["timestamp"],utc=True)
  d=d.sort_values("timestamp").set_index("timestamp")
  if d.index.has_duplicates: raise ValueError(f"{sym} raw timestamps contain duplicates")
  raw[sym]=d
 htf={}
 for sym in SYMBOLS:
  for tf in TIMEFRAMES:
   d=pd.read_parquet(DER/f"{sym}_{tf}m.parquet")
   d["trading_date"]=d["trading_date"].astype(str)
   d["bucket_end_utc"]=pd.to_datetime(d["bucket_end"],utc=True)
   d["timestamp_utc"]=pd.to_datetime(d["timestamp"],utc=True)
   htf[(sym,tf)]=d
 manifest=pd.read_parquet(MANIFEST)
 manifest["trading_date"]=manifest["trading_date"].astype(str)
 if len(queue)!=6 or queue.event_id.duplicated().any(): raise ValueError("Expected six unique manual cases")
 if len(candidates)!=127: raise ValueError("Section475 candidate inventory changed")
 snapshots=[]; htf_rows=[]; cases=[]
 for q in queue.to_dict("records"):
  event=q["event_id"];date=q["trading_date"];window=event.split("|")[1]
  group=candidates[candidates.event_id==event]
  if group.empty: raise ValueError(f"No candidate bridge for {event}")
  for col in ("freeze_et","reclaim_available_at_et","decision_et","direction","level_name","level_price"):
   if group[col].nunique()!=1: raise ValueError(f"Candidate case fields disagree: {event} {col}")
  c=group.iloc[0]
  if c["direction"]!=q["direction"] or c["decision_et"]!=q["decision_et"]:
   raise ValueError(f"Manual queue and candidate bridge disagree: {event}")
  date_common=common[common["trading_date"]==date].sort_index()
  if len(date_common)!=1380 or date_common.index.nunique()!=1380:
   raise ValueError(f"Not a full 1,380-minute common session: {date}")
  if not date_common.index.to_series().diff().dropna().eq(pd.Timedelta(minutes=1)).all():
   raise ValueError(f"Missing or irregular common 1m timestamp: {date}")
  date_ts=list(date_common.index)
  raw_coverage={}
  for sym in SYMBOLS:
   raw_subset=raw[sym].loc[raw[sym].index.isin(date_ts)]
   if len(raw_subset)!=1380 or set(raw_subset.index)!=set(date_ts):
    raise ValueError(f"{sym} raw data not complete on {date}")
   raw_coverage[sym]=len(raw_subset)
  for sym,prefix in (("NQ","nq"),("ES","es")):
   left=raw[sym].loc[date_ts][["open","high","low","close","volume"]].to_numpy()
   right=date_common[[f"{prefix}_{x}" for x in ("open","high","low","close","volume")]].to_numpy()
   if not (left==right).all(): raise ValueError(f"{sym} raw OHLCV differs from common derived file on {date}")
  cutoffs=(("freeze",c["freeze_et"]),("reclaim",c["reclaim_available_at_et"]),("decision",q["decision_et"]))
  event_snapshot_rows=[]
  for kind,cutoff_s in cutoffs:
   cutoff=pd.Timestamp(cutoff_s)
   if cutoff.tzinfo is None: raise ValueError(f"Naive cutoff time: {event} {kind}")
   cutoff_utc=cutoff.tz_convert("UTC")
   bar_start_utc=cutoff_utc-pd.Timedelta(minutes=1)
   if bar_start_utc not in common.index: raise ValueError(f"No last-completed 1m bar for {event} {kind}")
   cr=common.loc[bar_start_utc]
   row={"event_id":event,"trading_date":date,"direction":q["direction"],
    "level_name":c["level_name"],"level_price":float(c["level_price"]),
    "cutoff_type":kind,"cutoff_et":cutoff.isoformat(),
    "bar_start_utc":bar_start_utc.isoformat(),
    "bar_start_et":bar_start_utc.tz_convert("America/New_York").isoformat(),
    "bar_available_at_et":(bar_start_utc.tz_convert("America/New_York")+pd.Timedelta(minutes=1)).isoformat(),
    "asof_bar_is_last_completed_minute":True}
   for sym in SYMBOLS:
    rr=raw[sym].loc[bar_start_utc]
    if isinstance(rr,pd.DataFrame): raise ValueError(f"Duplicate {sym} bar at {bar_start_utc}")
    if sym in ("NQ","ES"):
     pre=sym.lower()
     common_vals=[float(cr[f"{pre}_{x}"]) for x in ("open","high","low","close","volume")]
     raw_vals=[float(rr[x]) for x in ("open","high","low","close","volume")]
     if raw_vals!=common_vals: raise ValueError(f"{sym} snapshot mismatch at {bar_start_utc}")
    if sym=="NQ": row["NQ_raw_matches_common"]=True
    elif sym=="ES": row["ES_raw_matches_common"]=True
    else: row["MNQ_timestamp_common"]=True
   if pd.Timestamp(row["bar_available_at_et"])!=cutoff:
    raise ValueError(f"1m bar close does not match cutoff: {event} {kind}")
   snapshots.append(row);event_snapshot_rows.append(row)
  decision_utc=pd.Timestamp(q["decision_et"]).tz_convert("UTC")
  manifest_rows=manifest[(manifest.trading_date==date)&(manifest.window==window)]
  if len(manifest_rows)!=1: raise ValueError(f"Expected one prewindow manifest row: {event}")
  mr=manifest_rows.iloc[0]
  if mr["prewindow_context_status"]!="complete" or str(mr["prewindow_context_missing_fields"])!="[]":
   raise ValueError(f"Prewindow context is incomplete: {event}")
  context_at=pd.Timestamp(mr["context_available_at"])
  if context_at.tzinfo is None or context_at>pd.Timestamp(q["decision_et"]):
   raise ValueError(f"Prewindow context time invalid: {event}")
  if any(pd.isna(mr[x]) for x in BIAS_FIELDS):
   flags_populated=[x for x in BIAS_FIELDS if not pd.isna(mr[x])]
  else: flags_populated=list(BIAS_FIELDS)
  last_by_tf={}
  for tf in TIMEFRAMES:
   ends=set()
   for sym in SYMBOLS:
    z=htf[(sym,tf)]
    z=z[z.trading_date==date].sort_values("bucket_end_utc")
    completed=z[(z["bucket_end_utc"]<=decision_utc)&z["complete"].astype(bool)]
    if len(z)!={15:92,60:23,240:6}[tf] or not z["complete"].astype(bool).all():
     raise ValueError(f"{sym} {tf}m bars incomplete for {event}")
    if completed.empty: raise ValueError(f"No completed {sym} {tf}m bar by decision: {event}")
    last=completed.iloc[-1];ends.add(last["bucket_end_utc"].isoformat())
    item={"event_id":event,"trading_date":date,"decision_et":q["decision_et"],
     "symbol":sym,"timeframe_minutes":tf,"total_bars":len(z),
     "complete_bars":int(z["complete"].astype(bool).sum()),"incomplete_bars":int((~z["complete"].astype(bool)).sum()),
     "last_completed_bar_start":last["timestamp"],"last_completed_bar_end":last["bucket_end"],
     "last_completed_bar_available_by_decision":True,"bar_count":int(last["bar_count"]),
     "expected_bar_count":int(last["expected_bar_count"])}
    htf_rows.append(item)
   if len(ends)!=1: raise ValueError(f"{tf}m bucket boundaries differ across symbols for {event}: {ends}")
   last_by_tf[str(tf)]=next(iter(ends))
  cases.append({
   "event_id":event,"trading_date":date,"window":window,"direction":q["direction"],
   "level_name":c["level_name"],"level_price":float(c["level_price"]),
   "freeze_et":c["freeze_et"],"reclaim_available_at_et":c["reclaim_available_at_et"],
   "decision_et":q["decision_et"],"common_1m_rows":len(date_common),
   "raw_rows_by_symbol":raw_coverage,"event_cutoffs_present":len(event_snapshot_rows),
   "last_completed_htf_bar_end_by_timeframe":last_by_tf,
   "prewindow_context_available_at":mr["context_available_at"],
   "prewindow_context_status":mr["prewindow_context_status"],
   "prewindow_context_missing_fields":str(mr["prewindow_context_missing_fields"]),
   "prewindow_methodology_flags_populated":flags_populated,
   "manual_review_status":q["review_status"]
  })
 snapshot_fields=list(snapshots[0].keys()); htf_fields=list(htf_rows[0].keys())
 snapshot_data=csv_bytes(snapshots,snapshot_fields); htf_data=csv_bytes(htf_rows,htf_fields)
 hashes={
  "raw_1m_csv":{s:digest(RAW/f"{s}_1m_sample.csv") for s in SYMBOLS},
  "common_nq_es_1m":digest(COMMON),"full_session_audit":digest(AUDIT),
  "prewindow_manifest":digest(MANIFEST),
  "candidate_inventory":digest(CANDIDATES),"manual_queue":digest(QUEUE),
  "htf_parquet":{f"{s}_{tf}m":digest(DER/f"{s}_{tf}m.parquet") for s in SYMBOLS for tf in TIMEFRAMES}
 }
 return {
  "section":477,"scope":"six-case data-readiness and as-of timestamp audit only; no swing selection or SMT adjudication",
  "source":{
   "provider":"MultiAlphas public ES/NQ/MNQ 1-minute CSV samples",
   "source_url":audit["source_url"],"timestamp_convention":audit["timestamp_convention"],
   "session_convention":audit["session_convention"],"expected_full_session_minutes":1380,
   "all_three_common_minute_rows_in_full_archive":audit["timestamp_alignment"]["all_three_common"],
   "archive_date_range":audit["symbols"]["MNQ"]["date_range"],
   "raw_rows":{"MNQ":audit["symbols"]["MNQ"]["rows"],"NQ":audit["symbols"]["NQ"]["rows"],"ES":audit["symbols"]["ES"]["rows"]},
   "archive_timestamp_mismatches":audit["timestamp_alignment"],
   "observed_short_sessions":audit["observed_short_session_dates_common"],
   "htf_bar_anchor":"18:00 America/New_York",
   "limitations":audit["limitations"],"hashes":hashes
  },
  "coverage":{
   "cases":len(cases),"target_dates":[x["trading_date"] for x in cases],
   "full_1380_minute_common_sessions":sum(x["common_1m_rows"]==1380 for x in cases),
   "common_1m_rows_across_target_dates":sum(x["common_1m_rows"] for x in cases),
   "raw_symbol_rows_complete_for_all_cases":all(all(v==1380 for v in x["raw_rows_by_symbol"].values()) for x in cases),
   "no_missing_or_irregular_1m_timestamps":True,
   "event_cutoffs":len(snapshots),"last_completed_1m_bars_asof_cutoff":len(snapshots),
   "htf_availability_rows":len(htf_rows),"htf_bars_complete_for_all_cases":len(htf_rows)==54,
   "htf_bucket_boundaries_aligned_across_mnq_nq_es":True,
   "prewindow_context_complete_cases":sum(x["prewindow_context_status"]=="complete" for x in cases),
   "prewindow_methodology_flags_populated":sum(len(x["prewindow_methodology_flags_populated"]) for x in cases)
  },
  "cases":cases,
  "asof_semantics":{
   "one_minute_source_timestamp":"bar start in UTC",
   "bar_ohlcv_available_at":"bar start plus one minute",
   "snapshot_rule":"For a cutoff at T, use the 1m bar starting at T-1m; never use the bar starting at T as if its OHLC were already complete.",
   "htf_rule":"Use only complete HTF bars with bucket_end less than or equal to the decision cutoff.",
   "no_lookahead_checks_passed":True
  },
  "outputs":{
   "snapshot_csv":"reports/fede_protected_swing_case_bar_snapshots_section477_2026-12-13.csv",
   "snapshot_csv_sha256":sha256(snapshot_data).hexdigest(),"snapshot_rows":len(snapshots),
   "htf_csv":"reports/fede_protected_swing_case_htf_availability_section477_2026-12-13.csv",
   "htf_csv_sha256":sha256(htf_data).hexdigest(),"htf_rows":len(htf_rows)
  },
  "raw_price_values_published":False,
  "interpretation_limits":[
   "Common minute timestamps establish bar-time alignment, not tick-level or intrabar event order.",
   "The source is a public MultiAlphas sample, not a certified original Fede execution/data feed.",
   "1m OHLCV does not include true aggressor-side volume, BBO or market depth.",
   "The 4h/15m/60m derived bars use an 18:00 ET anchor; compare this convention with Fede's chart platform before structural labels.",
   "The prewindow context snapshots are complete but Daily Bias and other methodology decision flags remain blank/NA.",
   "This audit does not compute SMT, choose a protected swing, establish direction or generate a trade signal."
  ],
  "source_selector_certified":False,"protected_swings_selected":0,"smt_adjudications":0,
  "trade_signals":0,"backtest_trades":0,"live_orders":0,"execution_authorized":False
 },snapshot_data,htf_data

def main():
 r,snap,htf=build()
 (REPORTS/"fede_protected_swing_case_bar_snapshots_section477_2026-12-13.csv").write_bytes(snap)
 (REPORTS/"fede_protected_swing_case_htf_availability_section477_2026-12-13.csv").write_bytes(htf)
 PUBLIC.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"section":477,"cases":r["coverage"]["cases"],
  "common_1m_rows":r["coverage"]["common_1m_rows_across_target_dates"],
  "snapshots":r["outputs"]["snapshot_rows"],"htf_rows":r["outputs"]["htf_rows"],
  "snapshot_sha256":r["outputs"]["snapshot_csv_sha256"],"htf_sha256":r["outputs"]["htf_csv_sha256"]},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
