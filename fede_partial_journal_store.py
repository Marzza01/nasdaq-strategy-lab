"""Versioned local partial-fill journal companion; never aggregates v1 and partial P&L."""
from contextlib import contextmanager
from datetime import date,datetime,timezone
from pathlib import Path
import argparse,json,sqlite3
from fede_local_journal_store import JournalStore,ConflictError,canonical,digest,encode,key
from fede_local_journal_ui import strict_json
from fede_partial_entry_review import review
from fede_2026_opportunity_ledger_review import clock,ident
from fede_2026_source_schedule import NY

FORMAT="fede_partial_journal/v1"
FIELDS={"day","session","trade_id","order_id","parent_revision","parent_row_hash","as_of","side","order","events","risk","evidence_ref","notes"}

def decode(raw):
    r=json.loads(canonical(raw));r["day"]=date.fromisoformat(r["day"]);r["as_of"]=datetime.fromisoformat(r["as_of"])
    r["order"]["requested_at"]=datetime.fromisoformat(r["order"]["requested_at"])
    r["risk"]["known_at"]=datetime.fromisoformat(r["risk"]["known_at"])
    for e in r["events"]:
        for k in ("at","known_at"):e["fill"][k]=datetime.fromisoformat(e["fill"][k])
    return r

def verified(record):
    if set(record)!=FIELDS:raise ValueError("Exact partial journal fields required")
    key(record["day"],record["session"]);ident(record["trade_id"]);ident(record["order_id"]);ident(record["evidence_ref"])
    if type(record["parent_revision"]) is not int or record["parent_revision"]<1:raise ValueError("Explicit parent revision required")
    ident(record["parent_row_hash"])
    if record["notes"] is not None:ident(record["notes"])
    raw=encode(record);r=decode(raw)
    cut=clock(r["as_of"])
    if r["day"]>cut.astimezone(NY).date():raise ValueError("Future journal date")
    a=review(**{k:r[k] for k in ("as_of","side","order","events","risk")})
    entries=[x for x in a["payload"]["events"] if x["kind"]=="entry"]
    if not entries or any(datetime.fromisoformat(x["at"]).astimezone(NY).date()!=r["day"] for x in entries):
        raise ValueError("Supplied entry on selected NY date required")
    return raw,dict(format=FORMAT,trade_id=r["trade_id"],order_id=r["order_id"],day=raw["day"],session=r["session"],
        parent_revision=r["parent_revision"],parent_row_hash=r["parent_row_hash"],fill_review=a,
        evidence_ref=r["evidence_ref"],notes=r["notes"],retrospective_only=True,
        combined_pnl_computed=False,execution_authorized=False)

class PartialJournal:
    def __init__(self,path,legacy_path):
        p=Path(path).resolve();v1=Path(legacy_path).resolve(strict=True)
        if p==v1 or not v1.is_file():raise ValueError("Separate companion and existing v1 required")
        self.legacy=JournalStore(v1)
        try:
            p.parent.mkdir(parents=True,exist_ok=True)
            self.db=sqlite3.connect(p,timeout=5,isolation_level=None);self.db.row_factory=sqlite3.Row
            with self.transaction():
                version=self.db.execute("PRAGMA user_version").fetchone()[0]
                if version==0:
                    if self.db.execute("SELECT name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchone():raise ValueError("Unknown companion database")
                    self.db.execute("""CREATE TABLE partial_revisions(trade_id TEXT NOT NULL,revision INTEGER NOT NULL,
                        written_at TEXT NOT NULL,reason TEXT,raw TEXT NOT NULL,review TEXT NOT NULL,previous_hash TEXT,row_hash TEXT NOT NULL,
                        PRIMARY KEY(trade_id,revision))""")
                    self.db.execute("CREATE TABLE partial_orders(order_id TEXT PRIMARY KEY,trade_id TEXT NOT NULL UNIQUE)")
                    self.db.execute("PRAGMA user_version=1")
                elif version!=1:raise ValueError("Unsupported companion version")
                if {x[1] for x in self.db.execute("PRAGMA table_info(partial_revisions)")}!={"trade_id","revision","written_at","reason","raw","review","previous_hash","row_hash"}:raise ValueError("Companion schema mismatch")
                if {x[1] for x in self.db.execute("PRAGMA table_info(partial_orders)")}!={"order_id","trade_id"}:raise ValueError("Companion order schema mismatch")
        except BaseException:
            if hasattr(self,"db"):self.db.close()
            self.legacy.close();raise
    def __enter__(self):return self
    def __exit__(self,*exc):self.close()
    def close(self):
        try:self.db.close()
        finally:self.legacy.close()
    @contextmanager
    def transaction(self):
        # Always acquire v1 before companion; prevents concurrent v1 writes
        # during checks, but cannot prevent old clients writing later.
        with self.legacy.transaction():
            self.db.execute("BEGIN IMMEDIATE")
            try:
                yield
                self.db.execute("COMMIT")
            except BaseException:
                if self.db.in_transaction:self.db.execute("ROLLBACK")
                raise
    def parent(self,raw):
        k=(raw["day"],raw["session"]);h=self.legacy._history(k)
        rev=raw["parent_revision"]
        if not 1<=rev<=len(h) or h[rev-1]["row_hash"]!=raw["parent_row_hash"]:raise ConflictError("Pinned v1 revision mismatch")
        if datetime.fromisoformat(h[rev-1]["input"]["as_of"])>datetime.fromisoformat(raw["as_of"]):
            raise ValueError("Parent cutoff after partial review")
        if h[rev-1]["review"]["reported_status"]=="no_trade_reported":raise ConflictError("Pinned parent explicitly reports no trade")
        owner=self.legacy.conn.execute("SELECT trade_id FROM trade_owners WHERE trade_id=?",(raw["trade_id"],)).fetchone()
        if owner is not None:raise ConflictError("Trade ID already reserved in v1")
        return h[-1]
    def _history(self,tid):
        rows=self.db.execute("SELECT * FROM partial_revisions WHERE trade_id=? ORDER BY revision",(tid,)).fetchall()
        result=[];previous=None;previous_cut=None;scope=None
        for i,row in enumerate(rows,1):
            d=dict(row);h=d.pop("row_hash")
            if d["revision"]!=i or d["previous_hash"]!=previous or digest(d)!=h:raise ValueError("Partial revision integrity mismatch")
            raw=strict_json(d["raw"]);saved=strict_json(d["review"])
            current,computed=verified(decode(raw))
            if raw!=current or saved!=computed or raw["trade_id"]!=tid:raise ValueError("Partial review reproduction mismatch")
            cut=datetime.fromisoformat(raw["as_of"]);identity=(raw["day"],raw["session"],raw["order_id"])
            if previous_cut is not None and (cut<previous_cut or identity!=scope or not d["reason"]):raise ValueError("Partial revision chronology or identity mismatch")
            owner=self.db.execute("SELECT trade_id FROM partial_orders WHERE order_id=?",(raw["order_id"],)).fetchone()
            if owner is None or owner[0]!=tid:raise ValueError("Partial order ownership mismatch")
            self.parent(raw)
            result.append(dict(revision=i,written_at=d["written_at"],revision_reason=d["reason"],row_hash=h,previous_hash=previous,input=raw,review=saved))
            previous=h;previous_cut=cut;scope=identity
        return result
    def history(self,trade_id):
        with self.transaction():return self._history(ident(trade_id))
    def save(self,*,record,expected_revision,revision_reason=None):
        if type(expected_revision) is not int or expected_revision<0:raise ValueError("Explicit expected revision required")
        if revision_reason is not None:ident(revision_reason)
        raw,a=verified(record);tid=raw["trade_id"]
        with self.transaction():
            history=self._history(tid);n=len(history)
            if n!=expected_revision:raise ConflictError("Stale partial revision")
            self.parent(raw)
            prior=history[-1] if history else None
            if prior and raw==prior["input"]:return prior
            if prior:
                if not revision_reason:raise ValueError("Revision reason required")
                old=prior["input"]
                if any(raw[k]!=old[k] for k in ("day","session","order_id")) or raw["as_of"]<old["as_of"]:raise ValueError("Partial identity or cutoff changed backward")
                if raw["parent_revision"]<old["parent_revision"]:raise ValueError("Parent revision moved backward")
            owner=self.db.execute("SELECT trade_id FROM partial_orders WHERE order_id=?",(raw["order_id"],)).fetchone()
            if owner is not None and owner[0]!=tid:raise ConflictError("Order ID reserved")
            if owner is None:self.db.execute("INSERT INTO partial_orders VALUES(?,?)",(raw["order_id"],tid))
            d=dict(trade_id=tid,revision=n+1,written_at=datetime.now(timezone.utc).isoformat(),reason=revision_reason,raw=canonical(raw),review=canonical(a),previous_hash=prior["row_hash"] if prior else None)
            d["row_hash"]=digest(d)
            self.db.execute("INSERT INTO partial_revisions VALUES(:trade_id,:revision,:written_at,:reason,:raw,:review,:previous_hash,:row_hash)",d)
            return self._history(tid)[-1]
    def inventory(self):
        with self.transaction():
            keys=self.legacy.conn.execute("SELECT DISTINCT journal_date,session FROM revisions ORDER BY journal_date,session").fetchall()
            v1=[self.legacy._history(tuple(k))[-1] for k in keys]
            ids=self.db.execute("SELECT DISTINCT trade_id FROM partial_revisions ORDER BY trade_id").fetchall()
            partial=[];warnings=[]
            for (tid,) in ids:
                row=self._history(tid)[-1];raw=row["input"];latest=self.parent(raw)
                if latest["row_hash"]!=raw["parent_row_hash"]:warnings.append(dict(trade_id=tid,reason="parent_has_newer_revision"))
                if latest["review"]["reported_status"]=="no_trade_reported":warnings.append(dict(trade_id=tid,reason="latest_parent_reports_no_trade"))
                partial.append(row)
            return dict(format=FORMAT,v1_latest=v1,partial_latest=partial,warnings=warnings,combined_pnl_computed=False,
                complete_day_verified=False,execution_authorized=False)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--legacy",type=Path,required=True);p.add_argument("--companion",type=Path,required=True)
    sub=p.add_subparsers(dest="cmd",required=True);s=sub.add_parser("save");s.add_argument("--input",type=Path,required=True);s.add_argument("--expected-revision",type=int,required=True);s.add_argument("--reason")
    h=sub.add_parser("history");h.add_argument("--trade-id",required=True);sub.add_parser("inventory")
    a=p.parse_args()
    if a.cmd!="save" and not a.companion.is_file():p.error("Existing companion required")
    with PartialJournal(a.companion,a.legacy) as j:
        if a.cmd=="save":r=j.save(record=decode(strict_json(a.input.read_text(encoding="utf-8-sig"))),expected_revision=a.expected_revision,revision_reason=a.reason)
        elif a.cmd=="history":r=j.history(a.trade_id)
        else:r=j.inventory()
        print(json.dumps(r,indent=2,ensure_ascii=True))

if __name__=="__main__":main()
