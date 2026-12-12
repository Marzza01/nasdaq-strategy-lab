"""Private local M1 review evidence log; never an execution journal or order API."""
from datetime import date,datetime
from pathlib import Path
import sqlite3
from contextlib import contextmanager
from fede_live_observer_store import canonical,decode
from fede_local_journal_ui import strict_json
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import review_observer_m1_risk,reconcile_observer_m1_position
from fede_2026_opportunity_ledger_review import clock

FORMAT="fede_m1_evidence/v1"
APP=0x464D3145
# Tagged clocks preserve type, unlike guessing which evidence strings are dates.
def encode(x):
    if isinstance(x,datetime):return {"@datetime":clock(x).isoformat()}
    if type(x) is date:return {"@date":x.isoformat()}
    if isinstance(x,dict):
        if any(not isinstance(k,str) or k.startswith("@") for k in x):
            raise ValueError("Reserved evidence key")
        return {k:encode(v) for k,v in x.items()}
    if isinstance(x,list):return [encode(v) for v in x]
    if x is None or type(x) in (str,int,float,bool):return x
    raise ValueError("Unsupported evidence value")

def restore(x):
    if isinstance(x,dict):
        if set(x)=={"@datetime"}:return clock(datetime.fromisoformat(x["@datetime"]))
        if set(x)=={"@date"}:return date.fromisoformat(x["@date"])
        return {k:restore(v) for k,v in x.items()}
    if isinstance(x,list):return [restore(v) for v in x]
    return x

class M1EvidenceStore:
    """Separate database pinned to a verified ObserverStore; checksums not signatures."""
    def __init__(self,path,observer):
        p=Path(path).resolve()
        parent=Path(observer.db.execute("PRAGMA database_list").fetchone()[2]).resolve()
        if p==parent:raise ValueError("Separate evidence database required")
        self.observer=observer
        p.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(p,timeout=5,isolation_level=None)
        try:
            with self.transaction():
                identity=self.db.execute("PRAGMA application_id").fetchone()[0]
                version=self.db.execute("PRAGMA user_version").fetchone()[0]
                if (identity,version)==(0,0):
                    if self.db.execute("SELECT name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchone():
                        raise ValueError("Unexpected evidence database")
                    self.db.execute("CREATE TABLE meta(id INTEGER PRIMARY KEY CHECK(id=1),config TEXT NOT NULL,head TEXT,count INTEGER NOT NULL)")
                    self.db.execute("CREATE TABLE evidence(seq INTEGER PRIMARY KEY,kind TEXT NOT NULL,raw TEXT NOT NULL,result TEXT NOT NULL,prev TEXT,row_hash TEXT NOT NULL)")
                    self.db.execute("INSERT INTO meta VALUES(1,?,NULL,0)",(canonical(dict(format=FORMAT,config=observer.observer.config)),))
                    self.db.execute(f"PRAGMA application_id={APP}")
                    self.db.execute("PRAGMA user_version=1")
                elif (identity,version)!=(APP,1):raise ValueError("Wrong evidence database")
                self._history()
        except BaseException:
            self.db.close();raise
    def __enter__(self):return self
    def __exit__(self,*exc):self.close()
    def close(self):self.db.close()
    @contextmanager
    def transaction(self):
        # Lock parent before companion; never change parent data.
        self.observer.db.execute("BEGIN IMMEDIATE")
        try:
            if self.observer.poisoned or self.observer._meta()!=(self.observer.head,self.observer.count,self.observer.halt):
                raise ValueError("Observer changed; reopen")
            self.db.execute("BEGIN IMMEDIATE")
            try:
                yield
                self.db.commit()
            except BaseException:
                self.db.rollback();raise
        finally:self.observer.db.rollback()
    def _compute(self,kind,raw):
        q=restore(raw)
        seq=q.pop("observer_seq")
        if type(seq) is not int or not 1<=seq<=self.observer.count:
            raise ValueError("Unknown observer sequence")
        parent=self.observer.db.execute("SELECT output,row_hash FROM observer_events WHERE seq=?",(seq,)).fetchone()
        if parent is None or parent[1]!=q.pop("observer_row_hash"):
            raise ValueError("Observer anchor mismatch")
        if any(r["payload"]["first_seq"]<=seq<=r["payload"]["last_seq"] for r in self.observer._recovery_history()):
            raise ValueError("Recovered observation cannot anchor timely review")
        output=strict_json(parent[0])
        rows=[];prev=None
        for i,start,a,b,p,h in self.observer.db.execute(
                "SELECT seq,bar_start,input,output,prev,row_hash FROM observer_events ORDER BY seq"):
            a=strict_json(a);b=strict_json(b)
            if i!=len(rows)+1 or start!=a["start"] or p!=prev or digest([i,start,a,b,p])!=h:
                raise ValueError("Observer anchor chain changed")
            rows.append(a);prev=h
        if rows!=self.observer.observer.rows or prev!=self.observer.head:
            raise ValueError("Observer prefix changed")
        rows=rows[:seq]
        from fede_2026_m1_objective_risk_binding import review_objective_risk,reconcile_objective_position
        from fede_m1_integrated_review import review as integrated_review
        link=q.pop("integrated_review_row_hash",None) if kind=="objective_position" else None
        if kind=="integrated_review":q.pop("revision_parent_hash",None)
        fn={"integrated_review":integrated_review,"risk":review_observer_m1_risk,"position":reconcile_observer_m1_position,
            "objective_risk":review_objective_risk,"objective_position":reconcile_objective_position}.get(kind)
        if fn is None:raise ValueError("Unknown evidence kind")
        result=fn(output=output,prefix_rows=rows,**q)
        if any(result.get(k) is not False for k in ("execution_authorized","trade_signal","backtest_trade","live_order")):
            raise ValueError("Unexpected authorization")
        if link is not None:result=dict(result,integrated_review_row_hash=link)
        return result

    def _validate_progress(self,kind,raw,history):
        if kind=="integrated_review" and "revision_parent_hash" in raw:
            from fede_m1_condition_revision import validate
            validate(raw,history)
        if kind not in ("position","objective_position"):return
        a=restore(raw)
        risk={k:raw[k] for k in ("observer_seq","observer_row_hash","record_id","context_packet","plan")}
        objective=kind=="objective_position"
        prerequisite="objective_risk" if objective else "risk"
        if objective:
            risk["selection"]=raw["selection"]
            if "htf_history" in raw:risk["htf_history"]=raw["htf_history"]
        matching=[r for r in history if r["kind"]==prerequisite and r["input"]==risk]
        if not matching:
            raise ValueError("Persist exact objective risk plan before position" if objective else "Persist exact risk plan before position")
        if objective and matching[0]["result"]["objective_declaration_sha256"]!=a["objective_binding_sha256"]:
            raise ValueError("Persisted objective binding mismatch")
        link=raw.get("integrated_review_row_hash")
        if "integrated_review_row_hash" in raw:
            if not objective or not isinstance(link,str):raise ValueError("Explicit integrated review link required")
            candidates=[r for r in history if r["kind"]=="integrated_review" and r["row_hash"]==link]
            if len(candidates)!=1:raise ValueError("Integrated review anchor absent")
            linked=candidates[0]
            if any(linked["input"].get(k)!=v for k,v in risk.items()) or linked["input"].get("htf_history")!=risk.get("htf_history"):
                raise ValueError("Integrated review initial declaration mismatch")
            declared=linked["result"]["sections"]["objective_risk"]
            if declared is None or declared["objective_declaration_sha256"]!=a["objective_binding_sha256"]:
                raise ValueError("Integrated review objective binding mismatch")

        # The legacy unbound position workflow stays readable, but cannot
        # bypass a persisted objective declaration for the same candidate/risk.
        if not objective:
            for r in history:
                if r["kind"]=="objective_risk" and all(r["input"].get(k)==v for k,v in risk.items()):
                    raise ValueError("Objective-bound position required")
        for r in history:
            if r["kind"] not in ("position","objective_position"):continue
            b=restore(r["input"])
            if a["position_scope"]["trade_id"]!=b["position_scope"]["trade_id"]:continue
            if r["kind"]!=kind:raise ValueError("Position evidence kind changed")
            if objective and any(a.get(k)!=b.get(k) for k in ("selection","htf_history","objective_binding_sha256","integrated_review_row_hash")):
                raise ValueError("Initial objective evidence changed")
            for k in ("observer_seq","observer_row_hash","record_id","context_packet","plan","position_binding","position_scope"):
                if a[k]!=b[k]:raise ValueError("Trade identity or initial evidence changed")
            x,y=a["position"],b["position"]
            if clock(x["as_of"])<=clock(y["as_of"]):raise ValueError("Position cutoff must advance")
            for k in ("side","order","entry_fill","plan"):
                if x[k]!=y[k]:raise ValueError("Initial position changed")
            if any(v not in x["exit_fills"] for v in y["exit_fills"]):
                raise ValueError("Prior exit evidence missing")
            if any(x["events"].get(k)!=v for k,v in y["events"].items()):
                raise ValueError("Prior management evidence missing")
            for k in ("events","coverage","execution_reports"):
                if any(v not in (a["post_ledger_inputs"].get(k) or []) for v in (b["post_ledger_inputs"].get(k) or [])):
                    raise ValueError("Prior post-entry ledger evidence missing")

    def _history(self):
        meta=self.db.execute("SELECT config,head,count FROM meta WHERE id=1").fetchone()
        if meta is None or meta[0]!=canonical(dict(format=FORMAT,config=self.observer.observer.config)):
            raise ValueError("Evidence configuration mismatch")
        out=[];prev=None
        for n,kind,raw,result,p,h in self.db.execute("SELECT seq,kind,raw,result,prev,row_hash FROM evidence ORDER BY seq"):
            a=strict_json(raw);b=strict_json(result)
            if n!=len(out)+1 or p!=prev or canonical(a)!=raw or canonical(b)!=result or digest([n,kind,a,b,p])!=h:
                raise ValueError("Evidence chain mismatch")
            self._validate_progress(kind,a,out)
            if canonical(self._compute(kind,a))!=result:
                raise ValueError("Evidence review no longer reproducible")
            out.append(dict(seq=n,kind=kind,input=a,result=b,row_hash=h));prev=h
        if meta[1:]!=(prev,len(out)):raise ValueError("Evidence checkpoint mismatch")
        return out

    def history(self):
        with self.transaction():return self._history()

    def save(self,*,kind,observer_seq,observer_row_hash,expected_head,**kwargs):
        raw=encode(dict(observer_seq=observer_seq,observer_row_hash=observer_row_hash,**kwargs))
        with self.transaction():
            history=self._history();prev=history[-1]["row_hash"] if history else None
            if expected_head!=prev:raise ValueError("Stale evidence head")
            for r in history:
                if r["kind"]==kind and r["input"]==raw:return r
            self._validate_progress(kind,raw,history)
            result=self._compute(kind,raw)
            n=len(history)+1;h=digest([n,kind,raw,result,prev])
            self.db.execute("INSERT INTO evidence VALUES(?,?,?,?,?,?)",(n,kind,canonical(raw),canonical(result),prev,h))
            self.db.execute("UPDATE meta SET head=?,count=? WHERE id=1",(h,n))
            return dict(seq=n,kind=kind,input=raw,result=result,row_hash=h)
