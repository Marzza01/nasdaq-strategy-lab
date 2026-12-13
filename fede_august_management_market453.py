"""Join supplied August position evidence to completed minute ranges.
A range match does not authenticate a fill or intrabar order.
"""
from pathlib import Path
from datetime import datetime,timezone,timedelta
from hashlib import sha256
from fede_2026_position_management_review import review as position,utc
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_day17_19_execution_review import ticks
from fede_august_missed_opportunity451 import CAP,SHA
from fede_ifvg_version_scope import cues,window
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
from fede_m2_sequence416 import case,review as sequence
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_august_management_market_section453_2026-12-12.json"
MIN=timedelta(minutes=1)
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def source():
    raw=CAP.read_bytes()
    if sha256(raw).hexdigest()!=SHA:raise ValueError("Source identity mismatch")
    c=cues(raw)
    from unicodedata import normalize,combining
    for a,b,terms in [(1070,1120,("primer","minimo","maximo","suelo mover el break","no es mi tp")),
                      (910,940,("agregar algun contrato","stop loss","mas ajustado"))]:
        t="".join(x for x in normalize("NFD",window(c,a,b).lower()) if not combining(x))
        if not all(v in t for v in terms):raise ValueError("Source anchor missing "+str([v for v in terms if v not in t]))
    return dict(video_id="IzV6U0RjU7k",caption_sha256=SHA,spans=[[1070,1120],[910,940]],
        intermediate_management_habitual=True,optional_addition_example=True,
        exact_stop_destination=None,partial_schedule=None,reentry_after_be=None,
        source_model_certified=False,**FLAGS)
def prepare(bars,cut):
    inv=inventory(bars=bars,cut=cut,timeframes=(1,),widths=(1,))
    rows=[dict(start=clock(b["timestamp"]),**{k:ticks(b[k]) for k in ("open","high","low","close")}) for b in bars]
    for b in rows:
        if not 0<b["low"]<=min(b["open"],b["close"])<=max(b["open"],b["close"])<=b["high"]:raise ValueError("Invalid OHLC")
    return rows,inv["payload"]["prefix_sha256"]
def review(*,bars,position_request):
    q=position_request;cut=clock(q["as_of"]);r=position(**q)
    rows,h=prepare(bars,cut);side=q["side"]
    entry=utc(q["entry_fill"]["at"])
    if entry<rows[0]["start"]:raise ValueError("Entry precedes supplied market coverage")
    exits=q["exit_fills"];flat=utc(exits[-1]["at"]) if not r["reported_remaining_contracts"] else None
    ack=q["events"].get("amendment_acknowledged")
    ack_at=None if ack is None else utc(ack["at"])
    ack_known=None if ack is None else utc(ack["known_at"])
    initial=r["declared_plan"]["initial_stop_ticks"];final=r["declared_plan"]["final_target_ticks"];mid=r["declared_plan"]["intermediate_ticks"]
    claims=[("entry_fill",q["entry_fill"]),*[(f"exit_fill_{i+1}",x) for i,x in enumerate(exits)]]
    if "intermediate_touch" in q["events"]:claims.append(("intermediate_touch",q["events"]["intermediate_touch"]))
    matches=[]
    for name,e in claims:
        at=utc(e["at"]);px=ticks(e["price"])
        b=next((b for b in rows if b["start"]<=at<b["start"]+MIN),None)
        matches.append(dict(kind=name,at=at.isoformat(),bar_available_at=None if b is None else (b["start"]+MIN).isoformat(),
            observation="outside_completed_coverage" if b is None else "price_within_range" if b["low"]<=px<=b["high"] else "price_outside_range",
            actual_fill_authenticated=False))
    observations=[]
    for b in rows:
        a=b["start"];end=a+MIN
        if end<=entry or (flat is not None and a>=flat):continue
        boundary=entry>a or (flat is not None and flat<end) or (ack_at is not None and a<ack_at<end)
        # Review only complete minute intervals inside the reported position
        # and with a single declared stop. Never assign a touch to either
        # side of an intraminute amendment or a partial coverage interval.
        if boundary:
            observations.append(dict(available_at=end.isoformat(),state="boundary_minute_unresolved",
                active_stop_ticks=None,stop_contact=None,target_contact=None,intermediate_contact=None,
                ack_known_by_bar_start=None));continue
        st=initial if ack_at is None or a<ack_at else r["last_reported_stop_reference_ticks"]
        adverse=b["low"] if side==1 else b["high"];favorable=b["high"] if side==1 else b["low"]
        observations.append(dict(available_at=end.isoformat(),state="whole_minute_inside_declared_position",
            active_stop_ticks=st,stop_contact=side*(adverse-st)<=0,target_contact=side*(favorable-final)>=0,
            intermediate_contact=None if mid is None else side*(favorable-mid)>=0,
            ack_known_by_bar_start=None if ack_at is None or a<ack_at else ack_known<=a))
    out=dict(format="fede_august_management_market_context/v1",cut=cut.isoformat(),position_review_sha256=digest(r),
        prefix_sha256=h,claims=matches,observations=observations,
        both_stop_and_target_minutes=sum(x["stop_contact"] is True and x["target_contact"] is True for x in observations),
        boundary_minutes=sum(x["state"]=="boundary_minute_unresolved" for x in observations),
        claim_range_conflicts=[x["kind"] for x in matches if x["observation"]=="price_outside_range"],
        no_ohlc_fill_inference=True,reported_stop_not_broker_protection=True,
        intrabar_order_resolved=False,source_model_certified=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def historical():
    # Extend the same previously exposed original example by three minutes.
    # Reuse the exact-cut sequence for identity; no supplied broker events.
    out={}
    for sym in ("NQ","MNQ"):
        q=case(sym);r=sequence(**q);later=case(sym,170)
        rows,h=prepare(later["bars"],clock(later["cut"]))
        prefix=rows[:len(q["bars"])]
        assert prefix==prepare(q["bars"],clock(q["cut"]))[0]
        from fede_structure_liquidity_poi_tool import inventory
        inv=inventory(bars=q["bars"],cut=q["cut"],timeframes=(1,5),widths=(1,))["payload"]
        refs={x["reference_id"]:x for x in inv["liquidity"]}
        o=r["objectives"];side=q["side"]
        def hit(key):
            px=ticks(refs[o[key]]["price"])
            return next(((b["start"]+MIN).isoformat() for b in rows[len(prefix):] if side*((b["high"] if side==1 else b["low"])-px)>=0),None)
        out[sym]=dict(sequence_sha256=r["review_sha256"],extended_prefix_sha256=h,
            intermediate_first_completed_minute=hit("intermediate_reference_id"),final_first_completed_minute=hit("final_reference_id"),
            actual_entry=None,actual_stop_amendment=None,actual_exit=None,market_touch_not_fill=True)
    return out
def fixture():
    from datetime import date
    from fede_2026_opportunity_ledger_review import bounds
    a,_=bounds(date(2026,8,20),"NY_AM");cut=a+5*MIN
    def e(sec,price):return dict(at=a+timedelta(seconds=sec),known_at=a+timedelta(seconds=sec),price=price,evidence_ref="synthetic")
    def f(sec,price,n):return dict(e(sec,price),contracts=n,commission_usd="0.75")
    q=dict(as_of=cut,side=1,order=dict(type="market",requested_at=a,limit_price=None,contracts=2,evidence_ref="synthetic"),
        entry_fill=f(10,100,2),exit_fills=[f(250,100,2)],plan=dict(initial_stop=95,intermediate=104,final_target=110,known_at=a,evidence_ref="synthetic"),
        events=dict(intermediate_touch=e(75,104),move_decision=e(80,100),amendment_request=e(90,100),amendment_acknowledged=e(100,100)))
    vals=[(100,102,99,101),(101,105,94,104),(104,111,99,103),(103,108,101,105),(105,106,99,100)]
    bars=[dict(timestamp=a+i*MIN,**dict(zip(("open","high","low","close"),v))) for i,v in enumerate(vals)]
    return dict(bars=bars,position_request=q)
def build():
    return dict(section=453,source=source(),synthetic=review(**fixture()),original_example_market_only=historical(),
        no_new_backtest=True,source_model_certified=False,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("SYNTHETIC",r["synthetic"]["observations"],"HISTORICAL",r["original_example_market_only"],"SHA",digest(r),flush=True)
