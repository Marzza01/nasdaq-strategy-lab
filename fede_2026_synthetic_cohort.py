"""Persistent budget for isolated synthetic cohorts, never a real account ledger."""
import json
import sqlite3
from contextlib import closing
from fede_2026_synthetic_pipeline import prepare,run,path_digest,FLAGS
from fede_2026_managed_synthetic import prepare as managed_prepare,run as managed_run
from fede_2026_bound_context_review import digest
from fede_2026_session_budget_review import review_budget
from fede_2026_opportunity_ledger_review import ident,clock
from datetime import datetime,timedelta
from fede_day17_19_execution_review import ticks

def connect(path):
    return sqlite3.connect(path,timeout=60,isolation_level=None)

def initialize(db):
    db.execute("""CREATE TABLE IF NOT EXISTS synthetic_days(
      cohort TEXT, account TEXT, day TEXT, mode TEXT,
      PRIMARY KEY(cohort,account,day))""")
    db.execute("""CREATE TABLE IF NOT EXISTS synthetic_results(
      cohort TEXT, account TEXT, day TEXT, session TEXT, cut TEXT,
      frozen TEXT, request_hash TEXT, opportunity TEXT, consumed INTEGER,
      result TEXT, PRIMARY KEY(cohort,account,day,frozen),
      UNIQUE(cohort,account,day,session,opportunity),
      FOREIGN KEY(cohort,account,day) REFERENCES synthetic_days(cohort,account,day))""")

def process(path,*,cohort_id,context_packet,plan,target,frozen_sha256,bars,path_binding,management=None,managed_sha256=None):
    """Replay one explicit synthetic case; atomic consumption, no live side effects."""
    cohort=ident(cohort_id)
    p=prepare(context_packet=context_packet,plan=plan,target=target)
    if p["frozen_sha256"]!=frozen_sha256:raise ValueError("Frozen plan changed")
    if (management is None)!=(managed_sha256 is None):raise ValueError("Complete managed plan binding required")
    if management is not None:
        mp=managed_prepare(context_packet=context_packet,plan=plan,target=target,management=management)
        if mp["managed_sha256"]!=managed_sha256:raise ValueError("Frozen management changed")
    f=p["frozen"];ctx=f["context"]
    base={"status":"abstain_or_review","numerical_result":None,"synthetic_slot_consumed":False,
          "synthetic_slot_released":False,"reentry_authorized":False,**FLAGS}
    if p["status"]!="synthetic_replay_ready":
        return {**base,"blockers":f["blockers"]}
    if not isinstance(path_binding,dict) or set(path_binding)!={"frozen_sha256","feed_id","instrument","path_sha256","kind","known_at","evidence_ref"}:
        raise ValueError("Exact path binding required")
    if path_binding["kind"]!="synthetic_control":
        return {**base,"blockers":["historical_source_replay_not_certified"]}
    mode=review_budget(**context_packet["ledger_inputs"])["budget_mode"]
    if mode not in ("one_daily","one_each_session"):raise ValueError("Explicit synthetic budget required")
    key=(cohort,ctx["account_scope"],ctx["day"])
    ph=path_digest(bars)
    if path_binding["path_sha256"]!=ph:raise ValueError("Path hash mismatch")
    if any(path_binding[k]!=v for k,v in {"frozen_sha256":frozen_sha256,"feed_id":ctx["feed_id"],"instrument":"MNQ"}.items()):raise ValueError("Path identity mismatch")
    ident(path_binding["evidence_ref"])
    cut=datetime.fromisoformat(f["cut"]);end=datetime.fromisoformat(f["end"])
    if clock(path_binding["known_at"])<end:raise ValueError("Incomplete path availability")
    if len(bars)!=int((end-cut)/timedelta(minutes=1)) or any(clock(b.start)!=cut+i*timedelta(minutes=1) for i,b in enumerate(bars)):raise ValueError("Incomplete or noncontiguous replay path")
    for b in bars:
        o,h,l,c=(ticks(getattr(b,k)) for k in ("open","high","low","close"))
        if not l<=min(o,c)<=max(o,c)<=h:raise ValueError("Invalid OHLC")
    req=digest({"frozen":frozen_sha256,"path":ph,"binding":{
        **path_binding,"known_at":clock(path_binding["known_at"]).isoformat()}})
    if management is not None:req=digest({"base_request":req,"managed_sha256":managed_sha256})
    with closing(connect(path)) as db:
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("BEGIN IMMEDIATE")
            initialize(db)
            old=db.execute("SELECT mode FROM synthetic_days WHERE cohort=? AND account=? AND day=?",key).fetchone()
            if old and old[0]!=mode:raise ValueError("Cohort daily budget mode changed")
            prior=db.execute("""SELECT request_hash,result FROM synthetic_results
                WHERE cohort=? AND account=? AND day=? AND frozen=?""",(*key,frozen_sha256)).fetchone()
            if prior:
                if prior[0]!=req:raise ValueError("Previously recorded scenario changed")
                result=json.loads(prior[1]);db.commit()
                return {**result,"idempotent_replay":True}
            rows=db.execute("""SELECT session,cut,opportunity,consumed FROM synthetic_results
                WHERE cohort=? AND account=? AND day=?""",key).fetchall()
            if any(s==ctx["session"] and o==ctx["opportunity_id"] for s,c,o,n in rows):
                raise ValueError("Opportunity already recorded with different plan")
            if any(c>=f["cut"] for s,c,o,n in rows):
                raise ValueError("Chronological distinct decision required")
            used=any(n and (mode=="one_daily" or s==ctx["session"]) for s,c,o,n in rows)
            if used:
                result={**base,"status":"synthetic_budget_blocked","blockers":["synthetic_budget_consumed"]}
            elif management is not None:
                result=managed_run(context_packet=context_packet,plan=plan,target=target,management=management,managed_sha256=managed_sha256,
                    frozen_sha256=frozen_sha256,bars=bars,path_binding=path_binding)
            else:
                result=run(context_packet=context_packet,plan=plan,target=target,
                    frozen_sha256=frozen_sha256,bars=bars,path_binding=path_binding)
            result={**result,"cohort_id":cohort,"budget_mode":mode,"persistent_synthetic_record":True,
                "idempotent_replay":False}
            db.execute("INSERT OR IGNORE INTO synthetic_days VALUES(?,?,?,?)",(*key,mode))
            db.execute("INSERT INTO synthetic_results VALUES(?,?,?,?,?,?,?,?,?,?)",
                (*key,ctx["session"],f["cut"],frozen_sha256,req,ctx["opportunity_id"],
                 int(result["synthetic_slot_consumed"]),json.dumps(result,sort_keys=True,allow_nan=False)))
            db.commit();return result
        except BaseException:
            db.rollback();raise
