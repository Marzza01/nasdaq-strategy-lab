"""Full offline session integration audit; previously exposed archive, no live claims."""
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import date,datetime,timedelta
from collections import Counter
from time import perf_counter
import json,argparse
from fede_historical_tapes import PUBLIC as MANIFEST,PRIVATE as TAPES,hashfile
from fede_historical_geometry import restore,events
from fede_historical_context import queue
from fede_live_observer_store import ObserverStore
from fede_2026_bound_context_review import digest

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_live_full_session_section254_2026-12-10.json"

def build(recovery=False):
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    if digest(manifest["rows"])!=manifest["manifest_sha256"]:raise ValueError("Manifest integrity")
    cache=json.loads(TAPES.read_text(encoding="utf-8"))
    index=next(i for i,r in enumerate(manifest["rows"]) if r["day"]=="2026-09-16" and r["session"]=="NY_AM")
    t=restore(cache[index],manifest["rows"][index])
    # Nominal schema identifier, not original dated feed verification.
    cfg=dict(day=t.day,session=t.session,feed_id="offline_archive_nominal_contract_unverified",
        contract="MNQZ2026",input_kind="offline_replay")
    expected={}
    for sec,bars in ((30,t.half),(60,t.minute)):
        e=events(bars,sec)
        for x in e:
            cut=datetime.fromisoformat(x["available_at"])
            if t.start<=cut<t.end:expected.setdefault((sec,x["available_at"]),[]).append(x)
    observed={};counts=Counter();cases=Counter();elapsed=[]
    def raw(i):
        b=t.half[i];cut=b.start+timedelta(seconds=30)
        return dict(close_at=cut.isoformat(),received_at=cut.isoformat(),seconds=30,finalized=True,
            feed_id=cfg["feed_id"],contract=cfg["contract"],volume=t.volume_half[i],
            **{k+"_ticks":round(getattr(b,k)*4) for k in ("open","high","low","close")})
    def record(output):
        p=output["payload"];counts[p["phase"]]+=1
        if any(p[k] for k in ("execution_authorized","trade_signal","live_feed_connected","backtest_trade")):raise ValueError("Unexpected promotion")
        for x in p["observations"]:
            k=(x["cadence"],p["cut"])
            if k in observed or x["new_geometry"]!=expected.get(k,[]):raise ValueError("Causal geometry mismatch")
            observed[k]=x["new_geometry"]
            cases[str(x["cadence"])]+=len(x["candidate_geometry"])
    def consume(s,i):
        start=perf_counter();r=s.ingest_platform(raw(i));elapsed.append(perf_counter()-start)
        if r["status"]!="accepted":raise ValueError("Unexpected duplicate")
        record(r["output"]);return r
    recovery_result=None;recovery_seconds=None
    with TemporaryDirectory() as d:
        path=Path(d)/"observer.db"
        with ObserverStore(path,**cfg) as s:
            for i in range(330):last=consume(s,i)
            before=s.status()
        print("PERSISTED 330/420; restarting",flush=True)
        started=perf_counter()
        with ObserverStore(path,**cfg) as s:
            restart_seconds=perf_counter()-started
            if s.status()!=before or s.ingest_platform(raw(329))["output"]!=last["output"]:raise ValueError("Restart mismatch")
            resume=330
            if recovery:
                s.halt_transport("disconnected")
                now=t.half[335].start+timedelta(seconds=35)
                missing=[dict(raw(i),received_at=now.isoformat()) for i in range(330,336)]
                before_fault=s.status()
                try:s.recover(missing[:-1],now=now,evidence_ref="offline_fixture")
                except ValueError:pass
                else:raise ValueError("Incomplete backfill accepted")
                if s.status()!=before_fault:raise ValueError("Incomplete recovery changed checkpoint")
                started=perf_counter()
                recovery_result=s.recover(missing,now=now,evidence_ref="offline_fixture")
                recovery_seconds=perf_counter()-started
                for (out,) in s.db.execute("SELECT output FROM observer_events WHERE seq BETWEEN 331 AND 336 ORDER BY seq"):
                    r=json.loads(out)
                    if r["payload"]["received_at"]!=now.isoformat():raise ValueError("Recovery receipt mismatch")
                    record(r)
                resume=336
                print("RECOVERED 6 missing bars; resumed at 336/420",flush=True)
            for i in range(resume,420):last=consume(s,i)
            if s.count!=420 or last["output"]["payload"]["phase"]!="session_end":raise ValueError("Incomplete session")
            if s.check_health(now=t.end+timedelta(seconds=60),max_lag_seconds=5)!="complete":raise ValueError("Bad end status")
            final=s.status()
        if recovery:
            with ObserverStore(path,**cfg) as s:
                if s.status()!=final or s._recovery_history()!=[recovery_result]:raise ValueError("Recovery audit restart mismatch")
        if len(observed)!=270 or any(observed.get(k)!=v for k,v in expected.items()):raise ValueError("Missing output")
        print("PERSISTED 420/420; independent geometry comparison passed",flush=True)
    return dict(scope="previously exposed historical NY session, offline replay",day=t.day.isoformat(),session=t.session,
        manifest_sha256=manifest["manifest_sha256"],tape_sha256=manifest["rows"][index]["30s_ohlc_sha256"],
        nominal_contract=cfg["contract"],contract_authenticated=False,receipt_clock_simulated=True,
        accepted_bars=420,restart_after_bars=330,duplicate_replayed_exactly=True,phase_counts=dict(counts),
        cadence_outputs=len(observed),independent_full_tape_geometry_events=sum(map(len,expected.values())),
        candidate_geometry_counts=dict(cases),journal_head_sha256=final["head_sha256"],
        restart_seconds=round(restart_seconds,3),max_local_ingest_seconds=round(max(elapsed),3),
        total_local_ingest_seconds=round(sum(elapsed),3),live_latency_measured=False,live_feed_connected=False,
        demo_connected=False,source_fidelity_certified=False,execution_authorized=False,prospective_trades=0,
        recovery_tested=recovery,recovered_bars=6 if recovery else 0,
        recovery_seconds=round(recovery_seconds,3) if recovery else None,recovery_audit=recovery_result)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--recovery",action="store_true");a=p.parse_args()
    r=build(a.recovery);dest=ROOT/"reports/fede_live_recovery_section255_2026-12-10.json" if a.recovery else PUBLIC
    dest.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8");print(json.dumps(r,indent=2))
