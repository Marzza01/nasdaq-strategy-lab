"""Local offline result journal, not an execution ledger or source certification.
Whole decision groups committed atomically, chained and replayable. No raw market tape.
"""
from datetime import datetime,timezone
from pathlib import Path
from fractions import Fraction
from contextlib import contextmanager,closing
import json,sqlite3,re,os
from fede_2026_bound_context_review import digest
from fede_m1_offline_bracket import V2_MODES,V2_POLICY_SHA256,FLAGS,economics as validate_economics
from fede_m1_offline_session import ResearchBudget
from fede_m1_opening_risk_audit import compact

APP=0x464D324A
FORMAT="fede_m1_offline_journal/v1"
MODES=tuple(V2_MODES)
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def hash_ok(x):return isinstance(x,str) and re.fullmatch("[0-9a-f]{64}",x) is not None

class Journal:
    def __init__(self,path,*,manifest_sha256,baseline_sha256,economics,budget_mode):
        if not all(map(hash_ok,(manifest_sha256,baseline_sha256))):raise ValueError("Input digest required")
        validate_economics(**economics)
        self.config=dict(format=FORMAT,manifest_sha256=manifest_sha256,baseline_sha256=baseline_sha256,
            modes=dict(V2_MODES),economics=dict(economics),budget_mode=budget_mode,policy_sha256=V2_POLICY_SHA256,
            input_kind="offline_replay",receipt_clock_simulated=True)
        self.db=sqlite3.connect(Path(path),timeout=5,isolation_level=None)
        try:
            with self.tx():
                ident=self.db.execute("PRAGMA application_id").fetchone()[0]
                version=self.db.execute("PRAGMA user_version").fetchone()[0]
                if (ident,version)==(0,0):
                    if self.db.execute("SELECT name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchone():raise ValueError("Unexpected database")
                    self.db.execute("CREATE TABLE meta(id INTEGER PRIMARY KEY CHECK(id=1),config TEXT NOT NULL,head TEXT,count INTEGER NOT NULL)")
                    self.db.execute("CREATE TABLE decisions(seq INTEGER PRIMARY KEY,cut TEXT NOT NULL UNIQUE,body TEXT NOT NULL,prev TEXT,row_hash TEXT NOT NULL)")
                    self.db.execute("INSERT INTO meta VALUES(1,?,NULL,0)",(canonical(self.config),))
                    self.db.execute(f"PRAGMA application_id={APP}")
                    self.db.execute("PRAGMA user_version=1")
                elif (ident,version)!=(APP,1):raise ValueError("Wrong database")
                self._read()
        except BaseException:self.db.close();raise
    def __enter__(self):return self
    def __exit__(self,*exc):self.db.close()
    @contextmanager
    def tx(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:yield;self.db.commit()
        except BaseException:self.db.rollback();raise
    def _validate_economics(self,r):
        """Bind stored risk plans to the journal's declared research economics."""
        status=r["status"]
        required={"insufficient_risk_budget","not_filled_invalid_bracket_at_open",
                  "opening_risk_exceeds_budget","offline_bracket_scenario"}
        if ("plan" in r)!=(status in required) or ("scenario" in r)!=(status=="offline_bracket_scenario"):
            raise ValueError("Decision plan/status mismatch")
        if "plan" not in r:return
        p=r["plan"]
        eq,pct,fee,slip=validate_economics(**self.config["economics"])
        budget=eq*pct/100
        if (Fraction(p["equity_usd_exact"]),Fraction(p["risk_percent_exact"]),
            Fraction(p["commission_round_trip_usd_exact"]),p["slippage_ticks_per_side"],
            Fraction(p["budget_usd_exact"]))!=(eq,pct,fee,slip,budget):
            raise ValueError("Plan economics differ from journal")
        side=p["side"];close=p["decision_close_ticks"];stop=p["stop_ticks"];target=p["target_ticks"]
        if type(side) is not int or side not in (-1,1) or any(type(x) is not int or x<=0 for x in (close,stop,target)):
            raise ValueError("Invalid stored geometry")
        distance=side*(close-stop)
        unit=Fraction(distance+2*slip,2)+fee
        if distance<=0 or side*(target-close)<=0 or Fraction(p["planned_risk_per_contract_usd_exact"])!=unit:
            raise ValueError("Stored structural risk differs")
        n=p["contracts"]
        if type(n) is not int or n<0 or (n==0)!=(status=="insufficient_risk_budget"):
            raise ValueError("Stored contract count differs")
        has_opening=status in {"opening_risk_exceeds_budget","offline_bracket_scenario"}
        if ("opening_implied_risk_usd_exact" in r)!=has_opening:
            raise ValueError("Opening risk/status mismatch")
        if has_opening:
            opening_risk=Fraction(r["opening_implied_risk_usd_exact"])
            if opening_risk<=0 or (opening_risk>budget)!=(status=="opening_risk_exceeds_budget"):
                raise ValueError("Opening risk cap mismatch")
        if status=="offline_bracket_scenario":
            v=r["scenario"]
            entry=Fraction(str(v["entry_price"]))*4
            ref=Fraction(str(v["entry_reference_price"]))*4
            if entry.denominator!=1 or ref.denominator!=1 or entry!=ref+side*slip:
                raise ValueError("Entry slippage mismatch")
            if any(side*(x-stop)<=0 or side*(target-x)<=0 for x in (entry,ref)):
                raise ValueError("Filled bracket geometry mismatch")
            if opening_risk!=(Fraction(side*(entry-stop)+slip,2)+fee)*n:
                raise ValueError("Filled opening risk mismatch")
            if Fraction(str(v["commission_round_trip_usd"]))!=fee*n:
                raise ValueError("Filled commission mismatch")

    def _apply(self,budgets,body):
        if set(body)!={"cut","observer_payload_sha256","history_sha256","results"}:raise ValueError("Invalid decision fields")
        cut=datetime.fromisoformat(body["cut"])
        if cut.utcoffset() is None or cut.astimezone(timezone.utc).isoformat()!=body["cut"]:raise ValueError("Canonical UTC required")
        if not all(hash_ok(body[k]) for k in ("observer_payload_sha256","history_sha256")):raise ValueError("Missing binding")
        results=body["results"]
        if set(results)!=set(MODES):raise ValueError("All modes required")
        for mode in MODES:
            r=results[mode]
            if any(r.get(k) is not False for k in FLAGS):raise ValueError("Unexpected authorization")
            if r["status"]!="budget_consumed":
                if r["spec_sha256"]!=V2_MODES[mode] or r["eligibility"]["policy_sha256"]!=V2_POLICY_SHA256:raise ValueError("Policy mismatch")
                for c in r["eligibility"]["results"]:
                    if c["cut"]!=body["cut"] or c["observer_payload_sha256"]!=body["observer_payload_sha256"]:raise ValueError("Candidate binding mismatch")
                    if any(v!="unresolved" for v in c["source_conditions"].values()):raise ValueError("Source promotion")
                self._validate_economics(r)
                compact(r)
            def replay():
                if r["status"]=="budget_consumed":raise ValueError("Unjustified budget rejection")
                return r
            if budgets[mode].step(cut,replay)!=r:raise ValueError("Budget mismatch")
        if len({r["status"] for r in results.values()})!=1:raise ValueError("Management entry mismatch")
        if results["fixed"]["status"]!="budget_consumed" and any(r["eligibility"]!=results["fixed"]["eligibility"] for r in results.values()):
            raise ValueError("Management eligibility mismatch")
        if any(r.get("plan")!=results["fixed"].get("plan") or
               r.get("opening_implied_risk_usd_exact")!=results["fixed"].get("opening_implied_risk_usd_exact")
               for r in results.values()):
            raise ValueError("Management risk plan mismatch")
        if results["fixed"]["status"]=="offline_bracket_scenario":
            keys=("entry_bar_start","entry_price","entry_reference_price","contracts")
            baseline=tuple(results["fixed"]["scenario"][k] for k in keys)
            if any(tuple(r["scenario"][k] for k in keys)!=baseline for r in results.values()):
                raise ValueError("Management fill mismatch")
    def _read(self):
        meta=self.db.execute("SELECT config,head,count FROM meta WHERE id=1").fetchone()
        if meta is None or meta[0]!=canonical(self.config):raise ValueError("Journal configuration mismatch")
        budgets={k:ResearchBudget(self.config["budget_mode"]) for k in MODES}
        rows=[];prev=None
        for seq,cut,raw,p,h in self.db.execute("SELECT seq,cut,body,prev,row_hash FROM decisions ORDER BY seq"):
            body=json.loads(raw)
            if seq!=len(rows)+1 or cut!=body["cut"] or raw!=canonical(body) or p!=prev or digest([seq,body,p])!=h:raise ValueError("Journal integrity mismatch")
            self._apply(budgets,body);rows.append(body);prev=h
        if (prev,len(rows))!=(meta[1],meta[2]):raise ValueError("Journal head mismatch")
        return rows,budgets,prev
    def snapshot(self):
        with self.tx():
            rows,budgets,head=self._read()
            return dict(count=len(rows),head=head,rows=rows)
    def append(self,*,cut,observer_payload_sha256,history_sha256,results):
        if cut.utcoffset() is None:raise ValueError("Aware cutoff required")
        body=dict(cut=cut.astimezone(timezone.utc).isoformat(),observer_payload_sha256=observer_payload_sha256,
            history_sha256=history_sha256,results=results)
        with self.tx():
            rows,budgets,head=self._read()
            for old in rows:
                if old["cut"]==body["cut"]:
                    if canonical(old)!=canonical(body):raise ValueError("Conflicting existing decision")
                    return False
            self._apply(budgets,body)
            seq=len(rows)+1;h=digest([seq,body,head])
            self.db.execute("INSERT INTO decisions VALUES(?,?,?,?,?)",(seq,body["cut"],canonical(body),head,h))
            self.db.execute("UPDATE meta SET head=?,count=? WHERE id=1",(h,seq))
            return True
    def restored_budgets(self):
        with self.tx():return self._read()[1]
    def backup(self,path):
        p=Path(path)
        with self.tx():self._read()
        try:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        except FileExistsError as exc:raise ValueError("Backup target exists") from exc
        os.close(fd)
        try:
            with closing(sqlite3.connect(p)) as target:self.db.backup(target)
            config={k:self.config[k] for k in ("manifest_sha256","baseline_sha256","economics","budget_mode")}
            with Journal(p,**config) as checked:checked.snapshot()
        except BaseException:
            p.unlink(missing_ok=True);raise
