"""Local joint backup of journal, chart assets and partial companion."""
import argparse,json,sqlite3,zipfile,shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from hashlib import sha256
from fede_local_journal_backup import readonly,identity,write_new,MAX_DB
from fede_local_journal_bundle import backup as chart_backup,check_archive,copy_new,MAX_TOTAL
from fede_local_journal_store import canonical,digest
from fede_partial_journal_store import PartialJournal

FORMAT="fede_joint_journal_v1"
MEMBERS={"journal.zip","partial.sqlite3","manifest.json"}
MAX_MANIFEST=65536

def partial_identity(path):
    with closing(readonly(path)) as c:
        tables={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
        if c.execute("PRAGMA user_version").fetchone()[0]!=1 or tables!={"partial_revisions","partial_orders"} or c.execute("PRAGMA integrity_check").fetchall()!=[("ok",)]:
            raise ValueError("Invalid partial companion identity")

def histories(j):
    keys=j.legacy.conn.execute("SELECT DISTINCT journal_date,session FROM revisions ORDER BY journal_date,session").fetchall()
    old=[j.legacy._history(tuple(k)) for k in keys]
    ids=[r[0] for r in j.db.execute("SELECT DISTINCT trade_id FROM partial_revisions ORDER BY trade_id")]
    partial=[j._history(tid) for tid in ids]
    owners={tuple(r) for r in j.db.execute("SELECT order_id,trade_id FROM partial_orders")}
    if owners!={(h[-1]["input"]["order_id"],h[-1]["input"]["trade_id"]) for h in partial}:
        raise ValueError("Orphan companion ownership")
    return dict(journal=old,partial=partial)

def summary(h):
    return {k:dict(records=len(v),revisions=sum(len(x) for x in v)) for k,v in h.items()}

def inspect(legacy,partial):
    with closing(readonly(legacy)) as c:identity(c,"journal")
    partial_identity(partial)
    with PartialJournal(partial,legacy) as j:
        with j.transaction():return histories(j)

def file_info(p):
    from hashlib import file_digest
    with p.open("rb") as f:h=file_digest(f,"sha256").hexdigest()
    return dict(bytes=p.stat().st_size,sha256=h)

def checked(archive,stage):
    with zipfile.ZipFile(archive) as z:
        names=z.namelist()
        if len(names)!=3 or set(names)!=MEMBERS:raise ValueError("Unexpected joint archive members")
        limits={"journal.zip":MAX_TOTAL,"partial.sqlite3":MAX_DB,"manifest.json":MAX_MANIFEST}
        if any(z.getinfo(n).file_size>limits[n] for n in names):raise ValueError("Joint archive size limit")
        m=json.loads(z.read("manifest.json"))
        if not isinstance(m,dict) or m.get("format")!=FORMAT or set(m.get("files",{}))!={"journal.zip","partial.sqlite3"}:raise ValueError("Joint manifest mismatch")
        for name in ("journal.zip","partial.sqlite3"):
            p=stage/name
            with z.open(name) as src,p.open("xb") as dst:shutil.copyfileobj(src,dst)
            if file_info(p)!=m["files"][name]:raise ValueError("Joint member hash mismatch")
    folder=stage/"journal";folder.mkdir()
    chart=check_archive(stage/"journal.zip","journal",folder)
    h=inspect(folder/"database.sqlite3",stage/"partial.sqlite3")
    if m.get("counts")!=summary(h) or m.get("history_sha256")!=digest(h) or m.get("chart_asset_count")!=len(chart["assets"]):raise ValueError("Joint history mismatch")
    return m

def backup(*,legacy,companion,assets,destination):
    legacy=Path(legacy).resolve(strict=True);companion=Path(companion).resolve(strict=True)
    if legacy==companion:raise ValueError("Separate stores required")
    with closing(readonly(legacy)) as c:identity(c,"journal")
    partial_identity(companion)
    with TemporaryDirectory() as td:
        stage=Path(td)
        # Acquire both write reservations in the established order. Separate
        # read connections capture committed snapshots while writers are excluded.
        with PartialJournal(companion,legacy) as j:
            with j.transaction():
                h=histories(j)
                chart=chart_backup(kind="journal",source=legacy,assets=assets,destination=stage/"journal.zip")
                with closing(readonly(companion)) as src,closing(sqlite3.connect(stage/"partial.sqlite3")) as dst:src.backup(dst)
        files={n:file_info(stage/n) for n in ("journal.zip","partial.sqlite3")}
        if files["partial.sqlite3"]["bytes"]>MAX_DB or files["journal.zip"]["bytes"]>MAX_TOTAL:raise ValueError("Joint size limit")
        m=dict(format=FORMAT,files=files,counts=summary(h),history_sha256=digest(h),chart_asset_count=len(chart["assets"]),encrypted=False,combined_pnl_computed=False,execution_authorized=False)
        archive=stage/"joint.zip"
        with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
            for name in files:z.write(stage/name,name)
            z.writestr("manifest.json",canonical(m))
        check=stage/"check";check.mkdir()
        if checked(archive,check)!=m:raise ValueError("Backup verification mismatch")
        copy_new(archive,destination)
        return m

def verify(*,archive):
    with TemporaryDirectory() as td:return checked(archive,Path(td))

def restore(*,archive,destination):
    dest=Path(destination)
    with TemporaryDirectory() as td:
        stage=Path(td);m=checked(archive,stage)
        dest.mkdir(exist_ok=False)
        try:
            copy_new(stage/"journal"/"database.sqlite3",dest/"journal.sqlite3")
            copy_new(stage/"partial.sqlite3",dest/"partial.sqlite3")
            src=stage/"journal"/"assets"
            if src.exists():shutil.copytree(src,dest/"assets")
            else:(dest/"assets").mkdir()
            if digest(inspect(dest/"journal.sqlite3",dest/"partial.sqlite3"))!=m["history_sha256"]:raise ValueError("Restored history mismatch")
            write_new(dest/"manifest.json",canonical(m).encode("utf-8"))
        except BaseException:
            shutil.rmtree(dest);raise
        return m

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("backup","verify","restore"))
    for name in ("legacy","companion","assets","destination","archive"):p.add_argument("--"+name,type=Path)
    a=p.parse_args();required={"backup":("legacy","companion","assets","destination"),"verify":("archive",),"restore":("archive","destination")}[a.action]
    if any(getattr(a,k) is None for k in required):p.error("Required: "+", ".join(required))
    print(json.dumps({"backup":backup,"verify":verify,"restore":restore}[a.action](**{k:getattr(a,k) for k in required}),indent=2))
if __name__=="__main__":main()
