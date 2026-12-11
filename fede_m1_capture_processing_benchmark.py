"""Bounded offline processing benchmark; not a realtime acceptance test."""
from collections import Counter
from datetime import datetime,timedelta
from pathlib import Path
from time import perf_counter
from tempfile import TemporaryDirectory
import json,platform
from fede_historical_tapes import PUBLIC as MANIFEST,PRIVATE as TAPES
from fede_historical_geometry import restore
from fede_live_observer_store import ObserverStore
from fede_ninjatrader_spool import FEED
from fede_ninjatrader_capture import review_step
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import htf_history_ranges
from fede_2026_asia_pm_candidates import DATA,load,contiguous

PUBLIC=Path(__file__).resolve().parent/"reports/fede_m1_capture_processing_section305_2026-12-11.json"

def stats(values):
    if not values:raise ValueError("No timing samples")
    values=sorted(values)
    return dict(samples=len(values),median_seconds=round((values[(len(values)-1)//2]+values[len(values)//2])/2,6),
        max_seconds=round(values[-1],6),over_30s=sum(v>=30 for v in values),over_5s=sum(v>=5 for v in values))

def select(cases):
    if not cases:raise ValueError("No M1 cases")
    # First, latest and most candidates per cut. No P&L or source-based selection.
    return sorted({cases[0][0],cases[-1][0],max(cases,key=lambda x:(x[1],x[0]))[0]})

def build(*,compact=False):
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    if digest(manifest["rows"])!=manifest["manifest_sha256"]:raise ValueError("Manifest mismatch")
    i=next(i for i,x in enumerate(manifest["rows"]) if x["day"]=="2026-09-16" and x["session"]=="NY_AM")
    t=restore(json.loads(TAPES.read_text(encoding="utf-8"))[i],manifest["rows"][i])
    cfg=dict(day=t.day,session=t.session,feed_id=FEED,contract="MNQZ2026",input_kind="offline_replay")
    cuts={};ingest=[];cases=[]
    with TemporaryDirectory() as d:
        with ObserverStore(Path(d)/"observer.db",**cfg) as s:
            for j,b in enumerate(t.half):
                row=dict(start=b.start,received_at=b.start+timedelta(seconds=30),feed_id=FEED,contract=cfg["contract"],
                    **{k+"_ticks":round(getattr(b,k)*4) for k in ("open","high","low","close")},volume=t.volume_half[j])
                start=perf_counter();result=s.ingest(row);elapsed=perf_counter()-start
                ingest.append(elapsed)
                n=sum(len(x["candidate_geometry"]) for x in result["output"]["payload"]["observations"] if x["cadence"]==60)
                if n:
                    cuts[j+1]=(result["output"],list(s.observer.rows))
                    cases.append((j+1,n))
            config=s.observer.config_sha256
    print("BENCHMARK stored 420 bars; selected cuts "+str(select(cases)),flush=True)
    data=load(DATA);results=[]
    for days in (5,20):
        history_rows=[]
        for a,b in htf_history_ranges(t.prefix_start,days):
            part=contiguous(data,a,(b-a)//timedelta(minutes=1))
            if part is None:raise ValueError("Missing history")
            history_rows.extend([[x["timestamp"].isoformat(),*[round(x[k]*4) for k in ("open","high","low","close")]] for x in part])
        hp=dict(config_sha256=config,input_kind=cfg["input_kind"],feed_id=FEED,contract=cfg["contract"],
            provenance="continuous_archive_unverified_contract",available_at=t.prefix_start.isoformat(),
            prefix_start=t.prefix_start.isoformat(),minutes=history_rows,nominal_prior_weekdays=days)
        history=dict(payload=hp,payload_sha256=digest(hp))
        for j in select(cases):
            output,prefix=cuts[j];r=dict(status="accepted",observation=output);hashes={};timings={}
            for expanded in (False,True):
                start=perf_counter()
                reviews,available=review_step(r,prefix_rows=prefix,history=history,expanded=expanded)
                reviewed=perf_counter()
                if not available or not reviews:raise ValueError("Missing fixture review")
                if expanded:
                    serial=json.dumps(dict(m1_reviews_sha256=digest(reviews),m1_reviews=reviews),allow_nan=False)
                else:
                    serial=json.dumps(dict(m1_review_candidates=len(reviews),m1_source_selected=0),allow_nan=False)
                end=perf_counter()
                key="expanded" if expanded else "summary"
                timings[key]=dict(review_seconds=round(reviewed-start,6),serialization_seconds=round(end-reviewed,6),
                    ingest_review_serialization_seconds=round(ingest[j-1]+end-start,6),serialized_bytes=len(serial.encode("utf-8")))
                hashes[key]=digest([{k:v for k,v in x.items() if k not in ("expanded_opening_trigger_context","period_trigger_context")} for x in reviews])
                if expanded and compact:
                    from fede_m1_review_output import publish
                    with TemporaryDirectory() as folder:
                        began=perf_counter()
                        meta=publish(Path(folder),reviews)
                        line=json.dumps(meta,allow_nan=False)
                        ended=perf_counter()
                        saved=json.loads((Path(folder)/meta["m1_review_file"]).read_bytes())
                        if digest(saved)!=digest(reviews) or meta["m1_reviews_sha256"]!=digest(reviews):
                            raise ValueError("Compact export changed review")
                        timings["compact"]=dict(publication_and_serialization_seconds=round(ended-began,6),
                            ingest_review_publication_seconds=round(ingest[j-1]+reviewed-start+ended-began,6),
                            serialized_bytes=len(line.encode("utf-8")),file_bytes=meta["m1_review_file_bytes"],
                            digest_verified=True)
            if hashes["summary"]!=hashes["expanded"]:raise ValueError("Projection mismatch")
            results.append(dict(cut=output["payload"]["cut"],seq=j,candidates=len(reviews),nominal_days=days,
                history_minutes=len(history_rows),timings=timings,legacy_projection_sha256=hashes["summary"]))
            print("BENCHMARK completed "+str(days)+" days, seq "+str(j),flush=True)
    return dict(scope="offline processing only; same historical session as section304",day=t.day.isoformat(),
        python=platform.python_version(),manifest_sha256=manifest["manifest_sha256"],
        durable_ingest=stats(ingest),total_candidate_cuts=len(cases),selected_sequences=select(cases),
        measurements=results,summary_processing=stats([r["timings"]["summary"]["ingest_review_serialization_seconds"] for r in results]),
        expanded_processing=stats([r["timings"]["expanded"]["ingest_review_serialization_seconds"] for r in results]),
        timing_includes_provider_io=False,timing_includes_stdout_write=False,timing_includes_poll_sleep=False,
        timing_includes_startup_or_recovery=False,full_throughput_certified=False,source_adjudicated=False,
        execution_authorized=False,live_feed_connected=False,demo_connected=False,raw_prices_published=False)

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--compact",action="store_true");a=p.parse_args()
    r=build(compact=a.compact)
    destination=PUBLIC.with_name("fede_m1_capture_compact_section306_2026-12-11.json") if a.compact else PUBLIC
    destination.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
