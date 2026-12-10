"""Private, single-store SQLite backup, verified restore and explicit-scope JSON export."""
import argparse,json,sqlite3,zipfile
from contextlib import closing
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_local_journal_store import JournalStore,canonical
from fede_local_opportunity_store import OpportunityStore,APP_ID
from fede_day33_opportunity_review import ORIGINS
from fede_2026_asia_pm_candidates import ROOT

KINDS=("journal","opportunities")
PUBLIC=ROOT/"reports/fede_local_journal_backup_2026-12-09.json"
# A bounded archive prevents unexpectedly large expansion in the local tool.
MAX_DB=512*1024*1024
MAX_MANIFEST=65536

def kind_check(kind):
    if kind not in KINDS:raise ValueError("Unknown store kind")
    return kind

def readonly(path):
    p=Path(path).resolve(strict=True)
    if not p.is_file():raise ValueError("Existing SQLite file required")
    return sqlite3.connect(p.as_uri()+"?mode=ro",uri=True,timeout=5)

def identity(conn,kind):
    kind_check(kind)
    version=conn.execute("PRAGMA user_version").fetchone()[0]
    app=conn.execute("PRAGMA application_id").fetchone()[0]
    tables={x[0] for x in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
    expected=(0,{"revisions","trade_owners"}) if kind=="journal" else (APP_ID,{"opportunity_revisions"})
    if version!=1 or (app,tables)!=expected:raise ValueError("Unexpected SQLite store identity/schema")
    if conn.execute("PRAGMA integrity_check").fetchall()!=[("ok",)]:raise ValueError("SQLite integrity check failed")

def inspect_copy(path,kind):
    # Never initialize an empty file or alter a live source; only inspect a private copy.
    with closing(readonly(path)) as conn:identity(conn,kind)
    cls=JournalStore if kind=="journal" else OpportunityStore
    groups={}
    with cls(path) as store:
        with store.transaction():
            if kind=="journal":
                keys=store.conn.execute("SELECT DISTINCT journal_date,session FROM revisions ORDER BY journal_date,session").fetchall()
                groups["supplied_journal"]=[store._history(tuple(k)) for k in keys]
            else:
                keys=store.conn.execute("SELECT DISTINCT origin,opportunity_id FROM opportunity_revisions ORDER BY origin,opportunity_id").fetchall()
                groups={o:[] for o in ORIGINS}
                for k in keys:
                    if k[0] not in ORIGINS:raise ValueError("Unknown stored origin")
                    groups[k[0]].append(store._history(tuple(k)))
    return groups

def summary(groups):
    return {k:{"records":len(v),"revisions":sum(len(h) for h in v)} for k,v in groups.items()}

def snapshot(source,dest,kind):
    # SQLite backup API captures committed pages, including a live WAL.
    with closing(readonly(source)) as src:
        identity(src,kind)
        with closing(sqlite3.connect(dest)) as dst:src.backup(dst)
    return inspect_copy(dest,kind)

def write_new(path,data):
    # Exclusive creation, never truncate a prior backup, database or export.
    p=Path(path);created=False
    try:
        with p.open("xb") as f:
            created=True;f.write(data);f.flush()
    except BaseException:
        if created:p.unlink(missing_ok=True)
        raise
    return p

def manifest(kind,db_bytes,groups):
    return {"format":"fede_private_sqlite_backup_v1","kind":kind,"schema_version":1,
        "created_at":datetime.now(timezone.utc).isoformat(),"database_bytes":len(db_bytes),
        "database_sha256":sha256(db_bytes).hexdigest(),"counts":summary(groups),
        "history_sha256":sha256(canonical(groups).encode("utf-8")).hexdigest(),
        "all_origins_included":kind=="opportunities","encrypted":False,
        "execution_authorized":False}

def read_archive(path,kind,temp):
    kind_check(kind)
    with zipfile.ZipFile(path,"r") as z:
        if sorted(z.namelist())!=["database.sqlite3","manifest.json"]:raise ValueError("Unexpected backup members")
        if z.getinfo("database.sqlite3").file_size>MAX_DB or z.getinfo("manifest.json").file_size>MAX_MANIFEST:
            raise ValueError("Backup exceeds local size limit")
        m=json.loads(z.read("manifest.json"))
        b=z.read("database.sqlite3")
    if not isinstance(m,dict) or m.get("format")!="fede_private_sqlite_backup_v1" or m.get("kind")!=kind or m.get("schema_version")!=1:
        raise ValueError("Backup kind/format mismatch")
    if m.get("database_bytes")!=len(b) or m.get("database_sha256")!=sha256(b).hexdigest():
        raise ValueError("Backup database hash mismatch")
    write_new(temp,b)
    groups=inspect_copy(temp,kind)
    if m.get("counts")!=summary(groups) or m.get("history_sha256")!=sha256(canonical(groups).encode("utf-8")).hexdigest():
        raise ValueError("Backup history mismatch")
    return m,b

def backup(*,kind,source,destination):
    kind_check(kind)
    with TemporaryDirectory() as td:
        root=Path(td);db=root/"snapshot.sqlite3"
        groups=snapshot(source,db,kind)
        if db.stat().st_size>MAX_DB:raise ValueError("Database exceeds local size limit")
        b=db.read_bytes();m=manifest(kind,b,groups);archive=root/"backup.zip"
        with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("database.sqlite3",b);z.writestr("manifest.json",canonical(m))
        checked,_=read_archive(archive,kind,root/"verification.sqlite3")
        if checked!=m:raise ValueError("Archive verification mismatch")
        write_new(destination,archive.read_bytes())
        return m

def verify(*,kind,archive):
    with TemporaryDirectory() as td:
        m,_=read_archive(archive,kind,Path(td)/"verification.sqlite3")
        return m

def restore(*,kind,archive,destination):
    with TemporaryDirectory() as td:
        m,b=read_archive(archive,kind,Path(td)/"verification.sqlite3")
        dest=Path(destination)
        for suffix in ("-wal","-shm","-journal"):
            sidecar=dest.with_name(dest.name+suffix)
            if sidecar.exists() or sidecar.is_symlink():
                raise FileExistsError("SQLite sidecar already exists: "+str(sidecar))
        write_new(dest,b)
        return m

def export_json(*,kind,source,destination,origin=None):
    kind_check(kind)
    if kind=="opportunities" and origin not in ORIGINS:raise ValueError("Explicit opportunity origin required")
    if kind=="journal" and origin is not None:raise ValueError("Supplied journal has no origin field")
    with TemporaryDirectory() as td:
        groups=snapshot(source,Path(td)/"snapshot.sqlite3",kind)
        selected=origin if kind=="opportunities" else "supplied_journal"
        histories=groups[selected]
        out={"format":"fede_private_journal_export_v1","kind":kind,"scope":selected,
            "histories":histories,"record_count":len(histories),"revision_count":sum(len(h) for h in histories),
            "source_evidence_authenticated":False,"import_supported":False,"execution_authorized":False}
        write_new(destination,(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+chr(10)).encode("utf-8"))
        return {k:v for k,v in out.items() if k!="histories"}

def build():
    names=("fede_local_journal_store.py","fede_local_opportunity_store.py")
    return {"input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names},
        "kinds":list(KINDS),"sqlite_online_backup":True,"full_revision_history":True,
        "verify_before_restore":True,"exclusive_destination":True,"opportunity_export_origin_required":True,
        "journal_origin_field":False,"automatic_backup":False,"encrypted":False,
        "actual_user_records_accessed":False,"max_db_bytes":MAX_DB,
        "limits":["one database at a time; no cross-store atomicity","backups include all origins",
          "JSON export is not an import format","checksums not authenticity or tail-deletion detection",
          "caller selects private destination; no off-device copy or GUI"],
        "execution_authorized":False,"signals":0,"backtest_trades":0}

def main():
    parser=argparse.ArgumentParser(description="Private local journal backup utilities")
    parser.add_argument("action",choices=("backup","verify","restore","export","manifest"))
    parser.add_argument("--kind",choices=KINDS);parser.add_argument("--source",type=Path)
    parser.add_argument("--archive",type=Path);parser.add_argument("--destination",type=Path)
    parser.add_argument("--origin",choices=ORIGINS)
    args=parser.parse_args()
    if args.action=="manifest":
        PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8");return
    required={"backup":("kind","source","destination"),"verify":("kind","archive"),
        "restore":("kind","archive","destination"),"export":("kind","source","destination")}[args.action]
    if any(getattr(args,k) is None for k in required):parser.error("Required: "+", ".join(required))
    kw={k:getattr(args,k) for k in required}
    if args.action=="export":kw["origin"]=args.origin
    elif args.origin is not None:parser.error("--origin only applies to export; backups include all origins")
    r={"backup":backup,"verify":verify,"restore":restore,"export":export_json}[args.action](**kw)
    # Do not print private histories.
    print(json.dumps(r,indent=2))

if __name__=="__main__":main()
