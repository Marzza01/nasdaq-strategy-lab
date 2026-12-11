"""Persistent intake for the B-2026 observer, no network or order routing."""
from datetime import date,datetime,timedelta
from pathlib import Path
import json,sqlite3
from fede_live_observer import Observer,FIELDS
from fede_2026_bound_context_review import digest
from fede_2026_opportunity_ledger_review import clock
from fede_local_journal_ui import strict_json

FORMAT="fede_observer_store/v1"
def normalized(row):
    if not isinstance(row,dict) or set(row)!=FIELDS:raise ValueError("Exact observer input required")
    return dict(row,start=clock(row["start"]).isoformat(),received_at=clock(row["received_at"]).isoformat())
def decode(row):
    return dict(row,start=datetime.fromisoformat(row["start"]),received_at=datetime.fromisoformat(row["received_at"]))
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False,ensure_ascii=True)

def normalize_platform_bar(raw,*,feed_id,contract):
    """Closing-time platform OHLCV; offset-aware timestamps only; no feed authentication."""
    if set(raw)!={"close_at","received_at","open_ticks","high_ticks","low_ticks","close_ticks","volume","feed_id","contract","seconds","finalized"}:
        raise ValueError("Exact finalized platform fields required")
    if raw["feed_id"]!=feed_id or raw["contract"]!=contract or type(raw["seconds"]) is not int or raw["seconds"]!=30 or raw["finalized"] is not True:
        raise ValueError("Platform identity, cadence or finalization mismatch")
    end=clock(datetime.fromisoformat(raw["close_at"]));received=clock(datetime.fromisoformat(raw["received_at"]))
    if end.second not in (0,30) or end.microsecond or received<end:raise ValueError("Closing clock invalid")
    return dict(start=end-timedelta(seconds=30),received_at=received,**{k:raw[k] for k in ("open_ticks","high_ticks","low_ticks","close_ticks","volume","feed_id","contract")})

class ObserverStore:
    def __init__(self,path,*,day,session,feed_id,contract,input_kind):
        self.observer=Observer(day=day,session=session,feed_id=feed_id,contract=contract,input_kind=input_kind)
        p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(p,timeout=5,isolation_level=None)
        self.poisoned=False
        try:
            self.db.execute("BEGIN IMMEDIATE")
            version=self.db.execute("PRAGMA user_version").fetchone()[0]
            if version==0:
                if self.db.execute("SELECT name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchone():raise ValueError("Unexpected database")
                self.db.execute("CREATE TABLE observer_meta (id INTEGER PRIMARY KEY CHECK(id=1), config TEXT NOT NULL, head TEXT, count INTEGER NOT NULL, halt TEXT)")
                self.db.execute("CREATE TABLE observer_events (seq INTEGER PRIMARY KEY, bar_start TEXT UNIQUE NOT NULL, input TEXT NOT NULL, output TEXT NOT NULL, prev TEXT, row_hash TEXT NOT NULL)")
                self.db.execute("INSERT INTO observer_meta VALUES(1,?,NULL,0,NULL)",(canonical(dict(format=FORMAT,observer=self.observer.config)),))
                self.db.execute("PRAGMA user_version=1")
            elif version!=1:raise ValueError("Unknown observer store version")
            self.head,self.count,self.halt=self._restore()
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:self.db.rollback()
            self.db.close();raise
    def close(self):self.db.close()
    def __enter__(self):return self
    def __exit__(self,*exc):self.close()
    def _meta(self):
        r=self.db.execute("SELECT config,head,count,halt FROM observer_meta WHERE id=1").fetchone()
        if r is None or r[0]!=canonical(dict(format=FORMAT,observer=self.observer.config)):raise ValueError("Observer store configuration mismatch")
        return r[1:]
    def _restore(self):
        head,count,halt=self._meta();prev=None;n=0
        for seq,start,raw,out,p,h in self.db.execute("SELECT seq,bar_start,input,output,prev,row_hash FROM observer_events ORDER BY seq"):
            n+=1
            a=strict_json(raw);b=strict_json(out)
            if seq!=n or p!=prev or start!=a["start"] or canonical(a)!=raw or canonical(b)!=out or digest([seq,start,a,b,p])!=h:
                raise ValueError("Observer journal integrity mismatch")
            if canonical(self.observer.ingest(decode(a)))!=out:raise ValueError("Observer output no longer reproducible")
            prev=h
        if (head,count)!=(prev,n):raise ValueError("Observer checkpoint mismatch")
        self.observer.halted=halt is not None
        return head,count,halt
    def ingest(self,row):
        if self.poisoned:raise ValueError("Restart required")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            if self._meta()!=(self.head,self.count,self.halt):
                self.poisoned=True;raise ValueError("Concurrent writer changed checkpoint; reopen")
            if self.halt is not None:raise ValueError("Durable halt: manual reconciliation required")
            try:
                a=normalized(row)
                prior=self.db.execute("SELECT input,output FROM observer_events WHERE bar_start=?",(a["start"],)).fetchone()
                if prior is not None:
                    if prior[0]!=canonical(a):raise ValueError("Conflicting repeated bar")
                    self.db.commit()
                    return dict(status="duplicate_exact",output=strict_json(prior[1]))
                b=strict_json(canonical(self.observer.ingest(decode(a))))
            except Exception as exc:
                # Persist safe reason class, not vendor messages, secrets or raw invalid payload.
                self.halt="invalid_or_conflicting_input:"+type(exc).__name__
                self.observer.halted=True
                self.db.execute("UPDATE observer_meta SET halt=? WHERE id=1",(self.halt,))
                self.db.commit();raise
            n=self.count+1;h=digest([n,a["start"],a,b,self.head])
            self.db.execute("INSERT INTO observer_events VALUES(?,?,?,?,?,?)",(n,a["start"],canonical(a),canonical(b),self.head,h))
            self.db.execute("UPDATE observer_meta SET head=?,count=? WHERE id=1",(h,n))
            self.db.commit();self.head=h;self.count=n
            return dict(status="accepted",output=b)
        except BaseException:
            if self.db.in_transaction:
                self.db.rollback();self.poisoned=True
            raise
    def halt_transport(self,reason):
        """Persist transport faults. No automatic clearing or guessed backfill."""
        if reason not in ("disconnected","stale_data","invalid_platform_message"):
            raise ValueError("Unknown transport fault")
        if self.poisoned:raise ValueError("Restart required")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            if self._meta()!=(self.head,self.count,self.halt):
                self.poisoned=True;raise ValueError("Concurrent writer changed checkpoint; reopen")
            if self.halt is None:
                self.db.execute("UPDATE observer_meta SET halt=? WHERE id=1",("transport:"+reason,))
                self.db.commit()
                self.halt="transport:"+reason
                self.observer.halted=True
            else:self.db.commit()
        except BaseException:
            if self.db.in_transaction:self.db.rollback()
            self.poisoned=True;raise
    def check_health(self,*,now,max_lag_seconds):
        """Check explicit receiver clock against next expected close; no clock authentication."""
        t=clock(now)
        if type(max_lag_seconds) is not int or max_lag_seconds<0:raise ValueError("Explicit nonnegative lag limit required")
        if self.halt is not None or self.poisoned:return "halted"
        next_close=self.observer.prefix_start+timedelta(seconds=30*(self.count+1))
        if next_close>self.observer.end:return "complete"
        if t>next_close+timedelta(seconds=max_lag_seconds):
            self.halt_transport("stale_data");return "halted"
        return "awaiting_bar"
    def ingest_platform(self,raw):
        """Connect normalized finalized messages to the durable observer."""
        try:
            row=normalize_platform_bar(raw,feed_id=self.observer.config["feed_id"],contract=self.observer.config["contract"])
        except (ValueError,TypeError,KeyError,AttributeError):
            self.halt_transport("invalid_platform_message");raise
        return self.ingest(row)
    def status(self):
        return dict(config=self.observer.config,accepted_bars=self.count,head_sha256=self.head,
            halt=self.halt,restart_required=self.poisoned,live_feed_authenticated=False,
            broker_demo_connected=False,execution_authorized=False)
