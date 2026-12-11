"""M1 completed-minute geometry agreement, including nonidentical archive windows."""
from collections import Counter
from datetime import date,timedelta
from hashlib import sha256
import json
import pandas as pd
from fede_2026_asia_pm_candidates import ROOT,DATA
from fede_validation_coverage import PUBLIC as COVERAGE,utc_window
from fede_2026_subminute_coverage import aggregate_complete
from fede_historical_geometry import events
from fede_b2026_bracket_replay import Bar,ticks

PUBLIC=ROOT/"reports/fede_m1_archive_trigger_agreement_section299_2026-12-11.json"
FIELDS=("open","high","low","close")
KINDS=("ifvg_first_wick","ifvg_first_strict_close")
def compare(a,b,start,end):
    if len(a)!=210 or len(b)!=210 or any(x.start!=y.start for x,y in zip(a,b)):
        raise ValueError("Expected paired complete 210-minute prefixes")
    if a[0].start!=start-timedelta(minutes=120) or a[-1].start+timedelta(minutes=1)!=end:
        raise ValueError("Wrong comparison window")
    changed=[x!=y for x,y in zip(a,b)]
    ea,eb=events(a,60),events(b,60)
    def groups(es):
        gaps={e["reference_index"]:e for e in es if e["kind"]=="fvg_formed"}
        out={}
        for k in KINDS:
            out[k]={ (e["reference_index"],e["index"],e["side"]):
                (ticks(gaps[e["reference_index"]]["lower"]),ticks(gaps[e["reference_index"]]["upper"]))
                for e in es if e["kind"]==k and start.isoformat()<=e["available_at"]<end.isoformat()}
        return out
    ga,gb=groups(ea),groups(eb);r={}
    for k in KINDS:
        x,y=ga[k],gb[k];common=set(x)&set(y)
        r[k]=dict(archive_10s_count=len(x),archive_1m_count=len(y),same_formation_trigger_direction=len(common),
            same_geometry=sum(x[i]==y[i] for i in common),
            changed_gap_edges=sum(x[i]!=y[i] for i in common),
            only_10s=len(set(x)-set(y)),only_1m=len(set(y)-set(x)),
            shared_with_identical_ohlc_prefix=sum(not any(changed[:i[1]+1]) for i in common))
    return dict(ohlc_mismatch_minutes=sum(changed),by_trigger=r)

def build():
    prior=json.loads(COVERAGE.read_text(encoding="utf-8"))
    files=[ROOT/"data/mnq"/x["file"] for x in prior["sources"]]
    def h(p):return sha256(p.read_bytes()).hexdigest()
    if any(h(p)!=x["sha256"] for p,x in zip(files,prior["sources"])) or h(DATA)!=prior["baseline_sha256"]:
        raise ValueError("Archive hash changed")
    raw=pd.concat([pd.read_parquet(p) for p in files],ignore_index=True)
    agg,_=aggregate_complete(raw,60)
    one=pd.read_csv(DATA);one["ts"]=pd.to_datetime(one.timestamp,utc=True);one=one.set_index("ts")
    if one.index.duplicated().any():raise ValueError("Duplicate minute")
    rows=[];skipped=Counter()
    for item in prior["rows"]:
        if item["window"]!="ny_am_0930_1100":continue
        if not item["post_declared_roll"]:skipped["pre_roll_excluded"]+=1;continue
        p,s,e=utc_window(date.fromisoformat(item["ny_date"]),item["window"])
        want=pd.date_range(p,e,freq="min",inclusive="left")
        if not want.isin(agg.index).all() or not want.isin(one.index).all():
            skipped["incomplete_paired_prefix"]+=1;continue
        x,y=agg.loc[want],one.loc[want]
        def bars(f):
            return [Bar(t.to_pydatetime(),*(ticks(float(z[k]))/4 for k in FIELDS)) for t,z in f.iterrows()]
        r=compare(bars(x),bars(y),s.to_pydatetime(),e.to_pydatetime())
        # compare() already checks exact paired timestamps; use positional values
        # because pandas indexes can have different datetime resolutions.
        r.update(day=item["ny_date"],volume_mismatch_minutes=int((x.volume.to_numpy()!=y.volume.to_numpy()).sum()))
        rows.append(r)
    totals={}
    for scope,subset in (("all",rows),("exact_ohlc",[r for r in rows if not r["ohlc_mismatch_minutes"]]),
        ("different_ohlc",[r for r in rows if r["ohlc_mismatch_minutes"]])):
        counts={k:dict(sum((Counter(r["by_trigger"][k]) for r in subset),Counter())) for k in KINDS}
        totals[scope]=dict(windows=len(subset),ohlc_mismatch_minutes=sum(r["ohlc_mismatch_minutes"] for r in subset),by_trigger=counts)
    return dict(coverage_sha256=h(COVERAGE),sources=prior["sources"],baseline_sha256=prior["baseline_sha256"],
        rows=rows,totals=totals,excluded=dict(skipped),same_provider_independence_unverified=True,
        dated_contract_authenticated=False,previously_exposed=True,source_adjudicated=False,
        raw_prices_published=False,execution_authorized=False,trade_signals=0)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({"totals":r["totals"],"excluded":r["excluded"]},indent=2))
