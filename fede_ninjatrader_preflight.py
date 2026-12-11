"""Local read-only startup checks; never authenticate provider or account."""
from datetime import datetime
from pathlib import Path
from fede_live_observer import Observer
from fede_live_market_calendar import review
from fede_ninjatrader_spool import FEED,validate_permission
from fede_2026_model_review_contract import validate_htf_history
from fede_local_journal_ui import strict_json
from fede_2026_opportunity_ledger_review import clock

ROOT=Path(__file__).resolve().parent

def inspect(*,day,session,contract,db,spool,permission_path,permission,now,history_path=None):
    now=clock(now)
    o=Observer(day=day,session=session,feed_id=FEED,contract=contract,input_kind="external_unverified")
    calendar=review(day,session,contract)
    paths={k:Path(p).resolve() for k,p in dict(db=db,spool=spool,permission=permission_path,
        **({"history":history_path} if history_path is not None else {})).items()}
    if any(p==ROOT or ROOT in p.parents for p in paths.values()):
        raise ValueError("Capture files must be outside repository")
    if len(set(paths.values()))!=len(paths):raise ValueError("Capture paths must be distinct")
    folder=paths["spool"]
    if not folder.is_dir():raise ValueError("Private spool directory must exist")
    if any(folder in p.parents for k,p in paths.items() if k!="spool"):
        raise ValueError("Keep database and declarations outside spool")
    if paths["db"].exists() and not paths["db"].is_file():raise ValueError("Invalid database path")
    if not paths["db"].parent.is_dir():raise ValueError("Database parent directory must exist")
    for key in ("permission","history"):
        if key in paths and not paths[key].is_file():raise ValueError("Declaration file must exist")
    validate_permission(permission,contract=contract,now=now)
    blockers=list(calendar["blockers"])
    if (folder/"FAULT").exists():blockers.append("exporter_fault_present")
    if clock(datetime.fromisoformat(permission["expires_at"]))<o.end:
        blockers.append("declared_permission_expires_before_session_end")
    if now>=o.end and not paths["db"].exists():blockers.append("session_ended_without_existing_database")
    db_snapshot=None
    if paths["db"].exists():
        from fede_live_observer_store import ObserverStore
        db_snapshot=ObserverStore.inspect_existing(paths["db"],day=day,session=session,
            feed_id=FEED,contract=contract,input_kind="external_unverified")
        if db_snapshot["halt"] is not None and db_snapshot["halt"] not in ("transport:disconnected","transport:stale_data"):
            blockers.append("database_requires_manual_reconciliation")
        if any(v is not None and clock(datetime.fromisoformat(v))>now for v in
                (db_snapshot["last_received_at"],db_snapshot["last_recovery_at"])):
            blockers.append("database_receipt_clock_ahead")
    history_hash=None;history_minutes=None;history_available_at=None
    if history_path is not None:
        history=strict_json(paths["history"].read_text(encoding="utf-8"))
        parts,plan=validate_htf_history(history,config_sha256=o.config_sha256,input_kind="external_unverified",
            feed_id=FEED,contract=contract,origin=o.prefix_start,cut=min(now,o.end))
        history_hash=history["payload_sha256"];history_minutes=sum(map(len,parts))
        history_available_at=history["payload"]["available_at"]
    phase="before_prefix" if now<o.prefix_start else "session_ended" if now>=o.end else "capture_interval"
    return dict(day=day.isoformat(),session=session,contract=contract,config_sha256=o.config_sha256,
        prefix_start=o.prefix_start.isoformat(),start=o.start.isoformat(),end=o.end.isoformat(),
        phase=phase,existing_database=db_snapshot is not None,database_snapshot=db_snapshot,
        database_content_validated=db_snapshot is not None,history_file_present=history_path is not None,
        history_content_validated=history_hash is not None,history_sha256=history_hash,
        history_minutes=history_minutes,history_declared_available_at=history_available_at,
        permission_declaration_checked=True,provider_entitlement_verified=False,
        private_storage_and_cloud_sync_verified=False,native_exporter_verified=False,live_feed_authenticated=False,
        demo_account_verified=False,execution_authorized=False,blockers=blockers,
        local_startup_checks_passed=not blockers)
