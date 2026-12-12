"""Private October dossier store. Independent of August databases and ledgers."""
from contextlib import contextmanager
from datetime import datetime,timezone
from pathlib import Path
import sqlite3,json,argparse
from fede_2026_october_profile import clock
from fede_october_bound_management412 import review
from fede_local_journal_store import canonical,digest,ConflictError
from fede_local_journal_ui import strict_json
from fede_local_journal_backup import write_new

APP_ID=0x464F4354
FORMAT="fede_october_dossiers/v1"
MAX_BYTES=64*1024*1024
MAX_REQUEST=4*1024*1024
COLUMNS=("seq","dossier_id","revision","written_at","previous_hash","request","result","row_hash")

def read_json(path,limit=MAX_REQUEST):
    with Path(path).open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("Local JSON exceeds limit")
    return strict_json(b.decode("utf-8-sig"))

def ident(x):
    if not isinstance(x,str) or not x.strip() or len(x)>200:raise ValueError("Explicit dossier ID required")
    return x

def extension(old,new):
    a,b=old["tape"],new["tape"];m,n=old["management"],new["management"]
    if any(a[k]!=b[k] for k in ("instrument","feed_id","provenance","cadence_seconds","start")) or m["plan"]!=n["plan"] or m["side"]!=n["side"]:
        raise ValueError("Dossier identity or plan changed")
    if clock(b["cut"])<=clock(a["cut"]) or b["bars"][:len(a["bars"])]!=a["bars"] or n["events"][:len(m["events"])]!=m["events"]:
        raise ValueError("Revision must extend the exact prior tape and event prefix")
    if any(clock(e["at"])<=clock(a["cut"]) for e in n["events"][len(m["events"]):]):raise ValueError("New event must follow prior cutoff")
    if new["initial_selection"]!=old["initial_selection"]:raise ValueError("Initial selection changed")
    for k in ("confirmations","stops"):
        if any(new[k].get(i)!=v for i,v in old[k].items()):raise ValueError("Prior binding changed")

def validate_rows(rows,*,replay=review,revise=extension):
    if not isinstance(rows,list):raise ValueError("Archive rows required")
    previous=None;heads={}
    for i,r in enumerate(rows,1):
        if not isinstance(r,dict) or set(r)!=set(COLUMNS):raise ValueError("Row schema mismatch")
        tid=ident(r["dossier_id"]);prior=heads.get(tid)
        if type(r["seq"]) is not int or type(r["revision"]) is not int or r["seq"]!=i or r["revision"]!=(prior["revision"]+1 if prior else 1) or r["previous_hash"]!=previous:
            raise ValueError("Dossier chain mismatch")
        clock(r["written_at"])
        if digest({k:v for k,v in r.items() if k!="row_hash"})!=r["row_hash"]:raise ValueError("Dossier hash mismatch")
        if replay(r["request"])!=r["result"]:raise ValueError("Dossier replay mismatch")
        if prior:revise(prior["request"],r["request"])
        previous=r["row_hash"];heads[tid]=r
    return heads

class OctoberStore:
    application_id=APP_ID
    replay=staticmethod(review)
    revise=staticmethod(extension)
    store_name='October'
    def __init__(self,path,*,create=False):
        p=Path(path).resolve()
        if not p.exists() and not create:raise FileNotFoundError(p)
        self.db=sqlite3.connect(p.as_uri()+"?mode="+("rwc" if create else "rw"),uri=True,timeout=5,isolation_level=None)
        self.db.row_factory=sqlite3.Row
        try:
            with self.transaction():
                app=self.db.execute("PRAGMA application_id").fetchone()[0]
                version=self.db.execute("PRAGMA user_version").fetchone()[0]
                objects=self.db.execute("SELECT name,type FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchall()
                if create and app==version==0 and not objects:
                    self.db.execute("CREATE TABLE dossiers(seq INTEGER PRIMARY KEY,dossier_id TEXT NOT NULL,revision INTEGER NOT NULL,written_at TEXT NOT NULL,previous_hash TEXT,request TEXT NOT NULL,result TEXT NOT NULL,row_hash TEXT NOT NULL UNIQUE,UNIQUE(dossier_id,revision))")
                    self.db.execute("PRAGMA application_id="+str(self.application_id));self.db.execute("PRAGMA user_version=1")
                elif app!=self.application_id or version!=1 or [tuple(x) for x in objects]!=[("dossiers","table")]:
                    raise ValueError("Not a "+self.store_name+" dossier database")
                if tuple(x[1] for x in self.db.execute("PRAGMA table_info(dossiers)"))!=COLUMNS:raise ValueError("Dossier schema mismatch")
        except BaseException:self.db.close();raise
    def __enter__(self):return self
    def __exit__(self,*exc):self.db.close()
    @contextmanager
    def transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:yield;self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:self.db.execute("ROLLBACK")
            raise
    def _rows(self):
        rows=[]
        for r in self.db.execute("SELECT * FROM dossiers ORDER BY seq"):
            d=dict(r);d["request"]=strict_json(d["request"]);d["result"]=strict_json(d["result"]);rows.append(d)
        validate_rows(rows,replay=self.replay,revise=self.revise);return rows
    def history(self):
        with self.transaction():return self._rows()
    def _insert(self,r):
        d=dict(r,request=canonical(r["request"]),result=canonical(r["result"]))
        self.db.execute("INSERT INTO dossiers VALUES("+",".join(":"+k for k in COLUMNS)+")",d)
    def save(self,q):
        if not isinstance(q,dict) or set(q)!={"dossier_id","expected_head","request"}:raise ValueError("Exact save envelope required")
        tid=ident(q["dossier_id"]);raw=strict_json(canonical(q["request"]));computed=self.replay(raw)
        with self.transaction():
            rows=self._rows();head=rows[-1]["row_hash"] if rows else None
            if q["expected_head"]!=head:raise ConflictError("Stale "+self.store_name+" store head")
            prior=next((r for r in reversed(rows) if r["dossier_id"]==tid),None)
            if prior:
                if prior["request"]==raw:return prior
                self.revise(prior["request"],raw)
            r=dict(seq=len(rows)+1,dossier_id=tid,revision=prior["revision"]+1 if prior else 1,
                written_at=datetime.now(timezone.utc).isoformat(),previous_hash=head,request=raw,result=computed)
            r["row_hash"]=digest(r);self._insert(r);return r
    def export(self,row_hash,path):
        rows=self.history();r=next((r for r in rows if r["row_hash"]==row_hash),None)
        if r is None:raise ValueError("Unknown dossier revision")
        write_new(path,canonical(r).encode("utf-8"));return r

def archive(rows,*,store_type=OctoberStore,format_id=FORMAT):
    validate_rows(rows,replay=store_type.replay,revise=store_type.revise)
    body=dict(format=format_id,rows=rows,encrypted=False,execution_authorized=False)
    return dict(body,archive_sha256=digest(body))

def backup(path,dest,*,store_type=OctoberStore,format_id=FORMAT):
    with store_type(path) as s:r=archive(s.history(),store_type=store_type,format_id=format_id)
    b=canonical(r).encode("utf-8")
    if len(b)>MAX_BYTES:raise ValueError("Archive exceeds size limit")
    write_new(dest,b);return r

def verify_archive(path,*,store_type=OctoberStore,format_id=FORMAT):
    r=read_json(path,MAX_BYTES)
    if not isinstance(r,dict) or set(r)!={"format","rows","encrypted","execution_authorized","archive_sha256"} or r!=archive(r["rows"],store_type=store_type,format_id=format_id):
        raise ValueError("Archive identity mismatch")
    return r

def restore(path,dest,*,store_type=OctoberStore,format_id=FORMAT):
    r=verify_archive(path,store_type=store_type,format_id=format_id);p=Path(dest).resolve()
    # Reserve destination exclusively; never overwrite or initialize another store.
    write_new(p,b"")
    try:
        with store_type(p,create=True) as s:
            with s.transaction():
                for row in r["rows"]:s._insert(row)
                if s._rows()!=r["rows"]:raise ValueError("Restore replay mismatch")
    except BaseException:
        p.unlink(missing_ok=True);raise
    return r

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--database",required=True)
    sub=p.add_subparsers(dest="action",required=True)
    s=sub.add_parser("save");s.add_argument("--request",required=True)
    sub.add_parser("history")
    s=sub.add_parser("export");s.add_argument("--row-hash",required=True);s.add_argument("--output",required=True)
    s=sub.add_parser("backup");s.add_argument("--output",required=True)
    s=sub.add_parser("restore");s.add_argument("--archive",required=True)
    a=p.parse_args()
    if a.action=="backup":r=backup(a.database,a.output)
    elif a.action=="restore":r=restore(a.archive,a.database)
    else:
        with OctoberStore(a.database,create=a.action=="save") as s:
            if a.action=="save":r=s.save(read_json(a.request))
            elif a.action=="history":r=s.history()
            else:r=s.export(a.row_hash,a.output)
    print(canonical(r))
if __name__=="__main__":main()
