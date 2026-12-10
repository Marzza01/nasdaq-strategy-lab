"""Private SQLite persistence of supplied Fede journal records, not a trading engine."""
from contextlib import contextmanager
from datetime import date,datetime,timezone
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import sqlite3

from fede_historical_journal_review import review_day,optional_text
from fede_2026_asia_pm_candidates import ROOT

SCHEMA=1
DEFAULT_DB=ROOT/"data/local/fede_journal.sqlite3"
PUBLIC=ROOT/"reports/fede_local_journal_store_2026-12-09.json"

class ConflictError(ValueError):
    pass

def canonical(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)

def digest(value):
    return sha256(canonical(value).encode("utf-8")).hexdigest()

def encode(value):
    if isinstance(value,datetime):
        if value.utcoffset() is None:raise ValueError("Aware timestamp required")
        return value.astimezone(timezone.utc).isoformat()
    if type(value) is date:return value.isoformat()
    if isinstance(value,(Decimal,Fraction)):return str(value)
    if isinstance(value,dict):
        if any(not isinstance(k,str) for k in value):raise ValueError("Text keys required")
        return {k:encode(v) for k,v in value.items()}
    if isinstance(value,list):return [encode(v) for v in value]
    if value is None or type(value) in (str,bool,int,float):return value
    raise ValueError("Unsupported journal value")

def decode(raw):
    # Only known timestamp fields are decoded; never interpret free text as clocks.
    r=json.loads(canonical(raw))
    r["day"]=date.fromisoformat(r["day"]);r["as_of"]=datetime.fromisoformat(r["as_of"])
    for t in r["trades"]:
        t["order"]["requested_at"]=datetime.fromisoformat(t["order"]["requested_at"])
        for f in [t["entry_fill"],*t["exit_fills"]]:
            for k in ("at","known_at"):f[k]=datetime.fromisoformat(f[k])
    return r

def key(day,session):
    if type(day) is not date:raise ValueError("Civil date required")
    if not optional_text(session) or session!=session.strip():raise ValueError("Canonical session label required")
    return day.isoformat(),session

def verified_payload(record):
    key(record["day"],record["session"])
    review_day(**record)
    raw=encode(record)
    # Validate round-trip and derive the stored summary from canonical input.
    result=review_day(**decode(raw))
    canonical(result)
    return raw,result

class JournalStore:
    """Append-only API with optimistic concurrency; checksums are not authentication."""
    def __init__(self,path=DEFAULT_DB):
        path=Path(path)
        path.parent.mkdir(parents=True,exist_ok=True)
        self.conn=sqlite3.connect(path,timeout=5,isolation_level=None)
        self.conn.row_factory=sqlite3.Row
        try:
            self.conn.execute("PRAGMA foreign_keys=ON")
            with self.transaction():
                version=self.conn.execute("PRAGMA user_version").fetchone()[0]
                if version==0:
                    if self.conn.execute("SELECT name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchone():
                        raise ValueError("Refuse unknown existing database")
                    self.conn.execute("""CREATE TABLE revisions(
                      journal_date TEXT NOT NULL,session TEXT NOT NULL,revision INTEGER NOT NULL CHECK(revision>0),
                      written_at TEXT NOT NULL,as_of TEXT NOT NULL,reason TEXT,
                      raw TEXT NOT NULL,review TEXT NOT NULL,previous_hash TEXT,row_hash TEXT NOT NULL,
                      PRIMARY KEY(journal_date,session,revision))""")
                    self.conn.execute("""CREATE TABLE trade_owners(
                      trade_id TEXT PRIMARY KEY,journal_date TEXT NOT NULL,session TEXT NOT NULL)""")
                    self.conn.execute("PRAGMA user_version=1")
                elif version!=SCHEMA:raise ValueError("Unsupported journal database version")
                cols={x[1] for x in self.conn.execute("PRAGMA table_info(revisions)")}
                if cols!={"journal_date","session","revision","written_at","as_of","reason","raw","review","previous_hash","row_hash"}:
                    raise ValueError("Unexpected journal schema")
                if {x[1] for x in self.conn.execute("PRAGMA table_info(trade_owners)")}!={"trade_id","journal_date","session"}:
                    raise ValueError("Unexpected journal ownership schema")
        except BaseException:
            self.conn.close();raise
    def __enter__(self):return self
    def __exit__(self,*exc):self.close()
    def close(self):self.conn.close()
    @contextmanager
    def transaction(self):
        self.conn.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.conn.execute("COMMIT")
        except BaseException:
            if self.conn.in_transaction:self.conn.execute("ROLLBACK")
            raise
    def _history(self,k):
        rows=self.conn.execute("SELECT * FROM revisions WHERE journal_date=? AND session=? ORDER BY revision",k).fetchall()
        result=[];previous=None;previous_cut=None
        for i,row in enumerate(rows,1):
            r=dict(row);stored=r.pop("row_hash")
            if r["revision"]!=i or r["previous_hash"]!=previous or digest(r)!=stored:
                raise ValueError("Journal revision integrity mismatch")
            raw=json.loads(r["raw"]);review=json.loads(r["review"])
            if (raw["day"],raw["session"])!=k or raw["as_of"]!=r["as_of"]:
                raise ValueError("Journal record identity mismatch")
            cut=datetime.fromisoformat(r["as_of"])
            if previous_cut is not None and cut<previous_cut:raise ValueError("Journal chronology mismatch")
            if i>1 and not optional_text(r["reason"]):raise ValueError("Missing revision reason")
            # Preserve original versioned review; current implementation may evolve.
            for trade in raw["trades"]:
                owner=self.conn.execute("SELECT journal_date,session FROM trade_owners WHERE trade_id=?",(trade["trade_id"],)).fetchone()
                if owner is None or tuple(owner)!=k:raise ValueError("Journal trade ownership mismatch")
            result.append(dict(schema_version=SCHEMA,revision=i,written_at=r["written_at"],revision_reason=r["reason"],
                previous_hash=previous,row_hash=stored,input=raw,review=review))
            previous=stored;previous_cut=cut
        return result
    def history(self,*,day,session):
        with self.transaction():return self._history(key(day,session))
    def latest(self,*,day,session):
        rows=self.history(day=day,session=session)
        return rows[-1] if rows else None
    def save(self,*,record,expected_revision,revision_reason=None):
        if type(expected_revision) is not int or expected_revision<0:raise ValueError("Expected nonnegative revision required")
        optional_text(revision_reason)
        raw,review=verified_payload(record)
        k=key(record["day"],record["session"])
        with self.transaction():
            history=self._history(k);current=len(history)
            if expected_revision!=current:raise ConflictError("Stale expected revision")
            prior=history[-1] if history else None
            if prior and raw==prior["input"]:return prior
            if prior:
                if not revision_reason:raise ValueError("Revision reason required")
                if datetime.fromisoformat(raw["as_of"])<datetime.fromisoformat(prior["input"]["as_of"]):
                    raise ValueError("As-of cannot move backward")
            for t in raw["trades"]:
                ident=t["trade_id"]
                if ident!=ident.strip():raise ValueError("Canonical trade ID required")
                owner=self.conn.execute("SELECT journal_date,session FROM trade_owners WHERE trade_id=?",(ident,)).fetchone()
                if owner is not None and tuple(owner)!=k:raise ConflictError("Trade ID reserved by another journal record")
                if owner is None:self.conn.execute("INSERT INTO trade_owners VALUES(?,?,?)",(ident,*k))
            row=dict(journal_date=k[0],session=k[1],revision=current+1,
                written_at=datetime.now(timezone.utc).isoformat(),as_of=raw["as_of"],
                reason=revision_reason,raw=canonical(raw),review=canonical(review),
                previous_hash=prior["row_hash"] if prior else None)
            row["row_hash"]=digest(row)
            self.conn.execute("""INSERT INTO revisions(journal_date,session,revision,written_at,as_of,reason,raw,review,previous_hash,row_hash)
                 VALUES(:journal_date,:session,:revision,:written_at,:as_of,:reason,:raw,:review,:previous_hash,:row_hash)""",row)
            return self._history(k)[-1]
    def list_records(self):
        """Latest snapshots only, with all revisions checked; no P&L aggregation."""
        with self.transaction():
            keys=self.conn.execute("SELECT DISTINCT journal_date,session FROM revisions ORDER BY journal_date,session").fetchall()
            return [self._history(tuple(k))[-1] for k in keys]

def build():
    inputs=("fede_historical_journal_review.py","reports/fede_historical_journal_and_checklist_review_2026-12-09.json")
    return {"schema_version":SCHEMA,"input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in inputs},
      "storage":"SQLite local private; explicit path or ignored data/local/fede_journal.sqlite3",
      "key":"NY entry calendar date and supplied exact trimmed session label",
      "capabilities":["validated raw input and derived review","append-only revisions","expected revision conflict",
        "idempotent identical current input","global trade ID reservation across journal keys",
        "atomic transaction","revision checksums and previous hash","latest and history retrieval"],
      "limits":["not tamper-proof or encrypted","no authenticated fills or complete-day certification",
        "no UI, broker or vendor integration","no migration beyond schema v1","no actual user journal database created"],
      "signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
