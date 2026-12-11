"""Persistent intake for the B-2026 observer, no network or order routing."""
from datetime import date,datetime,timedelta
from pathlib import Path
import json,sqlite3
from copy import deepcopy
from fede_live_observer import Observer,FIELDS
from fede_2026_bound_context_review import digest
from fede_2026_opportunity_ledger_review import clock,ident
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
            elif version not in (1,2):raise ValueError("Unknown observer store version")
            if version in (0,1):
                self.db.execute("CREATE TABLE observer_recoveries (id INTEGER PRIMARY KEY, payload TEXT NOT NULL, recovery_hash TEXT NOT NULL)")
                self.db.execute("PRAGMA user_version=2")
            self.head,self.count,self.halt=self._restore()
            self._recovery_history()
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:self.db.rollback()
            self.db.close();raise
    @classmethod
    def inspect_existing(cls,path,*,day,session,feed_id,contract,input_kind):
        """Read-only snapshot; replay existing v2 journal without initialization or migration."""
        p=Path(path).resolve(strict=True)
        if not p.is_file():raise ValueError("Existing observer database required")
        with p.open("rb") as f:header=f.read(100)
        # Only clean rollback-journal files are supported by this preflight.
        # WAL/hot journals require explicit offline reconciliation, not immutable reads.
        if len(header)!=100 or header[:16]!=b"SQLite format 3\x00" or header[18:20]!=b"\x01\x01":
            raise ValueError("Expected rollback-journal SQLite database")
        if any(Path(str(p)+suffix).exists() for suffix in ("-wal","-shm","-journal")):
            raise ValueError("Database sidecar present; close writer and reconcile")
        s=cls.__new__(cls)
        s.observer=Observer(day=day,session=session,feed_id=feed_id,contract=contract,input_kind=input_kind)
        s.poisoned=False
        s.db=sqlite3.connect(p.as_uri()+"?mode=ro",uri=True,timeout=5,isolation_level=None)
        try:
            s.db.execute("PRAGMA query_only=ON")
            s.db.execute("BEGIN")
            if s.db.execute("PRAGMA user_version").fetchone()[0]!=2:
                raise ValueError("Read-only inspection requires existing v2 journal")
            if s.db.execute("PRAGMA quick_check").fetchall()!=[("ok",)]:
                raise ValueError("SQLite quick check failed")
            s.head,s.count,s.halt=s._restore()
            return s.resume_snapshot()
        finally:
            s.db.close()

    def resume_snapshot(self):
        if self._meta()!=(self.head,self.count,self.halt):raise ValueError("Observer checkpoint changed")
        recoveries=self._recovery_history()
        last_recovery=recoveries[-1]["payload"]["observed_at"] if recoveries else None
        return dict(head_sha256=self.head,accepted_bars=self.count,halt=self.halt,
            last_received_at=self.observer.last_received.isoformat() if self.observer.last_received else None,
            recovery_count=len(recoveries),last_recovery_at=last_recovery,
            recovery_head_sha256=recoveries[-1]["recovery_sha256"] if recoveries else None)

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
    def _recovery_history(self):
        result=[];previous=None;last_end=0
        for i,raw,h in self.db.execute("SELECT id,payload,recovery_hash FROM observer_recoveries ORDER BY id"):
            p=strict_json(raw)
            if i!=len(result)+1 or canonical(p)!=raw or digest(p)!=h or p["previous_recovery_hash"]!=previous:
                raise ValueError("Recovery history integrity mismatch")
            if p["config_sha256"]!=self.observer.config_sha256 or p["previous_halt"] not in ("transport:disconnected","transport:stale_data"):
                raise ValueError("Recovery context mismatch")
            first,last=p["first_seq"],p["last_seq"]
            if not last_end<first<=last+1 or not 0<=last<=self.count:raise ValueError("Recovery range mismatch")
            rows=self.db.execute("SELECT seq,input,prev,row_hash FROM observer_events WHERE seq BETWEEN ? AND ? ORDER BY seq",(first,last)).fetchall()
            if len(rows)!=last-first+1:raise ValueError("Recovery chain mismatch")
            if rows:
                if rows[0][2]!=p["prior_head"] or rows[-1][3]!=p["recovered_head"]:
                    raise ValueError("Recovery chain mismatch")
            else:
                anchor=self.db.execute("SELECT row_hash FROM observer_events WHERE seq=?",(last,)).fetchone()
                expected=anchor[0] if anchor else None
                if p["prior_head"]!=expected or p["recovered_head"]!=expected:
                    raise ValueError("Empty recovery anchor mismatch")
            observed=clock(datetime.fromisoformat(p["observed_at"]))
            if any(strict_json(x[1])["received_at"]!=observed.isoformat() for x in rows):
                raise ValueError("Recovery receipt mismatch")
            if digest([strict_json(x[1]) for x in rows])!=p["recovered_inputs_sha256"]:
                raise ValueError("Recovery input mismatch")
            if p["recovered_bars"]!=len(rows) or p["retroactive_signals_authorized"] is not False:
                raise ValueError("Recovery policy mismatch")
            result.append(dict(payload=p,recovery_sha256=h));previous=h;last_end=last
        return result
    def recover(self,raw_bars,*,now,evidence_ref):
        """Atomic catch-up of a transport interruption with supplied finalized bars.

        This does not authenticate the provider or make historical observations timely.
        Invalid input/conflicting data halts cannot be cleared here.
        """
        t=clock(now);ref=ident(evidence_ref)
        if self.poisoned:raise ValueError("Restart required")
        if self.halt not in ("transport:disconnected","transport:stale_data"):
            raise ValueError("Only recoverable transport halts can be reconciled")
        if not isinstance(raw_bars,list):raise ValueError("Explicit recovery list required")
        stop=min(t.replace(second=t.second//30*30,microsecond=0),self.observer.end)
        start=self.observer.prefix_start+timedelta(seconds=30*self.count)
        required=(stop-start)//timedelta(seconds=30)
        if not 0<=required<=420-self.count or len(raw_bars)!=required:
            raise ValueError("Recovery must cover every missing completed interval")
        if self.observer.last_received is not None and t<self.observer.last_received:
            raise ValueError("Recovery clock precedes last receipt")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            if self._meta()!=(self.head,self.count,self.halt):
                self.poisoned=True;raise ValueError("Concurrent writer changed checkpoint; reopen")
            history=self._recovery_history()
            if history and t<datetime.fromisoformat(history[-1]["payload"]["observed_at"]):
                raise ValueError("Recovery clock precedes prior recovery")
            scratch=deepcopy(self.observer);scratch.halted=False
            previous=self.head;inputs=[]
            for i,raw in enumerate(raw_bars,self.count+1):
                a=normalized(normalize_platform_bar(raw,feed_id=scratch.config["feed_id"],contract=scratch.config["contract"]))
                # Recovery receipt is newly observed, not the original theoretical close.
                if datetime.fromisoformat(a["received_at"])!=t:
                    raise ValueError("Recovery receipt must equal catch-up observation clock")
                b=strict_json(canonical(scratch.ingest(decode(a))))
                h=digest([i,a["start"],a,b,previous])
                self.db.execute("INSERT INTO observer_events VALUES(?,?,?,?,?,?)",(i,a["start"],canonical(a),canonical(b),previous,h))
                previous=h;inputs.append(a)
            payload=dict(config_sha256=scratch.config_sha256,previous_halt=self.halt,
                prior_head=self.head,recovered_head=previous,first_seq=self.count+1,last_seq=self.count+required,
                recovered_bars=required,recovered_inputs_sha256=digest(inputs),observed_at=t.isoformat(),
                evidence_ref=ref,previous_recovery_hash=history[-1]["recovery_sha256"] if history else None,
                retroactive_signals_authorized=False,provider_authenticated=False,execution_authorized=False)
            rh=digest(payload)
            self.db.execute("INSERT INTO observer_recoveries VALUES(?,?,?)",(len(history)+1,canonical(payload),rh))
            self.db.execute("UPDATE observer_meta SET head=?,count=?,halt=NULL WHERE id=1",(previous,self.count+required))
            self.db.commit()
            self.observer=scratch;self.head=previous;self.count+=required;self.halt=None
            return dict(payload=payload,recovery_sha256=rh)
        except BaseException:
            if self.db.in_transaction:self.db.rollback()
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
            if self.halt is None or (reason=="invalid_platform_message" and self.halt in ("transport:disconnected","transport:stale_data")):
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
