"""Chronological observed geometry inventory; not Fede opportunity adjudication."""
from collections import Counter
from datetime import date,datetime,timedelta
import json
from fede_historical_tapes import ROOT,PUBLIC as MANIFEST,PRIVATE as TAPES,KIND,Tape,hashfile,prefix
from fede_2026_frozen_synthetic_cohort import validate_tape,minute_bars
from fede_2026_synthetic_pipeline import path_digest
from fede_2026_bound_context_review import digest
from fede_2026_opportunity_ledger_review import bounds,clock
from fede_b2026_bracket_replay import Bar
from fede_2026_ifvg import detect_fvgs,detect_ifvg_events,IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026
from fede_smt_pivot_audit import _confirmed_pivots

PUBLIC=ROOT/"reports/fede_historical_geometry_section214_2026-12-10.json"
PRIVATE=ROOT/"data/derived/fede_full_session/historical_geometry_214.json"
PRICES=("open","high","low","close")

def restore(record,row):
    if set(record)!={"manifest","30s"} or record["manifest"]!=row or row["kind"]!=KIND:
        raise ValueError("Observed tape identity mismatch")
    day=date.fromisoformat(row["day"]);s,e=bounds(day,row["session"]);p=s-timedelta(minutes=120)
    if [p.isoformat(),s.isoformat(),e.isoformat()]!=[row[k] for k in ("prefix_start","start","end")]:
        raise ValueError("Tape clock mismatch")
    bars=[];vol=[]
    for a in record["30s"]:
        if len(a)!=6 or any(type(x) is not int for x in a[1:]) or min(a[1:5])<=0 or a[5]<0:
            raise ValueError("Invalid cached ticks or volume")
        bars.append(Bar(clock(datetime.fromisoformat(a[0])),*(x/4 for x in a[1:5])));vol.append(a[5])
    h=tuple(bars);m=tuple(minute_bars(h));hv=tuple(vol);mv=tuple(a+b for a,b in zip(hv[::2],hv[1::2]))
    validate_tape(h,p,e,30);validate_tape(m,p,e,60)
    if (len(h),len(m),path_digest(h),path_digest(m),digest([hv,mv]))!=tuple(row[k] for k in ("30s_bars","60s_bars","30s_ohlc_sha256","60s_ohlc_sha256","volume_sha256")):
        raise ValueError("Cached tape hash mismatch")
    t=Tape(day,row["session"],p,s,e,h,m,hv,mv)
    for key,v in row["snapshots"].items():
        x=prefix(t,datetime.fromisoformat(v["cut"]),int(key.split("_")[0]))
        if x["prefix_sha256"]!=v["prefix_sha256"] or len(x["bars"])!=v["bars"]:raise ValueError("Cached prefix mismatch")
    return t

def events(bars,seconds):
    if type(seconds) is not int or seconds not in (30,60):raise ValueError("Explicit cadence required")
    if not bars:return []
    step=timedelta(seconds=seconds);validate_tape(bars,bars[0].start,bars[-1].start+step,seconds)
    rows=[{k:getattr(b,k) for k in PRICES} for b in bars]
    out=[]
    def emit(kind,i,ref,side,**extra):
        out.append(dict(kind=kind,index=i,available_at=(bars[i].start+step).isoformat(),
            reference_index=ref,side=side,**extra))
    for g in detect_fvgs(rows):
        i=g.created_index;side=g.direction
        emit("fvg_formed",i,i,side,lower=g.lower,upper=g.upper)
        wick=next((j for j in range(i+1,len(bars)) if (bars[j].low<g.lower if side==1 else bars[j].high>g.upper)),None)
        if wick is not None:emit("ifvg_first_wick",wick,i,-side)
    for g in detect_ifvg_events(rows):
        emit("ifvg_first_strict_close",g.inverted_index,g.created_index,g.signal_direction)
    pr=[dict(t=b.start,o=b.open,h=b.high,l=b.low,c=b.close) for b in bars]
    for width in (1,2):
        lows,highs=_confirmed_pivots(pr,seconds/60,width,width)
        for side,ps in ((-1,lows),(1,highs)):
            for p in ps:
                i=p.index+width;level=p.price
                emit("pivot_confirmed",i,p.index,side,width=width,price=level)
                # Only bars strictly after the confirming bar are eligible.
                wick=next((j for j in range(i+1,len(bars)) if side*((bars[j].high if side==1 else bars[j].low)-level)>0),None)
                close=next((j for j in range(i+1,len(bars)) if side*(bars[j].close-level)>0),None)
                if wick is not None:emit("pivot_first_wick_beyond",wick,p.index,side,width=width)
                if close is not None:emit("pivot_first_close_beyond",close,p.index,side,width=width)
    return sorted(out,key=lambda r:(r["index"],r["kind"],r["reference_index"],r["side"],r.get("width",0)))

def summary(t,seconds,ev):
    s,e=t.start.isoformat(),t.end.isoformat()
    counts=Counter(r["kind"] for r in ev if s<=r["available_at"]<e)
    endcounts=Counter(r["kind"] for r in ev if r["available_at"]==e)
    wick={r["reference_index"]:r for r in ev if r["kind"]=="ifvg_first_wick"}
    strict={r["reference_index"]:r for r in ev if r["kind"]=="ifvg_first_strict_close"}
    c=Counter()
    for i,w in wick.items():
        if not s<=w["available_at"]<e:continue
        v=strict.get(i)
        if v is None or v["available_at"]>=e:c["strict_not_observed_before_end"]+=1
        elif v["index"]==w["index"]:c["same_completed_bar"]+=1
        elif v["index"]>w["index"]:c["wick_before_strict"]+=1
        else:raise ValueError("Close before wick impossible")
    return dict(events_in_window=dict(counts),events_at_exclusive_end=dict(endcounts),wick_comparison=dict(c))

def build():
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cache=json.loads(TAPES.read_text(encoding="utf-8"))
    if m["kind"]!=KIND or digest(m["rows"])!=m["manifest_sha256"] or len(cache)!=len(m["rows"]) or len(cache)!=86 or IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:
        raise ValueError("Unexpected historical manifest state")
    rows=[];private=[];totals={};checked=0
    for record,row in zip(cache,m["rows"]):
        t=restore(record,row)
        for sec,bars in ((30,t.half),(60,t.minute)):
            ev=events(bars,sec)
            # Independently recompute prefixes at three in-window cuts and end.
            for cut in (t.start,t.start+timedelta(minutes=45),t.end-timedelta(seconds=sec),t.end):
                vis=prefix(t,cut,sec)["bars"]
                if events(vis,sec)!=[r for r in ev if r["available_at"]<=cut.isoformat()]:
                    raise ValueError("Prefix event mismatch")
                checked+=1
            stats=summary(t,sec,ev)
            key=t.session+"_"+str(sec)
            group=totals.setdefault(key,{k:Counter() for k in stats})
            for k,v in stats.items():group[k].update(v)
            ident=dict(day=t.day.isoformat(),session=t.session,seconds=sec)
            rows.append({**ident,**stats,"event_sha256":digest(ev)})
            private.append({**ident,"events":ev,"kind":KIND})
    out={"manifest_sha256":m["manifest_sha256"],"parent_report_sha256":hashfile(MANIFEST),
      "windows":86,"cadence_windows":len(rows),"prefix_event_recomputations":checked,
      "pivot_widths":[1,2],"counts":{k:{a:dict(b) for a,b in v.items()} for k,v in totals.items()},
      "rows":rows,"kind":KIND,"source_selected_opportunities":0,"source_assertions_added":0,
      "execution_authorized":False,"source_fidelity_certified":False,"untouched_holdout":False,"backtest_trades":0}
    return out,private
if __name__=="__main__":
    r,p=build();PRIVATE.write_text(json.dumps(p,separators=(",",":"))+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
