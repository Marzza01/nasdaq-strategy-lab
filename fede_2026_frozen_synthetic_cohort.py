"""Frozen synthetic session tapes and chronological cohorts; no automatic source selection."""
from datetime import timedelta
from itertools import groupby
from fede_2026_bound_context_review import digest,context_identity
from fede_2026_opportunity_ledger_review import clock,bounds,ident
from fede_2026_session_budget_review import review_budget
from fede_2026_synthetic_pipeline import prepare as minute_prepare,path_digest,FLAGS
from fede_2026_managed_synthetic import prepare as managed_prepare
from fede_2026_m3_synthetic_bridge import prepare as native_prepare
from fede_2026_synthetic_cohort import process,process_m3
from fede_b2026_bracket_replay import Bar
from fede_day17_19_execution_review import ticks

POLICY="frozen_synthetic_cohort_v1"

def validate_tape(bars,start,end,seconds):
    step=timedelta(seconds=seconds)
    if len(bars)!=(end-start)//step:raise ValueError("Incomplete session tape")
    for i,b in enumerate(bars):
        if clock(b.start)!=start+i*step:raise ValueError("Noncontiguous session tape")
        o,h,l,c=(ticks(getattr(b,k)) for k in ("open","high","low","close"))
        if not l<=min(o,c)<=max(o,c)<=h:raise ValueError("Invalid tape OHLC")

def minute_bars(bars):
    return [Bar(a.start,a.open,max(a.high,b.high),min(a.low,b.low),b.close) for a,b in zip(bars[::2],bars[1::2])]

def prepare(*,tapes,cases):
    """Preflight every case before any database mutation. No numerical outcomes."""
    if not tapes or not cases:raise ValueError("Nonempty tapes and cases required")
    tape_map={};account=None;feed=None
    for t in tapes:
        if set(t)!={"day","session","feed_id","instrument","seconds","kind","bars","path_sha256","evidence_ref"}:
            raise ValueError("Exact tape binding required")
        if t["kind"]!="synthetic_control" or t["instrument"]!="MNQ" or type(t["seconds"]) is not int or t["seconds"] not in (30,60):
            raise ValueError("Explicit synthetic MNQ tape required")
        start,end=bounds(t["day"],t["session"]);validate_tape(t["bars"],start,end,t["seconds"])
        if t["path_sha256"]!=path_digest(t["bars"]):raise ValueError("Tape hash mismatch")
        k=(t["day"].isoformat(),t["session"])
        if k in tape_map:raise ValueError("Duplicate session tape")
        fid=ident(t["feed_id"]);ident(t["evidence_ref"])
        if feed is None:feed=fid
        if feed!=fid:raise ValueError("Mixed cohort feed")
        tape_map[k]=(t,start,end)
    rows=[];ids=set();modes={};used_tapes=set()
    for a in cases:
        q=a["context_packet"];ctx,h=context_identity(q["context"]);cut=clock(q["context"]["as_of"])
        if account is None:account=ctx["account_scope"]
        if ctx["account_scope"]!=account or ctx["feed_id"]!=feed or ctx["instrument"]!="MNQ":
            raise ValueError("Mixed cohort context")
        k=(ctx["day"],ctx["session"])
        if k not in tape_map:raise ValueError("Missing session tape")
        used_tapes.add(k);t,start,end=tape_map[k]
        mode=review_budget(**q["ledger_inputs"])["budget_mode"]
        if mode not in ("one_daily","one_each_session"):raise ValueError("Explicit daily budget required")
        if modes.setdefault(ctx["day"],mode)!=mode:raise ValueError("Mixed daily budget mode")
        if (*k,ctx["opportunity_id"]) in ids:raise ValueError("Duplicate opportunity in cohort")
        ids.add((*k,ctx["opportunity_id"]))
        base={j:a[j] for j in ("context_packet","plan","target")}
        native=ctx["model"]=="M3";sec=30 if native else 60
        if ctx["trigger_seconds"]!=sec or cut>=end or (cut-start)%timedelta(seconds=sec):
            raise ValueError("Case cadence or cutoff invalid")
        if native:
            if set(a)!=set(base)|{"prefix","trigger","management","native_sha256","bars","path_binding"}:
                raise ValueError("Exact native case required")
            if t["seconds"]!=30:raise ValueError("Native 30s tape required")
            p=native_prepare(**base,prefix=a["prefix"],trigger=a["trigger"],management=a["management"])
            frozen=p["native_sha256"];field="native_sha256"
            blockers=p["frozen"]["blockers"];managed=None
            n=(cut-start)//timedelta(seconds=30)
            if path_digest(a["prefix"])!=path_digest(t["bars"][:n]):raise ValueError("Prefix differs from common tape")
        else:
            extra={"management","managed_sha256"} if "management" in a else set()
            if set(a)!=set(base)|{"frozen_sha256","bars","path_binding"}|extra:raise ValueError("Exact minute case required")
            p=minute_prepare(**base);frozen=p["frozen_sha256"];field="frozen_sha256";blockers=p["frozen"]["blockers"];managed=None
            if extra:
                m=managed_prepare(**base,management=a["management"]);managed=m["managed_sha256"]
                if managed!=a["managed_sha256"]:raise ValueError("Frozen management changed")
        if a[field]!=frozen:raise ValueError("Frozen case changed")
        path=t["bars"] if sec==t["seconds"] else minute_bars(t["bars"])
        expected=path[(cut-start)//timedelta(seconds=sec):]
        ph=path_digest(a["bars"])
        if ph!=path_digest(expected):raise ValueError("Replay path differs from common tape")
        b=a["path_binding"];keys={field,"feed_id","instrument","path_sha256","kind","known_at","evidence_ref"}
        if native:keys.add("seconds")
        if set(b)!=keys or b["kind"]!="synthetic_control" or (native and (type(b["seconds"]) is not int or b["seconds"]!=30)):
            raise ValueError("Explicit synthetic path binding required")
        if any(b[j]!=v for j,v in {field:frozen,"feed_id":feed,"instrument":"MNQ","path_sha256":ph}.items()):
            raise ValueError("Path binding mismatch")
        if clock(b["known_at"])<end:raise ValueError("Incomplete path availability")
        ident(b["evidence_ref"])
        row={"context":ctx,"context_sha256":h,"frozen":frozen,"managed":managed,"path_sha256":ph,
             "path_binding":{**b,"known_at":clock(b["known_at"]).isoformat()},"blockers":blockers}
        rows.append((row,a))
    if used_tapes!=set(tape_map):raise ValueError("Unused session tape")
    rows.sort(key=lambda x:(x[0]["context"]["day"],x[0]["context"]["as_of"],x[0]["context"]["opportunity_id"]))
    manifest={"policy":POLICY,"account_scope":account,"feed_id":feed,"daily_modes":modes,
        "tapes":[{**{j:v for j,v in t.items() if j!="bars"},"day":k[0]} for k,(t,_,_) in sorted(tape_map.items())],
        "cases":[r for r,_ in rows]}
    return manifest,digest(manifest),rows

def run(path,*,tapes,cases,manifest_sha256):
    manifest,h,rows=prepare(tapes=tapes,cases=cases)
    if h!=manifest_sha256:raise ValueError("Frozen cohort changed")
    out=[];blocked_days=set()
    for (day,cut),items in groupby(rows,key=lambda x:(x[0]["context"]["day"],x[0]["context"]["as_of"])):
        group=list(items);tie=len(group)>1
        if tie:blocked_days.add(day)
        for r,a in group:
            ctx=r["context"]
            if tie:result={"status":"abstain_or_review","blockers":["simultaneous_opportunities_require_adjudication"]}
            elif day in blocked_days:result={"status":"abstain_or_review","blockers":["earlier_unresolved_cohort_decision"]}
            elif r["blockers"]:
                blocked_days.add(day);result={"status":"abstain_or_review","blockers":r["blockers"]}
            else:
                fn=process_m3 if ctx["model"]=="M3" else process
                result=fn(path,cohort_id="frozen:"+h,**a)
                if result["status"]=="abstain_or_review":blocked_days.add(day)
            out.append({"context":ctx,"result":{"numerical_result":None,"synthetic_slot_consumed":False,
                "synthetic_slot_released":False,**result,**FLAGS}})
    return {"manifest_sha256":h,"results":out,"source_assertions_added":0,"historical_performance":False,**FLAGS}
