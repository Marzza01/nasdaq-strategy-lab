"""Expanded session-bounded HTF structural comparators; no source bias or decisions."""
from datetime import datetime, time, timedelta, timezone
from collections import Counter
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,MIN,load,contiguous,aggregate
from fede_2026_source_schedule import NY
from fede_2026_individual_adjudication_queue import PUBLIC as PARENT

PUBLIC=ROOT/"reports/fede_2026_expanded_htf_context_2026-12-10.json"
TFS=(15,60,240)

def sessions_before(day,count=5):
    days=[]; d=day
    while len(days)<count:
        d-=timedelta(days=1)
        if d.weekday()<5:days.append(d)
    return list(reversed(days))

def session_start(day):
    return datetime.combine(day-timedelta(days=1),time(18),NY).astimezone(timezone.utc)

def segments(data,cut,days=5):
    local=cut.astimezone(NY); day=local.date()
    if day.weekday()>=5:raise ValueError("Weekday NY AM cutoff required")
    parts=[]
    for d in sessions_before(day,days)+[day]:
        start=session_start(d)
        end=datetime.combine(d,time(17),NY).astimezone(timezone.utc) if d!=day else cut
        if end>cut or end<=start or (end-start)%MIN:raise ValueError("Invalid session cutoff")
        bars=contiguous(data,start,int((end-start)/MIN))
        if bars is None:raise ValueError("Incomplete session prefix: "+d.isoformat())
        parts.append(bars)
    return parts

def buckets(bars,tf,anchor):
    if not bars or tf not in TFS or anchor not in ("session18","civil00"):raise ValueError("Invalid bucket input")
    origin=bars[0]["timestamp"]
    if any(b["timestamp"]!=origin+i*MIN for i,b in enumerate(bars)):raise ValueError("Noncontiguous segment")
    local=origin.astimezone(NY)
    offset=0 if anchor=="session18" else (-(local.hour*60+local.minute))%tf
    n=(len(bars)-offset)//tf*tf
    return aggregate(bars[offset:offset+n],tf) if n>0 else []

def summarize(parts,tf,width,anchor,cut):
    refs=[]; count=0
    for part in parts:
        bars=buckets(part,tf,anchor);count+=len(bars)
        for i in range(width,len(bars)-width):
            neighbors=bars[i-width:i]+bars[i+1:i+width+1]
            for side,field in ((1,"high"),(-1,"low")):
                px=bars[i][field]
                if all(side*(px-b[field])>0 for b in neighbors):
                    available=bars[i+width]["timestamp"]+tf*MIN
                    if available>cut:raise ValueError("Future pivot")
                    refs.append((side,px,bars[i]["timestamp"],available))
    refs.sort(key=lambda r:r[2])
    highs=[r for r in refs if r[0]==1];lows=[r for r in refs if r[0]==-1]
    state="insufficient"
    if len(highs)>=2 and len(lows)>=2:
        dh=highs[-1][1]-highs[-2][1];dl=lows[-1][1]-lows[-2][1]
        state="higher_highs_lows" if dh>0 and dl>0 else "lower_highs_lows" if dh<0 and dl<0 else "mixed_or_equal"
    return {"state":state,"completed_buckets":count,"confirmed_highs":len(highs),"confirmed_lows":len(lows),
        "latest_high_pair_available":[r[3].isoformat() for r in highs[-2:]],
        "latest_low_pair_available":[r[3].isoformat() for r in lows[-2:]],
        "latest_high_pair_origins":[r[2].isoformat() for r in highs[-2:]],
        "latest_low_pair_origins":[r[2].isoformat() for r in lows[-2:]],
        "pivots_never_cross_session_boundary":True}

def build():
    raw=PARENT.read_bytes();parent=json.loads(raw.decode("utf-8-sig"))
    if parent["source_id"]!="IzV6U0RjU7k" or parent["source_assertions_added"] or parent["execution_authorized"]:raise ValueError("Unresolved parent required")
    rows=[];cache={};sensitivity=[]
    for sym in ("NQ","MNQ"):
        p=DATA.with_name(sym+"_1m_sample.csv")
        if sha256(p.read_bytes()).hexdigest()!=parent["input_hashes"][sym]:raise ValueError("Input hash mismatch")
        data=load(p)
        for day in (17,19,20):
            cut=datetime(2026,8,day,9,33,tzinfo=NY)
            parts=segments(data,cut,20)
            sensitivity.append({"instrument":sym,"cut":cut.isoformat(),"prior_complete_sessions":20,
                "variants":{f"w{w}_{a}":summarize(parts,240,w,a,cut) for w in (1,2) for a in ("session18","civil00")},
                "fixed_clock_sensitivity_not_case_decision":True})
        for r in parent["records"]:
            if r["instrument"]!=sym:continue
            if r["selected_source_model"] is not None or r["source_coverage_certified"]:raise ValueError("Unexpected source promotion")
            cut=datetime.fromisoformat(r["observed_at"]);key=(sym,cut)
            if key not in cache:
                parts=segments(data,cut)
                cache[key]={"prior_complete_sessions":len(parts)-1,"observed_minutes":sum(map(len,parts)),
                    "first_minute":parts[0][0]["timestamp"].isoformat(),"cut":cut.isoformat(),
                    "variants":{f"{tf}m_w{w}_{a}":summarize(parts,tf,w,a,cut) for tf in TFS for w in (1,2) for a in ("session18","civil00")}}
            x=cache[key];v=x["variants"];states=[v[f"240m_w{w}_{a}"]["state"] for w in (1,2) for a in ("session18","civil00")]
            rows.append({"id":r["id"],"instrument":sym,"direction":r["direction"],"observed_at":r["observed_at"],
                "bounded_prior_state":r["local_descriptors"]["bounded_htf_pivot_state"],**x,
                "four_hour_all_variants_sufficient":all(s!="insufficient" for s in states),
                "four_hour_all_variants_same_state":len(set(states))==1 and states[0]!="insufficient",
                "source_htf_bias":None,"source_alignment":None,"execution_authorized":False})
    if len(rows)!=len(parent["records"]) or len({r["id"] for r in rows})!=len(rows):raise ValueError("Record identity mismatch")
    return {"source_id":"IzV6U0RjU7k","parent_sha256":sha256(raw).hexdigest(),"input_hashes":parent["input_hashes"],
        "records":rows,"fixed_clock_20_session_sensitivity":sensitivity,"unique_instrument_cutoffs":len(cache),"source_assertions_added":0,"execution_authorized":False,"signals":0,"backtest_trades":0,
        "scope":"Five prior complete weekday 18:00-17:00 NY sessions plus current prefix; no holiday calendar certification; full buckets only, independent within-session pivots, no stitching across breaks. Compare last two confirmed highs/lows across sessions. Anchors/widths are engineering variants, not source chart settings."}
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
