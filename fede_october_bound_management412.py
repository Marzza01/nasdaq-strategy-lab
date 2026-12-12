"""October event-to-geometry bridge on a declared continuous 15s tape.
Aggregated 30s/60s candles are derived, not independently authenticated.
"""
from datetime import timedelta
from pathlib import Path
import json
from fede_2026_october_profile import normalize,clock,review as ifvg_review
from fede_october_management411 import review as management_review
from fede_2026_ifvg import detect_fvgs
from fede_2026_bound_context_review import digest
from fede_local_journal_backup import write_new
from fede_local_journal_ui import strict_json

STEP=timedelta(seconds=15)

def view(tape,at,seconds):
    if type(seconds) is not int or seconds not in (15,30,60):raise ValueError("Unsupported geometry cadence")
    rows,start,cut,_,_=normalize(dict(tape,formation_bar=(clock(tape["start"])+2*STEP).isoformat()))
    if tape["cadence_seconds"]!=15 or not start<at<=cut:raise ValueError("15s tape must cover event")
    step=timedelta(seconds=seconds)
    if int(start.timestamp())%seconds:raise ValueError("Aligned aggregation origin required")
    n=(at-start)//step;factor=seconds//15;out=[]
    for i in range(n):
        b=rows[i*factor:(i+1)*factor]
        out.append(dict(timestamp=b[0]["timestamp"],open=b[0]["open"],high=max(x["high"] for x in b),
                        low=min(x["low"] for x in b),close=b[-1]["close"]))
    return out,start,step

def pivot(rows,index,width,side):
    if type(width) is not int or width not in (1,2) or type(index) is not int or not width<=index<len(rows)-width:
        raise ValueError("Unconfirmed pivot")
    field="high" if side==1 else "low";price=rows[index][field]
    if any(side*(price-rows[j][field])<=0 for j in range(index-width,index+width+1) if j!=index):
        raise ValueError("Not a strict pivot")
    return price,index+width+1

def index_at(rows,start,step,t):
    dt=clock(t);i=(dt-start)//step
    if not 0<=i<len(rows) or dt!=start+i*step:raise ValueError("Selected bar outside completed prefix")
    return i

def geometry(tape,at,side,selection):
    if not isinstance(selection,dict):raise ValueError("Explicit selection required")
    kind=selection.get("kind");sec=selection.get("cadence_seconds")
    rows,start,step=view(tape,at,sec)
    def end(i):return (start+i*step).isoformat()
    def idx(k):return index_at(rows,start,step,selection[k])
    identity=dict(instrument=tape["instrument"],feed_id=tape["feed_id"],origin=start.isoformat(),side=side,selection=selection)
    result=dict(reference_id=digest(identity),kind=kind,cadence_seconds=sec,completed_prefix_sha256=digest(rows),
                prefix_cut=end(len(rows)),derived_cadence=sec!=15,cadence_provenance="aggregated_from_declared_15s" if sec!=15 else tape["provenance"],source_selector_certified=False)
    if kind in ("ifvg","support_fvg"):
        required={"kind","cadence_seconds","formation_bar"}|({"criterion"} if kind=="ifvg" else set())
        if set(selection)!=required:raise ValueError("Gap selection shape")
        i=idx("formation_bar");g=next((g for g in detect_fvgs(rows) if g.created_index==i),None)
        if g is None:raise ValueError("Selected gap absent")
        lo,hi=int(g.lower),int(g.upper)
        if kind=="ifvg":
            if g.direction!=-side:raise ValueError("Opposite gap direction required")
            criterion=selection["criterion"]
            if criterion not in ("midpoint_close","far_close","midpoint_directional_body","far_directional_body"):raise ValueError("Explicit close comparison required")
            request=dict(instrument=tape["instrument"],feed_id=tape["feed_id"],provenance=tape["provenance"],
                cadence_seconds=sec,start=start.isoformat(),cut=end(len(rows)),formation_bar=selection["formation_bar"],
                bars=[dict(timestamp=b["timestamp"],**{k+"_ticks":b[k] for k in ("open","high","low","close")}) for b in rows])
            r=ifvg_review(request);observed=r["first_observations"][criterion]
            if observed is None:raise ValueError("Selected close not observed")
            result.update(observed_at=observed,comparison_sha256=r["review_sha256"],criterion=criterion)
        else:
            if g.direction!=side:raise ValueError("Support gap direction mismatch")
            # Explicit conservative comparator: first overlap followed by strict close beyond near edge,
            # with no far-edge wick crossing through the selected cutoff.
            near=hi if side==1 else lo;far=lo if side==1 else hi
            contact=None;reaction=None
            for j,b in enumerate(rows[i+1:],i+1):
                if side*((b["low"] if side==1 else b["high"])-far)<0:raise ValueError("Support gap crossed before cutoff")
                if contact is None and b["low"]<=hi and b["high"]>=lo:contact=j
                if contact is not None and reaction is None and side*(b["close"]-near)>0:reaction=j
            if reaction is None:raise ValueError("Support reaction not observed")
            result.update(observed_at=end(reaction+1),first_contact_at=end(contact+1),same_bar_contact_reaction=contact==reaction,
                          comparison="overlap_then_close_outside_near_edge_without_far_wick")
        result.update(lower_ticks=lo,upper_ticks=hi)
    elif kind in ("structure_close","protected_reference"):
        if set(selection)!={"kind","cadence_seconds","break_pivot_bar","protected_pivot_bar","width"}:raise ValueError("Structure selection shape")
        a,b=idx("break_pivot_bar"),idx("protected_pivot_bar")
        level,aa=pivot(rows,a,selection["width"],side)
        protected,bb=pivot(rows,b,selection["width"],-side)
        if a>=b or side*(level-protected)<=0:raise ValueError("Ordered structural references required")
        broken=None
        for j,row in enumerate(rows[b+1:],b+1):
            if side*((row["low"] if side==1 else row["high"])-protected)<0:raise ValueError("Protected reference crossed")
            if j>=max(aa,bb) and broken is None and side*(row["close"]-level)>0:broken=j
        if broken is None:raise ValueError("No close beyond confirmed structure")
        result.update(observed_at=end(broken+1),break_level_ticks=level,protected_level_ticks=protected,
                      protected_available_at=end(bb),comparison="strict_pivots_then_strict_close")
    else:raise ValueError("Unknown geometry kind")
    # Bind the reference to the exact completed prefix at its first observation,
    # independent of later extensions of the same tape.
    observed=clock(result["observed_at"])
    n=(observed-start)//step
    result["reference_id"]=digest(dict(identity=identity,observed_prefix_sha256=digest(rows[:n])))
    result["observed_prefix_sha256"]=digest(rows[:n])
    return result

def review(q):
    if set(q)!={"tape","management","initial_selection","confirmations","stops"}:raise ValueError("Exact bridge request required")
    tape=q["tape"];m=q["management"];account=management_review(m)
    if set(tape)!={"instrument","feed_id","provenance","cadence_seconds","start","cut","bars"} or tape["instrument"]!=m["instrument"] or clock(tape["cut"])!=clock(m["cut"]):
        raise ValueError("Tape and management identity mismatch")
    side=m["side"];events=m["events"];entries=[e for e in events if e["kind"]=="entry"]
    if not entries:raise ValueError("Initial entry required")
    expected={e["id"] for e in events if e["kind"]=="confirmation"}
    stops={e["id"] for e in events if e["kind"]=="stop"}
    if set(q["confirmations"])!=expected or set(q["stops"])!=stops:raise ValueError("Exact event binding coverage required")
    initial=q["initial_selection"]
    if initial.get("kind")!="ifvg" or initial.get("cadence_seconds")!=15:raise ValueError("Explicit initial 15s comparison required")
    start_event=clock(entries[0]["at"])
    first=geometry(tape,start_event,side,initial)
    if clock(first["observed_at"])>=start_event:raise ValueError("Initial entry must follow completed comparison")
    bindings={}
    for e in events:
        at=clock(e["at"])
        if e["kind"]=="confirmation":
            sel=q["confirmations"][e["id"]]
            basis=e["basis"];kind="ifvg" if basis=="30s_ifvg" else basis
            if sel.get("kind")!=kind or (basis=="30s_ifvg" and sel.get("cadence_seconds")!=30):raise ValueError("Confirmation geometry mismatch")
            z=geometry(tape,at,side,sel)
            if clock(z["observed_at"])<=start_event or z["reference_id"]!=e["reference_id"]:raise ValueError("Confirmation identity or chronology mismatch")
            bindings[e["id"]]=z
        elif e["kind"]=="stop":
            sel=q["stops"][e["id"]]
            if sel.get("kind")!="protected_reference":raise ValueError("Explicit protected reference required")
            z=geometry(tape,at,side,sel)
            if z["reference_id"]!=e["protected_reference"] or side*(e["stop_ticks"]-z["protected_level_ticks"])>=0:
                raise ValueError("Stop reference mismatch or not adverse to protected level")
            bindings[e["id"]]=z
    result=dict(format="fede_october_bound_management/v1",input_sha256=digest(q),initial=first,bindings=bindings,accounting=account,
                declared_tape_provenance=tape["provenance"],provider_authenticated=False,source_selector_certified=False,
                geometry_not_execution_evidence=True,same_bar_order_resolved=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(result,review_sha256=digest(result))

def verify(q,result):
    if review(q)!=result:raise ValueError("Bound review mismatch")
    return True

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--request",required=True);p.add_argument("--output",required=True);a=p.parse_args()
    with Path(a.request).open("rb") as f:raw=f.read(4*1024*1024+1)
    if len(raw)>4*1024*1024:raise ValueError("Request too large")
    r=review(strict_json(raw.decode("utf-8-sig")));write_new(a.output,json.dumps(r,indent=2).encode("utf-8"))
