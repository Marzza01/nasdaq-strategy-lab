"""Paired local observer/evidence backup. No network, no order routing."""
from contextlib import closing
from datetime import date,datetime,timezone
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3,zipfile
from fede_live_observer_store import ObserverStore,canonical
from fede_m1_evidence_store import M1EvidenceStore,APP
from fede_local_journal_backup import readonly,write_new,MAX_DB,MAX_MANIFEST
from fede_local_journal_ui import strict_json

FORMAT="fede_m1_paired_backup/v1"
NAMES=("observer.sqlite3","evidence.sqlite3")
def hash_bytes(b):return sha256(b).hexdigest()

def config_args(config):
    return dict(day=date.fromisoformat(config["day"]),session=config["session"],
        feed_id=config["feed_id"],contract=config["contract"],input_kind=config["input_kind"])

def inspect(root,config):
    for name,version,app,tables in (
        (NAMES[0],2,0,{"observer_meta","observer_events","observer_recoveries"}),
        (NAMES[1],1,APP,{"meta","evidence"})):
        with closing(readonly(root/name)) as db:
            found={x[0] for x in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
            if (db.execute("PRAGMA user_version").fetchone()[0],db.execute("PRAGMA application_id").fetchone()[0],found)!=(version,app,tables):
                raise ValueError("Unexpected paired store identity")
            if db.execute("PRAGMA integrity_check").fetchall()!=[("ok",)]:
                raise ValueError("SQLite integrity check failed")
    with ObserverStore(root/NAMES[0],**config_args(config)) as o,M1EvidenceStore(root/NAMES[1],o) as e:
        history=e.history()
        return dict(observer_count=o.count,observer_head=o.head,observer_halt=o.halt,
            recovery_hashes=[r["recovery_sha256"] for r in o._recovery_history()],
            evidence_count=len(history),evidence_head=history[-1]["row_hash"] if history else None)

def copy_locked(store,root):
    with store.transaction():
        history=store._history();o=store.observer
        expected=dict(observer_count=o.count,observer_head=o.head,observer_halt=o.halt,
            recovery_hashes=[r["recovery_sha256"] for r in o._recovery_history()],
            evidence_count=len(history),evidence_head=history[-1]["row_hash"] if history else None)
        for db,name in ((o.db,NAMES[0]),(store.db,NAMES[1])):
            path=db.execute("PRAGMA database_list").fetchone()[2]
            with closing(readonly(path)) as src,closing(sqlite3.connect(root/name)) as dst:
                src.backup(dst)
    return expected

def read_pair(archive,root):
    with zipfile.ZipFile(archive,"r") as z:
        if sorted(z.namelist())!=sorted((*NAMES,"manifest.json")):
            raise ValueError("Unexpected backup members")
        if z.getinfo("manifest.json").file_size>MAX_MANIFEST or any(z.getinfo(n).file_size>MAX_DB for n in NAMES):
            raise ValueError("Backup size limit")
        m=strict_json(z.read("manifest.json").decode("utf-8"))
        if set(m)!={"format","created_at","config","files","checkpoint","encrypted","execution_authorized"} or m["format"]!=FORMAT:
            raise ValueError("Backup manifest mismatch")
        if m["encrypted"] is not False or m["execution_authorized"] is not False or set(m["files"])!=set(NAMES):
            raise ValueError("Unexpected manifest policy")
        for name in NAMES:
            b=z.read(name)
            if m["files"][name]!={"bytes":len(b),"sha256":hash_bytes(b)}:
                raise ValueError("Backup member hash mismatch")
            write_new(root/name,b)
    if inspect(root,m["config"])!=m["checkpoint"]:raise ValueError("Paired checkpoint mismatch")
    return m

def backup(*,store,destination):
    """Capture a consistent pair under both writer locks; publish only after replay."""
    with TemporaryDirectory() as td:
        root=Path(td);expected=copy_locked(store,root)
        config=store.observer.observer.config
        if inspect(root,config)!=expected:raise ValueError("Snapshot checkpoint mismatch")
        m=dict(format=FORMAT,created_at=datetime.now(timezone.utc).isoformat(),
            config=config,files={},checkpoint=expected,encrypted=False,execution_authorized=False)
        archive=root/"pair.zip"
        with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
            for n in NAMES:
                if (root/n).stat().st_size>MAX_DB:raise ValueError("Backup size limit")
                b=(root/n).read_bytes();m["files"][n]=dict(bytes=len(b),sha256=hash_bytes(b))
                z.writestr(n,b)
            z.writestr("manifest.json",canonical(m))
        check=root/"check";check.mkdir()
        if read_pair(archive,check)!=m:raise ValueError("Backup verification mismatch")
        write_new(destination,archive.read_bytes())
        return m

def verify(*,archive):
    with TemporaryDirectory() as td:
        return read_pair(archive,Path(td))

def restore(*,archive,destination):
    """Restore only to a new directory. Manifest is the completion marker."""
    with TemporaryDirectory() as td:
        root=Path(td);m=read_pair(archive,root)
        dest=Path(destination);dest.mkdir(exist_ok=False)
        created=[]
        try:
            for n in NAMES:
                write_new(dest/n,(root/n).read_bytes());created.append(dest/n)
            if inspect(dest,m["config"])!=m["checkpoint"]:
                raise ValueError("Restored pair mismatch")
            write_new(dest/"manifest.json",canonical(m).encode("utf-8"))
        except BaseException:
            for p in created:p.unlink(missing_ok=True)
            if not any(dest.iterdir()):dest.rmdir()
            raise
        return m
