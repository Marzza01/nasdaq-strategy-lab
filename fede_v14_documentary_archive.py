"""Segregated retrospective archive of v14 adjudications and reservation snapshots."""
from datetime import datetime,timezone
from pathlib import Path
from contextlib import closing
import argparse,json,sqlite3
from fede_2026_legacy_schema_review import review_adjudication,review_reservation,digest
from fede_2026_opportunity_ledger_review import clock,ident
from fede_local_journal_ui import strict_json

SCHEMA="fede_v14_documentary_archive/v1"
KINDS=("adjudication","reservation")
COLS=("trading_date","session","trade_id","risk_fraction","outcome","entry_timestamp")

def stamp(v):
    if not isinstance(v,str):raise ValueError("Explicit ISO clock required")
    return clock(datetime.fromisoformat(v))

def make(*,kind,source_ref,locator,record,observed_at,availability=None):
    if kind not in KINDS or not isinstance(record,dict):raise ValueError("Legacy record kind or shape")
    observed=clock(observed_at)
    av=None
    if availability is not None:
        if not isinstance(availability,dict) or set(availability)!={"known_at","evidence_ref"}:
            raise ValueError("Exact availability assertion required")
        known=clock(availability["known_at"])
        if known>observed:raise ValueError("Availability after observation")
        av=dict(known_at=known.isoformat(),evidence_ref=ident(availability["evidence_ref"]))
    # Copy through canonical JSON; retain original field values, never relabel ASIA.
    raw=json.loads(json.dumps(record,allow_nan=False,ensure_ascii=True))
    identity=dict(kind=kind,source_ref=ident(source_ref),locator=ident(locator))
    p=dict(schema=SCHEMA,identity=identity,archive_id=digest(identity),record=raw,
        record_sha256=digest(raw),observed_at=observed.isoformat(),availability=av)
    envelope=dict(payload=p,archive_sha256=digest(p))
    inspect(envelope,as_of=observed)
    return envelope

def inspect(envelope,*,as_of):
    cut=clock(as_of)
    if not isinstance(envelope,dict) or set(envelope)!={"payload","archive_sha256"}:raise ValueError("Exact archive envelope required")
    p=envelope["payload"]
    if (not isinstance(p,dict) or set(p)!={"schema","identity","archive_id","record","record_sha256","observed_at","availability"}
        or p["schema"]!=SCHEMA or digest(p)!=envelope["archive_sha256"]):
        raise ValueError("Archive digest or schema mismatch")
    i=p["identity"]
    if not isinstance(i,dict) or set(i)!={"kind","source_ref","locator"} or i["kind"] not in KINDS:
        raise ValueError("Archive identity shape")
    ident(i["source_ref"]);ident(i["locator"])
    if p["archive_id"]!=digest(i) or p["record_sha256"]!=digest(p["record"]):
        raise ValueError("Archive record identity mismatch")
    observed=stamp(p["observed_at"])
    if p["observed_at"]!=observed.isoformat() or observed>cut:
        raise ValueError("Archive observation after cutoff or noncanonical")
    av=p["availability"];known=None
    if av is not None:
        if set(av)!={"known_at","evidence_ref"}:raise ValueError("Availability shape")
        known=stamp(av["known_at"]);ident(av["evidence_ref"])
        if known>observed or av["known_at"]!=known.isoformat():raise ValueError("Invalid availability chronology")
    if i["kind"]=="adjudication":
        r=review_adjudication(record=p["record"],as_of=cut,record_known_at=known)
    else:
        r=review_reservation(row=p["record"],as_of=cut)
    timing=r["clock_review"]
    # Compatible time is only a display classification. Do not copy root assertions.
    blockers=list(r["blockers"])
    if known is None and "record_availability_unresolved" not in blockers:blockers.append("record_availability_unresolved")
    return dict(archive_id=p["archive_id"],archive_sha256=envelope["archive_sha256"],kind=i["kind"],
        source_ref=i["source_ref"],locator=i["locator"],record_sha256=p["record_sha256"],
        observed_at=p["observed_at"],availability=av,review_cutoff=cut.isoformat(),
        legacy_session=timing["legacy_session"],compatible_review_session=timing["compatible_root_session"],
        ny_civil_date=timing["ny_civil_date"],clock_status=timing["status"],blockers=blockers,
        status="abstain_or_review",legacy_review=r,retrospective_only=True,
        availability_authenticated=False,source_assertions_added=0,operational_ledger_migrated=False,
        execution_authorized=False,backtest_trades=0)

def batch(envelopes,*,as_of):
    if not isinstance(envelopes,list):raise ValueError("Archive list required")
    cut=clock(as_of);rows=[];seen=set()
    for e in envelopes:
        r=inspect(e,as_of=cut);k=r["archive_id"]
        if k in seen:raise ValueError("Duplicate or conflicting archive locator")
        seen.add(k);rows.append(r)
    rows.sort(key=lambda r:r["archive_id"])
    p=dict(schema=SCHEMA,review_cutoff=cut.isoformat(),rows=rows,records=len(rows),
        cross_kind_link_inferred=False,actual_trade_count=None,execution_authorized=False,backtest_trades=0)
    return dict(payload=p,payload_sha256=digest(p))

def read_reservations(path,*,source_ref,observed_at):
    """Read an explicit existing v14 database, never instantiate legacy guard."""
    p=Path(path).resolve(strict=True)
    if not p.is_file():raise ValueError("Existing SQLite file required")
    with closing(sqlite3.connect(p.as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("PRAGMA query_only=ON");db.execute("PRAGMA trusted_schema=OFF")
        db.execute("BEGIN")
        schema=db.execute("SELECT type FROM sqlite_master WHERE name='session_ledger'").fetchall()
        if schema!=[("table",)]:raise ValueError("Exact legacy table required")
        cols=db.execute("PRAGMA table_info(session_ledger)").fetchall()
        if tuple(c[1] for c in cols)!=COLS or tuple(c[5] for c in cols)!=(1,2,0,0,0,0):
            raise ValueError("Legacy reservation schema mismatch")
        data=db.execute("SELECT trading_date, session, trade_id, risk_fraction, outcome, entry_timestamp FROM session_ledger ORDER BY trading_date,session").fetchall()
        db.rollback()
    return [make(kind="reservation",source_ref=source_ref,
        locator=json.dumps([r[0],r[1]],separators=(",",":")),record=dict(zip(COLS,r,strict=True)),
        observed_at=observed_at) for r in data]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-ref",required=True);p.add_argument("--output",type=Path,required=True)
    sub=p.add_subparsers(dest="kind",required=True)
    a=sub.add_parser("adjudication");a.add_argument("--input",type=Path,required=True);a.add_argument("--locator",required=True)
    a.add_argument("--known-at",type=datetime.fromisoformat);a.add_argument("--evidence-ref")
    b=sub.add_parser("reservation");b.add_argument("--input",type=Path,required=True)
    args=p.parse_args();now=datetime.now(timezone.utc)
    if args.kind=="adjudication":
        if (args.known_at is None)!=(args.evidence_ref is None):p.error("Both availability fields or neither")
        av=None if args.known_at is None else dict(known_at=args.known_at,evidence_ref=args.evidence_ref)
        envelopes=[make(kind=args.kind,source_ref=args.source_ref,locator=args.locator,
            record=strict_json(args.input.read_text(encoding="utf-8-sig")),observed_at=now,availability=av)]
    else:envelopes=read_reservations(args.input,source_ref=args.source_ref,observed_at=now)
    result=dict(archive=envelopes,review=batch(envelopes,as_of=now))
    with args.output.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,ensure_ascii=True);f.write(chr(10))

if __name__=="__main__":main()
