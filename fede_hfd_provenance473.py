"""HFD MNQ sample provenance audit; no download, no entitlement or holdout promotion."""
from pathlib import Path
from hashlib import sha256
from math import gcd
import json
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from hfd_mnq_tick_intake import validate_file
from fede_october_native_data414 import TICKS,SAMPLE_SHA
from fede_local_journal_store import canonical,digest
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_hfd_provenance_section473_2026-12-13.json"
PRIOR=ROOT/"reports/hfd_mnq_tick_sample_validation_2026-12-05.json"
SOURCES=dict(checked_date="2026-12-13",schema_url="https://historicalfuturesdata.com/en/docs",
    sample_url="https://historicalfuturesdata.com/en/browse/MNQ",
    sample_terms_url="https://historicalfuturesdata.com/en/samples",
    documented_clock="vendor_receive",documented_storage_precision="ns",
    public_mnq_sample=dict(contract="MNQZ6",utc_date="2026-11-09",records=3254762),
    es_nq_pack_license_not_exact_mnq_entitlement=True,
    sample_available_without_account=True,full_archive_paid=True,
    independent_exchange_clock_not_supplied=True)
def timestamp_audit(ns):
    if len(ns)<2 or np.any(ns[1:]<ns[:-1]):raise ValueError("Ordered timestamp vector required")
    ds=np.diff(ns);positive=ds[ds>0]
    if len(positive)==0:raise ValueError("No positive timestamp differences")
    return dict(rows=len(ns),equal_adjacent=int(np.count_nonzero(ds==0)),
        positive_delta_gcd_ns=int(np.gcd.reduce(positive)),
        on_millisecond_grid=int(np.count_nonzero(ns%1000000==0)),
        off_millisecond_grid=int(np.count_nonzero(ns%1000000!=0)),
        minimum_positive_delta_ns=int(positive.min()),
        observed_grid_not_clock_accuracy=True)
def build():
    stats=validate_file(TICKS,expected_symbol="MNQZ6")
    prior=json.loads(PRIOR.read_text(encoding="utf-8-sig"))
    if stats["sha256"]!=SAMPLE_SHA or prior["validation"]["sha256"]!=SAMPLE_SHA:raise ValueError("Sample identity mismatch")
    if any(stats[k]!=prior["validation"][k] for k in ("rows","volume_sum","trade_count_sum","duplicate_timestamp_rows")):raise ValueError("Prior count mismatch")
    p=pq.ParquetFile(TICKS);ts=p.read(columns=["ts"]).to_pandas().ts.astype("int64").to_numpy()
    clock=timestamp_audit(ts)
    if clock["rows"]!=SOURCES["public_mnq_sample"]["records"]:raise ValueError("Public sample count mismatch")
    return dict(section=473,source_documentation=SOURCES,local_sample_sha256=SAMPLE_SHA,
        local_bytes=TICKS.stat().st_size,local_schema_names=p.schema_arrow.names,
        parquet_custom_metadata_keys=len(p.metadata.metadata or {}),parquet_row_groups=p.num_row_groups,
        timestamp_audit=clock,previous_validation_sha256=sha256(PRIOR.read_bytes()).hexdigest(),
        previously_reconciled_10s_bars=prior["reconciliation"]["matched_bars"],
        prior_reconciliation_not_rerun=True,public_description_matches_local=True,
        documented_provider_clock="vendor_receive",local_file_provider_checksum_verified=False,
        local_file_clock_independently_authenticated=False,exchange_event_order_certified=False,
        exact_mnq_permission_record_verified=False,exchange_coverage_certified=False,
        original_fede_feed_matched=False,holdout_certified=False,source_model_certified=False,
        execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("CLOCK",r["timestamp_audit"],"SHA",digest(r),flush=True)
