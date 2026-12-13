"""Frozen shared-session tick outcome hypothesis; never a source trade or live execution."""
from fractions import Fraction
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
from fede_shared_session_economic438 import run,math_summary
from fede_october_native_data414 import TICKS,SAMPLE_SHA,TICK_COLUMNS,file_hash,buckets,coverage
from hfd_mnq_tick_intake import validate_frame
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
from fede_shared_session437 import FLAGS

SCREEN_SHA="8408071a5b16b52f9dc40efeaeb906e3a16973f341e2cd7cde19f092f2805c5d"
POLICY=dict(entry="first strictly later vendor timestamp group, adverse extreme plus one tick",
    entry_reject="invalid bracket or initial risk including exit slippage and fees above USD50; never resize",
    stop="first adverse threshold, worst of stop and adverse timestamp-group extreme, plus adverse tick",
    target="first favorable threshold, target minus adverse tick; no better-price credit",
    same_timestamp="stop first; no target credit within entry timestamp group",
    session_end="last later timestamp group before 11:00 NY, adverse extreme plus adverse tick",
    fees_usd_exact="3/2",slippage_ticks_per_side=1,contracts=1,
    scope="experimental fixed bracket; no BE/add/partial; trade prints not executable quotes",
    session_policy="first accepted simulated entry consumes one-session budget; same-cut ties abstain")
def clock(s):
    t=pd.Timestamp(s)
    if t.tzinfo is None:raise ValueError("Aware clock required")
    return t.tz_convert("UTC")
def iso(n):return pd.Timestamp(int(n),unit="ns",tz="UTC").isoformat()
def simulate(b,ts,px,end):
    if b["side"] not in (-1,1):raise ValueError("Explicit side required")
    side=b["side"];stop=b["stop"];target=b["target"]
    cut=clock(b["cut"]).value;end=clock(end).value
    if cut>=end:raise ValueError("Invalid cutoff")
    if len(ts)!=len(px) or not len(ts) or not np.issubdtype(ts.dtype,np.integer) or not np.issubdtype(px.dtype,np.integer) or np.any(ts[1:]<ts[:-1]) or np.any(px<=0):
        raise ValueError("Ordered positive trade ticks required")
    lo=int(np.searchsorted(ts,cut,side="right"));hi=int(np.searchsorted(ts,end,side="left"))
    meta=dict(model=b["model"],id=b["id"],cut=b["cut"],binding_sha256=b["binding_sha256"])
    if lo>=hi:return dict(meta,status="no_post_cut_print",entry_at=None,exit_at=None,net_usd=None)
    en=int(ts[lo]);j=min(hi,int(np.searchsorted(ts,en,side="right")));group=px[lo:j]
    adverse=lambda v:int(v.max()) if side==1 else int(v.min())
    exit_adverse=lambda v:int(v.min()) if side==1 else int(v.max())
    entry=adverse(group)+side
    risk=Fraction(side*(entry-stop)+1,2)+Fraction(3,2)
    meta.update(entry_at=iso(en),entry_risk_usd=str(risk))
    if not 0<side*(entry-stop) or not 0<side*(target-entry):
        return dict(meta,status="entry_bracket_invalid",exit_at=None,net_usd=None)
    if risk>50:return dict(meta,status="entry_risk_exceeds_budget",exit_at=None,net_usd=None)
    if side*(exit_adverse(group)-stop)<=0:
        when=en;exit_px=exit_adverse(group)-side;reason="stop_entry_group_conservative"
    else:
        later=px[j:hi];hits=np.flatnonzero((side*(later-stop)<=0)|(side*(later-target)>=0))
        if len(hits):
            k=j+int(hits[0]);when=int(ts[k]);a=int(np.searchsorted(ts,when,"left"));z=min(hi,int(np.searchsorted(ts,when,"right")))
            v=px[a:z]
            if side*(exit_adverse(v)-stop)<=0:
                exit_px=exit_adverse(v)-side;reason="stop"
            else:exit_px=target-side;reason="target"
        elif j<hi:
            when=int(ts[hi-1]);a=int(np.searchsorted(ts,when,"left"));exit_px=exit_adverse(px[a:hi])-side;reason="session_end"
        else:return dict(meta,status="accepted_no_later_exit_print",exit_at=None,net_usd=None)
    net=Fraction(side*(exit_px-entry),2)-Fraction(3,2)
    return dict(meta,status="simulated_closed",exit_at=iso(when),exit_reason=reason,net_usd=str(net),
        initial_risk_cap_not_guaranteed=True,simulated_fill_not_authenticated=True)
def one_session(results):
    from itertools import groupby
    rows=[];consumed=False;pending_until=None
    for cut,group in groupby(sorted(results,key=lambda r:(clock(r["cut"]),r["model"],r["id"])),key=lambda r:clock(r["cut"])):
        group=list(group)
        if consumed:status="session_budget_consumed"
        elif pending_until is not None and cut<=pending_until:status="prior_attempt_pending_at_cut"
        elif len(group)!=1:status="same_cut_tie_unresolved"
        else:
            r=group[0];status=r["status"]
            if status in ("simulated_closed","accepted_no_later_exit_print"):consumed=True
            elif r["entry_at"] is not None:pending_until=clock(r["entry_at"])
            rows.append(dict(model=r["model"],id=r["id"],cut=r["cut"],status=status,
                net_usd=r["net_usd"],simulated_entry_accepted=consumed));continue
        rows.extend(dict(model=r["model"],id=r["id"],cut=r["cut"],status=status,net_usd=None,simulated_entry_accepted=False) for r in group)
    return rows
def build():
    brackets=[];s=run(bracket_sink=brackets.append)
    if s["screen_sha256"]!=SCREEN_SHA:raise ValueError("Frozen screen changed")
    byid={(b["model"],b["id"],b["cut"]):b for b in brackets}
    if len(byid)!=len(brackets) or len(brackets)!=8:raise ValueError("Bracket capture mismatch")
    selected=[]
    for c in s["cases"]:
        if c["economic"] is None:continue
        b=byid[(c["model"],c["id"],c["cut"])]
        if b["binding_sha256"]!=c["binding_sha256"] or math_summary(b["entry"],b["stop"],b["target"],b["side"])!=c["economic"]:raise ValueError("Bracket identity mismatch")
        if c["economic"]["within_risk_cap"] and c["economic"]["positive_net_reward"]:selected.append(b)
    if file_hash(TICKS)!=SAMPLE_SHA:raise ValueError("Tick sample identity mismatch")
    a=clock("2026-11-09T14:30:00Z");end=clock("2026-11-09T16:00:00Z")
    f=pd.read_parquet(TICKS,columns=list(TICK_COLUMNS),filters=[("ts",">=",a),("ts","<",end)])
    validate_frame(f,expected_symbol="MNQZ6")
    if not coverage(buckets(f,30,a,end),a,end,30)["complete"]:raise ValueError("Missing session half-minute coverage")
    ts=f.ts.array.asi8;px=np.rint(f.price.to_numpy()*4).astype(np.int64)
    if np.any(px!=f.price.to_numpy()*4):raise ValueError("Off tick grid")
    independent=[simulate(b,ts,px,end) for b in selected]
    session=one_session(independent)
    def totals(rows):
        closed=[Fraction(x["net_usd"]) for x in rows if x["net_usd"] is not None]
        return dict(status_counts=dict(Counter(x["status"] for x in rows)),closed=len(closed),net_usd=str(sum(closed,Fraction(0))),
            wins=sum(x>0 for x in closed),losses=sum(x<0 for x in closed),zero=sum(x==0 for x in closed))
    out=dict(format="fede_shared_session_tick_outcome/v1",screen_sha256=SCREEN_SHA,tick_sha256=SAMPLE_SHA,
        policy=POLICY,policy_sha256=digest(POLICY),eligible_hypothetical_brackets=len(selected),
        independent=independent,one_session=session,independent_totals=totals(independent),one_session_totals=totals(session),
        no_source_selection=True,source_eligibility_unresolved=True,independent_holdout=False,
        raw_prices_published=False,provider_authenticated=False,source_model_certified=False,**FLAGS)
    return dict(out,outcome_sha256=digest(out))
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",required=True);a=p.parse_args()
    r=build();write_new(a.output,canonical(r).encode("utf-8"));print(r["independent"],r["one_session"],r["outcome_sha256"],flush=True)
