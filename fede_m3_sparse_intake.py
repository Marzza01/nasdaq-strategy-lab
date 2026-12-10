"""Databento sparse 1s intake diagnostic; does not authenticate delivery or authorize M3."""
from pathlib import Path
import json
import pandas as pd
from fede_2026_m3_subminute_intake import (
    ROOT,DATA,START,CUT,END,SYMBOLS,read_normalized,aggregate,reconcile,hash_file,
    PUBLIC as PRIOR)

PUBLIC=ROOT/"reports/fede_m3_sparse_intake_section219_2026-12-10.json"
DOCS="https://databento.com/docs/schemas/ohlcv"
COST="https://databento.com/docs/api-historical/metadata/metadata-get-cost?lang=python"
KEYS={"provider","dataset","schema","stype_in","symbol","start","end","delivery_ref",
      "normalized_sha256","declared_record_count","original_delivery_sha256","unlimited_request"}

def request(symbol):
    if symbol not in SYMBOLS:raise ValueError("Explicit dated contract required")
    return dict(dataset="GLBX.MDP3",schema="ohlcv-1s",stype_in="raw_symbol",
        symbols=[symbol],start=START.isoformat(),end=END.isoformat())

def audit(*,path,manifest,baseline=None):
    if set(manifest)!=KEYS:raise ValueError("Exact delivery manifest required")
    symbol=manifest["symbol"];req=request(symbol)
    if any(manifest[k]!=v for k,v in dict(provider="Databento",dataset=req["dataset"],
        schema=req["schema"],stype_in=req["stype_in"],start=req["start"],end=req["end"]).items()) or manifest["unlimited_request"] is not True:
        raise ValueError("Wrong request identity or limited delivery")
    for k in ("original_delivery_sha256","normalized_sha256"):
        x=manifest[k]
        if not isinstance(x,str) or len(x)!=64 or any(c not in "0123456789abcdef" for c in x):
            raise ValueError("SHA256 required")
    if not isinstance(manifest["delivery_ref"],str) or not manifest["delivery_ref"].strip():raise ValueError("Delivery reference required")
    if type(manifest["declared_record_count"]) is not int or manifest["declared_record_count"]<0:raise ValueError("Explicit record count required")
    before=hash_file(path)
    if before!=manifest["normalized_sha256"]:raise ValueError("Normalized file hash mismatch")
    frame=read_normalized(path,symbol,1)
    if len(frame)!=manifest["declared_record_count"]:raise ValueError("Declared record count mismatch")
    base=Path(baseline) if baseline is not None else DATA.with_name(SYMBOLS[symbol]+"_1m_sample.csv")
    bh=hash_file(base)
    half=aggregate(frame,1,30);minute=aggregate(frame,1,60);checks=reconcile(minute,base)
    p=half[half.index<CUT];want=pd.date_range(START,CUT,freq="30s",inclusive="left")
    full=pd.date_range(START,END,freq="30s",inclusive="left")
    # Sparse records may mean no trades or incomplete delivery. We never infer
    # which solely from gaps; exact positive-volume reconciliation is necessary,
    # not independent provenance authentication.
    prefix_nonempty=int(want.isin(p.index).sum())==len(want)
    full_nonempty=int(full.isin(half.index).sum())==len(full)
    prefix_exact=checks["exact_ohlcv_prefix_minutes"]==115
    full_exact=checks["exact_ohlcv_minutes"]==180
    if hash_file(path)!=before or hash_file(base)!=bh:raise ValueError("Input changed during audit")
    return dict(raw_contract=symbol,input_sha256=before,baseline_sha256=bh,
        observed_1s_rows=len(frame),missing_1s_slots=10800-len(frame),
        prefix_nonempty_30s_buckets=len(p),prefix_dense_30s_buckets=int(p.all_slots_present.sum()),
        window_nonempty_30s_buckets=len(half),window_dense_30s_buckets=int(half.all_slots_present.sum()),
        minute_reconciliation=checks,all_prefix_buckets_observed=prefix_nonempty,
        all_window_buckets_observed=full_nonempty,
        sparse_prefix_candidate_for_manual_geometry_review=prefix_nonempty and prefix_exact,
        sparse_full_window_candidate_for_manual_geometry_review=full_nonempty and full_exact,
        dense_prefix_geometry_available=prefix_nonempty and bool(p.all_slots_present.all()) and prefix_exact,
        missing_seconds_certified_no_trade=False,missing_slots_imputed=False,
        manifest_is_caller_declaration=True,delivery_authenticated=False,source_contract_authenticated=False,
        source_trigger_adjudicated=False,execution_authorized=False,backtest_trades=0)

def build():
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    if prior["overlapping_inventory_files"] or prior["new_dataset_downloaded"] or prior["execution_authorized"]:raise ValueError("Prior intake state changed")
    return dict(parent_sha256=hash_file(PRIOR),provider_docs=DOCS,cost_docs=COST,
        schema_semantics="bar-start UTC, provider omits no-trade seconds; absent records alone cannot certify absence of trades",
        requests=[request(s) for s in SYMBOLS],required_manifest_fields=sorted(KEYS),
        prefix_expected_nonempty_buckets=230,window_expected_nonempty_buckets=360,
        prefix_expected_exact_minutes=115,window_expected_exact_minutes=180,
        dense_route_unchanged=True,normalization_requires_original_delivery_and_mapping_review=True,
        source_data_acquired=False,quote_requested=False,quote_usd=None,
        purchase_made=False,source_trigger_adjudicated=False,execution_authorized=False,backtest_trades=0)

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
