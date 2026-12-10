"""Independent Day33 opportunity persistence; no fill or performance aggregation."""
from contextlib import contextmanager
from datetime import date,datetime,timezone
from pathlib import Path
from hashlib import sha256
import json,sqlite3
from fede_day33_opportunity_review import review_opportunity,ORIGINS
from fede_local_journal_store import canonical,digest,encode,ConflictError
from fede_historical_journal_review import optional_text
from fede_2026_asia_pm_candidates import ROOT

SCHEMA=1
APP_ID=0x464F5050
DEFAULT_DB=ROOT/"data/local/fede_opportunities.sqlite3"
PUBLIC=ROOT/"reports/fede_local_opportunity_store_2026-12-09.json"
COLS={"origin","opportunity_id","source_date","session","revision","written_at",
      "as_of","reason","raw","review","previous_hash","row_hash"}

def key(origin,opportunity_id):
    if origin not in ORIGINS:raise ValueError("Explicit origin required")
    if not optional_text(opportunity_id) or opportunity_id!=opportunity_id.strip():
        raise ValueError("Canonical opportunity ID required")
    return origin,opportunity_id

def decode(raw):
    r=json.loads(canonical(raw))
    r["day"]=date.fromisoformat(r["day"])
    r["as_of"]=datetime.fromisoformat(r["as_of"])
    for x in [r["origin"],r["disposition"],*r["fields"].values()]:
        if x is not None:x["available_at"]=datetime.fromisoformat(x["available_at"])
    ev=r["fields"].get("event_at")
    if ev is not None:ev["value"]=datetime.fromisoformat(ev["value"])
    return r

def verified_payload(record):
    original=review_opportunity(**record)
    raw=encode(record)
    # The source civil date and HH:MM depend on the original event offset.
    # Do not normalize this value to UTC like the evidence availability clocks.
    ev=record["fields"].get("event_at")
    if ev is not None:raw["fields"]["event_at"]["value"]=ev["value"].isoformat()
    result=review_opportunity(**decode(raw))
    if canonical(result)!=canonical(original):raise ValueError("Opportunity round-trip differs")
    key(result["origin"],result["opportunity_id"])
    return raw,result

class OpportunityStore:
    """Separate SQLite schema and explicit origin namespace; checksums not authentication."""
    def __init__(self,path=DEFAULT_DB):
        path=Path(path)
        path.parent.mkdir(parents=True,exist_ok=True)
        self.conn=sqlite3.connect(path,timeout=5,isolation_level=None)
        self.conn.row_factory=sqlite3.Row
        try:
            with self.transaction():
                version=self.conn.execute("PRAGMA user_version").fetchone()[0]
                app=self.conn.execute("PRAGMA application_id").fetchone()[0]
                if (app,version)==(0,0):
                    if self.conn.execute("SELECT name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchone():
                        raise ValueError("Unknown existing database")
                    self.conn.execute("""CREATE TABLE opportunity_revisions(
                      origin TEXT NOT NULL,opportunity_id TEXT NOT NULL,source_date TEXT NOT NULL,
                      session TEXT NOT NULL,revision INTEGER NOT NULL CHECK(revision>0),
                      written_at TEXT NOT NULL,as_of TEXT NOT NULL,reason TEXT,
                      raw TEXT NOT NULL,review TEXT NOT NULL,previous_hash TEXT,row_hash TEXT NOT NULL,
                      PRIMARY KEY(origin,opportunity_id,revision))""")
                    self.conn.execute(f"PRAGMA application_id={APP_ID}")
                    self.conn.execute(f"PRAGMA user_version={SCHEMA}")
                elif (app,version)!=(APP_ID,SCHEMA):
                    raise ValueError("Incompatible opportunity database identity/version")
                if {x[1] for x in self.conn.execute("PRAGMA table_info(opportunity_revisions)")}!=COLS:
                    raise ValueError("Unexpected opportunity schema")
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
        rows=self.conn.execute("SELECT * FROM opportunity_revisions WHERE origin=? AND opportunity_id=? ORDER BY revision",k).fetchall()
        result=[];previous=None;identity=None;previous_cut=None
        for i,row in enumerate(rows,1):
            r=dict(row);stored=r.pop("row_hash")
            if r["revision"]!=i or r["previous_hash"]!=previous or digest(r)!=stored:
                raise ValueError("Opportunity revision integrity mismatch")
            raw=json.loads(r["raw"]);review=json.loads(r["review"])
            current=(r["source_date"],r["session"])
            if identity is None:identity=current
            if current!=identity or (raw["day"],raw["session"])!=identity or (raw["origin"]["value"],raw["opportunity_id"])!=k or raw["as_of"]!=r["as_of"]:
                raise ValueError("Opportunity identity mismatch")
            if (review["source_date"],review["session"])!=identity or (review["origin"],review["opportunity_id"])!=k or review["as_of"]!=r["as_of"]:
                raise ValueError("Stored review identity mismatch")
            if any(review[x] is not None for x in ("actual_fill","actual_trade_id","realized_net_R","pnl_usd")) or review["execution_authorized"] is not False or review["trade_signal"] is not False:
                raise ValueError("Unexpected execution or performance assertion")
            cut=datetime.fromisoformat(r["as_of"])
            if previous_cut is not None and cut<previous_cut:raise ValueError("Opportunity chronology mismatch")
            if i>1 and not optional_text(r["reason"]):raise ValueError("Missing revision reason")
            result.append(dict(schema_version=SCHEMA,revision=i,written_at=r["written_at"],
               revision_reason=r["reason"],previous_hash=previous,row_hash=stored,input=raw,review=review))
            previous=stored;previous_cut=cut
        return result
    def history(self,*,origin,opportunity_id):
        with self.transaction():return self._history(key(origin,opportunity_id))
    def latest(self,*,origin,opportunity_id):
        rows=self.history(origin=origin,opportunity_id=opportunity_id)
        return rows[-1] if rows else None
    def save(self,*,record,expected_revision,revision_reason=None):
        if type(expected_revision) is not int or expected_revision<0:raise ValueError("Expected nonnegative revision required")
        optional_text(revision_reason)
        raw,review=verified_payload(record)
        k=key(review["origin"],review["opportunity_id"])
        with self.transaction():
            history=self._history(k);current=len(history)
            if expected_revision!=current:raise ConflictError("Stale expected revision")
            prior=history[-1] if history else None
            if prior and raw==prior["input"]:return prior
            if prior:
                old=prior["input"]
                if (raw["day"],raw["session"])!=(old["day"],old["session"]):
                    raise ConflictError("Opportunity ID reserved within origin/date/session")
                if not revision_reason:raise ValueError("Revision reason required")
                if datetime.fromisoformat(raw["as_of"])<datetime.fromisoformat(old["as_of"]):
                    raise ValueError("As-of cannot move backward")
            row=dict(origin=k[0],opportunity_id=k[1],source_date=raw["day"],session=raw["session"],
              revision=current+1,written_at=datetime.now(timezone.utc).isoformat(),as_of=raw["as_of"],
              reason=revision_reason,raw=canonical(raw),review=canonical(review),
              previous_hash=prior["row_hash"] if prior else None)
            row["row_hash"]=digest(row)
            self.conn.execute("""INSERT INTO opportunity_revisions
              (origin,opportunity_id,source_date,session,revision,written_at,as_of,reason,raw,review,previous_hash,row_hash)
              VALUES(:origin,:opportunity_id,:source_date,:session,:revision,:written_at,:as_of,:reason,:raw,:review,:previous_hash,:row_hash)""",row)
            return self._history(k)[-1]
    def list_records(self,*,origin):
        if origin not in ORIGINS:raise ValueError("Explicit origin required")
        with self.transaction():
            ids=self.conn.execute("SELECT DISTINCT opportunity_id FROM opportunity_revisions WHERE origin=? ORDER BY opportunity_id",(origin,)).fetchall()
            result=[self._history((origin,x[0]))[-1] for x in ids]
            return sorted(result,key=lambda x:(x["input"]["day"],x["input"]["session"],x["input"]["opportunity_id"]))

def build():
    names=("fede_day33_opportunity_review.py","fede_local_journal_store.py",
      "reports/fede_day33_opportunity_review_2026-12-09.json")
    return {"schema_version":SCHEMA,"sqlite_application_id":APP_ID,
      "input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names},
      "storage":"separate private SQLite data/local/fede_opportunities.sqlite3",
      "identity":"origin + opportunity_id; immutable civil date/session within namespace",
      "origins":list(ORIGINS),"explicit_origin_queries":True,"raw_event_offset_preserved":True,
      "revision_checksums":True,"optimistic_concurrency":True,"existing_journal_schema_unchanged":True,
      "source_examples_auto_imported":False,"actual_user_db_created":False,"ui_integrated":False,
      "limits":["caller-supplied evidence; not authenticated","no semantic duplicate detection across origins",
        "not encrypted or tamper-proof; tail deletion not detected","no account namespace or backup manager",
        "no actual fill/PNL aggregation or 2026 causal ledger bridge"],
      "execution_authorized":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
