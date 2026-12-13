"""October management reference freshness, explicit opt-in revision.
Do not mutate v1 replay identities or infer source invalidation rules.
"""
from pathlib import Path
from hashlib import sha256
from datetime import timedelta
from fede_october_bound_management412 import review as bound,view
from fede_2026_october_profile import clock
from fede_ifvg_version_scope import cues,window
from fede_2026_october_source_review409 import norm
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_october_reference_freshness_section456_2026-12-12.json"
CAP=ROOT/"reports/_source_caption_temp/section409/f95Gt3-iIvo.es-orig.vtt"
SHA="01e1286eca07f7b53c737837e0cd682ca62b06795ad68cca7bde55eb86c14a2c"
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def documentary():
    raw=CAP.read_bytes()
    if sha256(raw).hexdigest()!=SHA:raise ValueError("Source identity mismatch")
    c=cues(raw)
    spans=[(301,325,("sirve como soporte","agrego dos contratos","entrada se promedia")),
        (998,1070,("minimos de reaccion","vela que rompe","quiebre estructura","cierre por encima")),
        (1070,1150,("minimo protegido","quiebre de estructura","entrada siempre se va a ir promediando"))]
    for a,b,terms in spans:
        if not all(t in norm(window(c,a,b)) for t in terms):raise ValueError("Source anchor missing "+str(a))
    return dict(video_id="f95Gt3-iIvo",caption_sha256=SHA,spans=[list(x[:2]) for x in spans],
        reaction_and_structure_management_described=True,reference_freshness_exact_rule=None,
        symmetric_source_rule_confirmed=False,cisd_equivalence_confirmed=False,
        source_model_certified=False,**FLAGS)
def inspect(tape,at,side,z,known_at):
    observed=clock(z["observed_at"]);known=clock(known_at)
    if not observed<=known<=at:raise ValueError("Reference knowledge chronology")
    if z["kind"] in ("structure_close","protected_reference"):
        level=z["protected_level_ticks"];kind="protected_pivot"
    else:
        level=z["lower_ticks"] if side==1 else z["upper_ticks"]
        kind="adverse_gap_edge"
    def scan(sec):
        rows,start,step=view(tape,at,sec)
        strict=[];equal=[];close=[];boundary=[]
        for i,b in enumerate(rows):
            a=start+i*step;end=a+step
            if a<observed:continue
            dist=side*((b["low"] if side==1 else b["high"])-level)
            if dist<0:
                strict.append(end.isoformat())
                if a<known<end:boundary.append(end.isoformat())
            if dist==0:equal.append(end.isoformat())
            if side*(b["close"]-level)<0:close.append(end.isoformat())
        return dict(cadence_seconds=sec,first_strict_wick=strict[0] if strict else None,
            first_equal_touch=equal[0] if equal else None,first_strict_close=close[0] if close else None,
            wick_crossing_in_knowledge_boundary=boundary,completed_through=(start+len(rows)*step).isoformat(),
            partial_bucket_excluded=(at-start)%step!=timedelta(0))
    n=scan(z["cadence_seconds"]);base=scan(15)
    return dict(reference_id=z["reference_id"],kind=kind,reference_ticks=level,observed_at=observed.isoformat(),
        known_at=known.isoformat(),use_at=at.isoformat(),native=n,base_15s=base,
        crossing_observed=base["first_strict_wick"] is not None,
        source_invalidation_certified=False,intrabar_order_resolved=False)
def review(q):
    parent=bound(q);t=q["tape"];m=q["management"];side=m["side"];conf={};active=None;rows=[]
    for e in m["events"]:
        at=clock(e["at"]);kind=e["kind"];eid=e["id"]
        if kind=="confirmation":conf[eid]=e
        if kind=="stop" or (kind=="entry" and e["confirmation_id"] is not None):
            c=conf[e["confirmation_id"]]
            v=inspect(t,at,side,parent["bindings"][c["id"]],c["known_at"])
            protection=None if active is None else inspect(t,at,side,parent["bindings"][active["id"]],active["known_at"])
            notes=[]
            if v["crossing_observed"]:notes.append("confirmation_reference_crossed_before_use")
            if protection is not None and protection["crossing_observed"]:notes.append("previous_stop_reference_crossed_before_use")
            rows.append(dict(event_id=eid,kind=kind,confirmation=v,previous_stop_reference=protection,
                diagnostics=notes,comparison_clear=not notes))
        if kind=="stop":active=e
    out=dict(format="fede_october_reference_freshness/v1",parent_review_sha256=parent["review_sha256"],
        reviews=rows,crossing_diagnostics=sum(len(x["diagnostics"]) for x in rows),
        diagnostics_not_source_vetoes=True,old_policy_unchanged=True,
        source_model_certified=False,broker_protection_authenticated=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def fixture(stale=False):
    # Existing deterministic synthetic tape, kept independent of test imports.
    from datetime import datetime,timezone
    from fede_october_bound_management412 import geometry
    start=datetime(2026,10,9,13,30,tzinfo=timezone.utc)
    def stamp(i):return (start+timedelta(seconds=i)).isoformat()
    data=[(125,130,120,125),(125,128,120,122),(100,105,98,100),(100,119,99,116),
        (116,118,110,115),(115,117,110,112),(112,113,100,101),(101,103,95,96),
        (96,99,90,95),(95,99,91,97),(97,114,95,113),(113,116,110,115),
        (115,119,111,118),(118,121,115,120),(120,123,117,122),(122,125,119,124)]
    if stale:data[13]=(118,121,98,98)
    t=dict(instrument="MNQ",feed_id="synthetic",provenance="synthetic_test",cadence_seconds=15,start=stamp(0),cut=stamp(240),
        bars=[dict(timestamp=stamp(i*15),open_ticks=o,high_ticks=h,low_ticks=l,close_ticks=c) for i,(o,h,l,c) in enumerate(data)])
    initial=dict(kind="ifvg",cadence_seconds=15,formation_bar=stamp(30),criterion="midpoint_close")
    c=dict(kind="ifvg",cadence_seconds=30,formation_bar=stamp(120),criterion="far_close")
    z=geometry(t,start+timedelta(seconds=181),1,c)
    def event(i,kind,**extra):return dict(id=str(i),kind=kind,at=stamp(i),known_at=stamp(i),evidence_ref="synthetic",**extra)
    m=dict(instrument="MNQ",side=1,cut=t["cut"],plan=dict(known_at=stamp(0),evidence_ref="synthetic",initial_stop_ticks=80,
        trade_budget_usd=100,daily_budget_usd=200,prior_daily_loss_usd=0,exit_fee_per_contract_usd=1,slippage_ticks=1),
        events=[event(61,"entry",price_ticks=116,contracts=1,fee_usd=1,confirmation_id=None),
        event(181,"confirmation",basis="30s_ifvg",reference_id=z["reference_id"]),
        event(211,"entry",price_ticks=120,contracts=1,fee_usd=1,confirmation_id="181")])
    return dict(tape=t,management=m,initial_selection=initial,confirmations={"181":c},stops={})
def build():
    return dict(section=456,source=documentary(),synthetic_intact=review(fixture()),synthetic_crossed=review(fixture(True)),
        source_example=False,no_new_backtest=True,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("RESULT",r["synthetic_intact"]["reviews"],r["synthetic_crossed"]["reviews"],"SHA",digest(r),flush=True)
