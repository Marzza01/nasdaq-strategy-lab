"""Metadata-only prospective validation intake. No outcome access or holdout certification."""
from pathlib import Path
from datetime import date,datetime,timedelta,timezone
from zoneinfo import ZoneInfo
from hashlib import sha1,sha256
import json
import pandas as pd
from fede_2026_asia_pm_candidates import ROOT,DATA
from fede_october_native_data414 import MONTHS,TICKS,file_hash,SAMPLE_SHA
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
PUBLIC=ROOT/"reports/fede_validation_intake_section461_2026-12-13.json"
COVERAGE=ROOT/"reports/fede_validation_coverage_section212_2026-12-10.json"
COVERAGE_BLOB="34fb154a213286e8a05eb7a1de99dc0ef4b948f9"
FLAGS=dict(source_model_certified=False,holdout_certified=False,performance_validated=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def clock(v):
    if not isinstance(v,str):raise ValueError("ISO timestamp required")
    t=datetime.fromisoformat(v)
    if t.utcoffset() is None:raise ValueError("Offset required")
    return t.astimezone(timezone.utc)
def is_sha(v):return isinstance(v,str) and len(v)==64 and all(c in "0123456789abcdef" for c in v)
def span(a,b):
    a,b=clock(a),clock(b)
    if a>=b:raise ValueError("Positive half-open interval required")
    return a,b
def overlaps(a,b):return max(a[0],b[0])<min(a[1],b[1])
def coverage_from_report(raw):
    """Pin the known archive manifest, not merely its caller-supplied hashes."""
    canonical_raw=raw.replace(b"\r\n",b"\n")
    identity=sha1(b"blob "+str(len(canonical_raw)).encode("ascii")+b"\0"+canonical_raw).hexdigest()
    if identity!=COVERAGE_BLOB:
        raise ValueError("Known coverage report identity changed")
    return json.loads(raw)

def exposed_inventory():
    raw=COVERAGE.read_bytes()
    r=coverage_from_report(raw)
    if r["untouched_holdout_windows"]!=0 or any(x["untouched_holdout_eligible"] for x in r["rows"]):raise ValueError("Unexpected prior coverage designation")
    files=[]
    for item in r["sources"]:
        p=MONTHS/item["file"]
        if file_hash(p)!=item["sha256"]:raise ValueError("Exposed file changed")
        x=pd.read_parquet(p,columns=["ts"]).ts
        if x.empty:raise ValueError("Empty archive")
        files.append(dict(file=p.name,sha256=item["sha256"],start=x.min().isoformat(),
            end=(x.max()+pd.Timedelta(seconds=10)).isoformat(),basis="whole-file conservative envelope"))
    if file_hash(DATA)!=r["baseline_sha256"]:raise ValueError("Baseline identity changed")
    x=pd.to_datetime(pd.read_csv(DATA,usecols=["timestamp"]).timestamp,utc=True,errors="raise")
    files.append(dict(file=DATA.name,sha256=r["baseline_sha256"],start=x.min().isoformat(),
        end=(x.max()+pd.Timedelta(minutes=1)).isoformat(),basis="whole-file conservative envelope"))
    if file_hash(TICKS)!=SAMPLE_SHA:raise ValueError("Tick sample identity changed")
    x=pd.read_parquet(TICKS,columns=["ts"]).ts
    files.append(dict(file=TICKS.name,sha256=SAMPLE_SHA,start=x.min().isoformat(),
        end=(x.max().floor("s")+pd.Timedelta(seconds=1)).isoformat(),basis="conservative second envelope"))
    return dict(files=files,coverage_report_sha256=sha256(raw).hexdigest(),prior_windows=len(r["rows"]),
        reconciled_post_roll_windows=sum(v["post_roll_complete_context_exact_ohlcv"] for v in r["coverage_by_window"].values()),
        previously_exposed_archive_only=True,inventory_exhaustive=False,untouched_holdout_windows=0)
def inspect_v1(q,inventory):
    required={"protocol","data"}
    if not isinstance(q,dict) or set(q)!=required:raise ValueError("Exact intake envelope required")
    p,d=q["protocol"],q["data"]
    if set(p)!={"version","rules_sha256","costs_sha256","selection_sha256","frozen_at","source_adjudication_ref","independent_reviewer_ref"}:raise ValueError("Explicit protocol fields required")
    if set(d)!={"file_sha256","provider","contract","clock_basis","cadence_seconds","start","end","first_access_at","permission_ref","provenance_ref","unseen_attestation_ref"}:raise ValueError("Explicit data fields required")
    if p["version"] not in ("august_2026","october_2026","november_2026"):raise ValueError("Separate version required")
    for k in ("rules_sha256","costs_sha256","selection_sha256"):
        if p[k] is not None and not is_sha(p[k]):raise ValueError("Invalid protocol hash")
    if not is_sha(d["file_sha256"]):raise ValueError("Invalid file identity")
    interval=span(d["start"],d["end"])
    if type(d["cadence_seconds"]) is not int or d["cadence_seconds"] not in (1,10,15,30,60):raise ValueError("Explicit cadence required")
    def supplied(v):return isinstance(v,str) and bool(v.strip())
    blockers=[]
    for k in ("rules_sha256","costs_sha256","selection_sha256","source_adjudication_ref","independent_reviewer_ref"):
        if not supplied(p[k]):blockers.append("missing_protocol_"+k)
    if p["frozen_at"] is None or d["first_access_at"] is None:blockers.append("freeze_access_order_unestablished")
    elif clock(p["frozen_at"])>=clock(d["first_access_at"]):blockers.append("freeze_not_before_first_access")
    for k in ("provider","contract","clock_basis","permission_ref","provenance_ref","unseen_attestation_ref"):
        if not supplied(d[k]):blockers.append("missing_data_"+k)
    if d["clock_basis"] not in ("exchange_event","vendor_receive","platform_bar_clock"):blockers.append("clock_basis_unresolved")
    matches=[x["file"] for x in inventory["files"] if x["sha256"]==d["file_sha256"]]
    collisions=[x["file"] for x in inventory["files"] if overlaps(interval,span(x["start"],x["end"]))]
    if matches:blockers.append("previously_exposed_file_identity")
    if collisions:blockers.append("previously_exposed_time_envelope")
    return dict(format="fede_prospective_validation_intake/v1",protocol_sha256=digest(p),metadata_sha256=digest(d),
        inventory_sha256=digest(inventory),exact_file_matches=matches,overlapping_exposed_envelopes=collisions,
        blockers=blockers,metadata_screen_clear=not blockers,manual_independent_admission_required=True,
        declared_evidence_not_authenticated=True,coverage_not_checked=True,inventory_exhaustive=False,**FLAGS)

# Section 627: date-level exclusion for prospective daily P&L. The archived
# Section 461 report remains reproducible via inspect_v1/build.
DATE_REPORT=ROOT/"reports/fede_2026_subminute_coverage_2026-12-08.json"
DATE_REPORT_BLOB="15c14e9aa45e13d4d3450cfa40985871d04c1995"

def date_label(value):
    if not isinstance(value,str):
        raise ValueError("Explicit ISO civil date required")
    d=date.fromisoformat(value)
    if d.isoformat()!=value:
        raise ValueError("Canonical ISO civil date required")
    return d

def ny_date_span(interval):
    """Civil NY dates touched by a positive half-open UTC interval."""
    ny=ZoneInfo("America/New_York")
    return (interval[0].astimezone(ny).date(),
            (interval[1]-timedelta(microseconds=1)).astimezone(ny).date())

def known_dates_from_report(raw):
    canonical_raw=raw.replace(b"\r\n",b"\n")
    identity=sha1(b"blob "+str(len(canonical_raw)).encode("ascii")+b"\0"+canonical_raw).hexdigest()
    if identity!=DATE_REPORT_BLOB:
        raise ValueError("Known exposure report identity changed")
    r=json.loads(raw)
    dates=[date_label(x["research_date"]) for x in r["asia_by_date"]]
    if len(dates)!=132 or len(set(dates))!=132:
        raise ValueError("Unexpected known research date inventory")
    examples={date_label(x) for x in r["source_examples"]}
    return sorted(d.isoformat() for d in set(dates)|examples)

M3_INVENTORY_REPORT=ROOT/"reports/fede_2026_m3_subminute_intake_2026-12-10.json"
M3_INVENTORY_BLOB="b5c57539584475028ec440e94d43ac0c75d9e45a"

def known_m3_archive_from_report(raw):
    """Historical inventory exclusions, not re-authentication of market data."""
    canonical_raw=raw.replace(b"\r\n",b"\n")
    identity=sha1(b"blob "+str(len(canonical_raw)).encode("ascii")+b"\0"+canonical_raw).hexdigest()
    if identity!=M3_INVENTORY_BLOB:
        raise ValueError("Known M3 inventory report identity changed")
    r=json.loads(raw)
    files=[]
    for item in r["files"]:
        name=Path(item["file"]).name
        first,last=clock(item["first_utc"]),clock(item["last_utc"])
        if first>last or not is_sha(item["sha256"]):
            raise ValueError("Invalid archived metadata")
        # Conservative envelope: include the full final bar or second.
        if name.endswith("_1m.parquet"):end=last+timedelta(minutes=1)
        elif name.endswith("_30s.parquet"):end=last+timedelta(seconds=30)
        elif ".bars.10s." in name:end=last+timedelta(seconds=10)
        elif name.endswith("_ticks.parquet") or ".tick." in name:
            end=last.replace(microsecond=0)+timedelta(seconds=1)
        else:raise ValueError("Unknown historical archive cadence")
        files.append(dict(file=name,sha256=item["sha256"],start=first.isoformat(),
            end=end.isoformat(),basis="pinned M3 inventory metadata; conservative envelope"))
    if len(files)!=9 or len({x["sha256"] for x in files})!=9:
        raise ValueError("Unexpected M3 archive inventory")
    return files

def exposed_inventory_daily():
    """Known exclusions only, never an exhaustive exposure attestation."""
    raw=DATE_REPORT.read_bytes()
    dates=known_dates_from_report(raw)
    m3_raw=M3_INVENTORY_REPORT.read_bytes()
    archived=known_m3_archive_from_report(m3_raw)
    inventory=exposed_inventory()
    known={x["sha256"]:x for x in inventory["files"]}
    for item in archived:
        prior=known.get(item["sha256"])
        if prior is not None:
            if prior["file"]!=item["file"] or span(prior["start"],prior["end"])!=span(item["start"],item["end"]):
                raise ValueError("Known archive metadata disagreement")
        else:
            inventory["files"].append(item)
            known[item["sha256"]]=item
    return dict(inventory,known_exposed_ny_dates=dates,
                m3_inventory_report_sha256=sha256(m3_raw).hexdigest(),
                m3_inventory_report_canonical_sha256=sha256(m3_raw.replace(b"\r\n",b"\n")).hexdigest(),
                date_report_sha256=sha256(raw).hexdigest(),
                date_report_canonical_sha256=sha256(raw.replace(b"\r\n",b"\n")).hexdigest())

def inspect(q,inventory):
    """Daily screen, independent of provider, resolution and contract.

    Whole-file envelopes are conservative, including their NY civil dates.
    Unknown inventory completeness still requires independent admission.
    """
    r=inspect_v1(q,inventory)
    d=q["data"]
    first,last=ny_date_span(span(d["start"],d["end"]))
    known=inventory.get("known_exposed_ny_dates")
    if known is None:
        r["blockers"].append("missing_known_ny_date_inventory")
        known=[]
    if not isinstance(known,list):
        raise ValueError("Known dates must be a list")
    known=[date_label(x) for x in known]
    if len(set(known))!=len(known):
        raise ValueError("Duplicate known date")
    explicit=sorted(x.isoformat() for x in known if first<=x<=last)
    envelope_days=[]
    for f in inventory["files"]:
        a,b=ny_date_span(span(f["start"],f["end"]))
        if max(first,a)<=min(last,b):
            envelope_days.append(f["file"])
    if explicit or envelope_days:
        r["blockers"].append("previously_exposed_ny_civil_date")
    r.update(format="fede_prospective_validation_intake/v2",
             candidate_ny_dates_inclusive=[first.isoformat(),last.isoformat()],
             overlapping_known_ny_dates=explicit,
             overlapping_exposed_envelope_dates=envelope_days,
             metadata_screen_clear=not r["blockers"])
    return r


def screen_candidate(q):
    """Operational metadata screen. Callers cannot supply the inventory.

    Existing inspect(q, inventory) remains a pure comparison helper for tests.
    A clear screen never constitutes independent admission.
    """
    result=inspect(q,exposed_inventory_daily())
    return dict(result,inventory_loaded_from_project=True,
                independent_admission_granted=False)

def screen_file(request_path,output_path):
    """Read bounded metadata JSON and exclusively create its review artifact."""
    from fede_local_journal_ui import strict_json
    with Path(request_path).open("rb") as source:
        raw=source.read(256*1024+1)
    if len(raw)>256*1024:
        raise ValueError("Metadata request exceeds 256 KiB")
    q=strict_json(raw.decode("utf-8-sig"))
    r=screen_candidate(q)
    r["request_file_sha256"]=sha256(raw).hexdigest()
    write_new(output_path,canonical(r).encode("utf-8"))
    return r

def fixture():
    return dict(protocol=dict(version="august_2026",rules_sha256="a"*64,costs_sha256="b"*64,selection_sha256="c"*64,
        frozen_at="2027-01-01T00:00:00+00:00",source_adjudication_ref="synthetic",independent_reviewer_ref="synthetic"),
        data=dict(file_sha256="d"*64,provider="synthetic",contract="MNQH7",clock_basis="vendor_receive",cadence_seconds=30,
        start="2027-01-04T12:00:00+00:00",end="2027-01-04T16:00:00+00:00",first_access_at="2027-01-05T00:00:00+00:00",
        permission_ref="synthetic",provenance_ref="synthetic",unseen_attestation_ref="synthetic"))
def build():
    i=exposed_inventory();q=fixture();x=i["files"][0]
    q["data"].update(file_sha256=x["sha256"],start=x["start"],end=x["end"])
    return dict(section=461,inventory=i,exposed_file_screen=inspect_v1(q,i),synthetic_clear_metadata=inspect_v1(fixture(),i),
        actual_new_data_acquired=False,actual_protocol_frozen=False,no_outcomes_accessed=True,**FLAGS)
if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    if args.request is None and args.output is None:
        r=build();write_new(PUBLIC,canonical(r).encode("utf-8"));print("INVENTORY",r["inventory"],"EXPOSED",r["exposed_file_screen"]["blockers"],"SYNTHETIC",r["synthetic_clear_metadata"]["blockers"],"SHA",digest(r),flush=True)
    elif args.request is None or args.output is None:
        parser.error("Both --request and --output required")
    else:
        r=screen_file(args.request,args.output)
        print("METADATA_SCREEN_CLEAR",r["metadata_screen_clear"],"BLOCKERS",r["blockers"],"SHA",digest(r),flush=True)
        raise SystemExit(0 if r["metadata_screen_clear"] else 2)

