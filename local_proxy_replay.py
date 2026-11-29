"""Local historical replay launcher for legacy A/B/C proxies. Never live."""
from datetime import datetime, date, time, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from collections import Counter
from math import isfinite
import hashlib
import json
import tempfile
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from campaign_paper import CampaignPaper, atomic
from fede_b2026_bracket_replay import readiness

ROOT = Path(__file__).resolve().parent
DAY = "2026-11-09"
SAMPLE = ROOT / "data/sample/es-nq-tick-sample-2026-11-09"
NY = ZoneInfo("America/New_York")
NS_MIN = 60_000_000_000
CONFIG = dict(point=20, fee=5, slip=.25, balance=25000, daily_loss=500, trailing_loss=1000)


def window_minutes(day):
    d = date.fromisoformat(day)
    start = int(datetime.combine(d, time(9, 30), NY).timestamp()) // 60
    end = int(datetime.combine(d, time(11, 30), NY).timestamp()) // 60
    return range(start, end)


def load_ticks(path, symbol, minutes):
    table = pq.read_table(path, columns=["ts", "price", "volume", "ask_sz", "bid_sz", "symbol"])
    if not table["ts"].type.tz:
        raise ValueError("source timestamps must be timezone aware")
    ns = pc.cast(pc.cast(table["ts"], pa.timestamp("ns", tz=table["ts"].type.tz)), pa.int64()).to_pylist()
    fields = [table[k].to_pylist() for k in ("price","volume","ask_sz","bid_sz","symbol")]
    out = []
    last = -1
    for t,p,v,a,b,s in zip(ns,*fields,strict=True):
        if t is None or t < last:
            raise ValueError("missing or unordered timestamp")
        last = t
        if s != symbol:
            raise ValueError("contract mismatch")
        if t // NS_MIN not in minutes:
            continue
        if not isfinite(p) or p <= 0 or abs(p*4-round(p*4)) > 1e-7:
            raise ValueError("invalid tick price")
        if any(type(x) is not int for x in (v,a,b)) or v <= 0 or min(a,b) < 0 or a+b != v:
            raise ValueError("invalid executed volume")
        out.append((t,float(p),v,a,b))
    validate_coverage(out, minutes)
    return out


def validate_coverage(rows, minutes):
    counts = Counter(t // NS_MIN for t,*_ in rows)
    if set(counts) != set(minutes):
        raise ValueError("incomplete or unexpected minute coverage")
    if any(rows[i][0] < rows[i-1][0] for i in range(1,len(rows))):
        raise ValueError("unordered ticks")
    return counts


def reference_bars(rows):
    result = {}
    for t,p,v,a,b in rows:
        m = t // NS_MIN
        bar = result.setdefault(m,dict(t=datetime.fromtimestamp(m*60,timezone.utc),
            o=p,h=p,l=p,c=p,v=0,d=0,pv=0.0))
        bar["h"] = max(bar["h"],p)
        bar["l"] = min(bar["l"],p)
        bar["c"] = p
        bar["v"] += v
        bar["d"] += a-b
        bar["pv"] += p*v
    return result


def run():
    minutes = window_minutes(DAY)
    sources = {s:SAMPLE/f"{s}_{DAY}_ticks.parquet" for s in ("NQZ6","ESZ6")}
    hashes = {s:hashlib.sha256(p.read_bytes()).hexdigest() for s,p in sources.items()}
    nq = load_ticks(sources["NQZ6"],"NQZ6",minutes)
    es = load_ticks(sources["ESZ6"],"ESZ6",minutes)
    for s,p in sources.items():
        if hashlib.sha256(p.read_bytes()).hexdigest() != hashes[s]:
            raise ValueError("source changed during read")
    refs = reference_bars(es)
    base = ROOT/"local_replay_runs"
    base.mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix=DAY+"_",dir=base))
    engine = CampaignPaper(folder/"virtual_books.json",DAY,**CONFIG)
    for t,p,v,a,b in nq:
        m = t//NS_MIN
        if engine.minute is not None and m != engine.minute:
            engine.submit_closed_reference(refs[engine.minute])
        engine.feed(t,p,v,a,b)
    models = engine.finish()
    if len(engine.reference)!=len(minutes)-1:
        raise ValueError("reference count mismatch")
    for book in models.values():
        for trade in book["ledger"]:
            if not ((trade["signal_minute"]+1)*NS_MIN <= trade["entry_ns"] <= trade["exit_ns"]):
                raise ValueError("noncausal execution")
    report = dict(status="historical_proxy_replay_not_live_not_holdout",
        date=DAY, window_et="09:30-11:30", instrument="NQZ6",reference="ESZ6",
        source_sha256=hashes, primary_ticks=len(nq), reference_ticks=len(es),
        closed_reference_bars=len(engine.reference), settings=CONFIG,
        models=models, fede_b2026_readiness=readiness(),
        limitations=["Previously seen session; legacy proxies only, not full author strategies.",
                     "One NQ contract equivalent per model, independent virtual books, not MNQ.",
                     "Trade-print execution approximation; no quote depth or real orders.",
                     "Hypothetical risk limits can be exceeded by gaps."])
    atomic(folder/"report.json",report)
    print(json.dumps({"status":report["status"],"date":DAY,"output":str(folder),
        "models":{k:{x:y for x,y in b.items() if x!="ledger"} for k,b in models.items()},
        "fede_b2026_readiness":report["fede_b2026_readiness"]},indent=2))
    return report


if __name__=="__main__":
    run()
