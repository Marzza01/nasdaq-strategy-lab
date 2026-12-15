"""Day24 historical news review; no 2026 policy or automatic setup selection.

All news classification, release receipts, bar receipts and selected expansion
are supplied evidence. The candle cadence is explicit, not inferred from Day24.
"""
from datetime import timedelta
from fede_2026_opportunity_ledger_review import ident
from fede_august_session_market_consistency import stamp,normalize
from fede_dossier_contract_evidence import contract_id
from fede_reference_geometry import scan_reference
from fede_local_journal_store import digest,canonical

SOURCE_ID="LjgljoWDcWc"
SOURCE_SCOPE="HISTORICAL_2025_ONLY"
EVENT_KEYS={"event_id","currency","impact","scheduled_at","schedule_known_at","schedule_evidence_ref","release"}
BAR_KEYS={"timestamp","open","high","low","close","known_at"}
SELECT_KEYS={"bar_start","selected_at","evidence_ref"}
CONTEXT_KEYS={"direction","clean_setup","before_regular_open","perfect_setup","known_at","evidence_ref"}

def shape(x,keys,label):
    if not isinstance(x,dict) or set(x)!=keys:raise ValueError("Exact "+label+" required")

def review(*,market,as_of,event,cadence_seconds,bars,selection=None,context=None):
    shape(market,{"instrument","feed_id","contract"},"market identity")
    contract_id(market["contract"],market["instrument"]);ident(market["feed_id"])
    cut=stamp(as_of)
    if type(cadence_seconds) is not int or cadence_seconds<=0 or cadence_seconds%60:
        raise ValueError("Explicit whole-minute comparison cadence required")
    step=timedelta(seconds=cadence_seconds)
    shape(event,EVENT_KEYS,"news event")
    sched_known=stamp(event["schedule_known_at"])
    if sched_known>cut:raise ValueError("News schedule not visible at cutoff")
    event_id=ident(event["event_id"]);scheduled=stamp(event["scheduled_at"])
    ident(event["schedule_evidence_ref"])
    currency=ident(event["currency"]);impact=event["impact"]
    if impact not in ("red","orange","yellow","gray","unknown"):raise ValueError("Invalid declared impact")
    in_scope=currency=="USD" and impact=="red"
    release=None
    if event["release"] is not None:
        r=event["release"];shape(r,{"at","known_at","evidence_ref"},"news release")
        known=stamp(r["known_at"])
        if known<=cut:
            at=stamp(r["at"])
            if at>known:raise ValueError("Release evidence precedes event")
            release=dict(at=at.isoformat(),known_at=known.isoformat(),evidence_ref=ident(r["evidence_ref"]))
    blockers=[]
    status=("outside_day24_red_usd_scope" if not in_scope else
        "await_declared_release" if release is None else "released_manual_context_review")
    if in_scope and release is None:blockers.append("red_usd_release_not_known")
    if not isinstance(bars,list):raise ValueError("Bar list required")
    visible=[];previous=None;previous_end=None
    for bar in bars:
        shape(bar,BAR_KEYS,"bar and receipt")
        t=stamp(bar["timestamp"]);known=stamp(bar["known_at"]);end=t+step
        if known<end:raise ValueError("Bar receipt precedes completed bar")
        if previous_end is not None and t!=previous_end:raise ValueError("Noncontiguous market prefix")
        if previous is not None and known<previous:raise ValueError("Bar receipts out of order")
        previous=known;previous_end=end
        if known<=cut:
            visible.append(dict(timestamp=t,open=bar["open"],high=bar["high"],low=bar["low"],close=bar["close"],known_at=known))
    prices=normalize(visible,visible[-1]["timestamp"]+step,step) if visible else {}
    receipts={b["timestamp"].isoformat():b["known_at"].isoformat() for b in visible}
    price_hash=digest([[t,list(v),receipts[t]] for t,v in prices.items()])
    levels=None
    if selection is not None:
        shape(selection,SELECT_KEYS,"expansion selection")
        selected=stamp(selection["selected_at"])
        if selected<=cut:
            if not in_scope or release is None:raise ValueError("Selected expansion requires known red USD release")
            start=stamp(selection["bar_start"]);end=start+step
            at=stamp(release["at"])
            if not start<=at<end:raise ValueError("Selected candle must contain the declared release")
            key=start.isoformat()
            if key not in prices or selected<max(stamp(receipts[key]),stamp(release["known_at"])):
                raise ValueError("Expansion selection precedes observable evidence")
            ref=ident(selection["evidence_ref"])
            vals=list(prices.items());i=list(prices).index(key)
            o,h,l,c=prices[key]
            if h==l:raise ValueError("Degenerate expansion candle")
            # The selection clock never backdates a declared reference. Prior
            # threshold observations remain retrospective geometry at this cut.
            rows=[dict(zip(("open","high","low","close"),v)) for _,v in vals]
            def level(direction,price):
                g=scan_reference(rows,start=i+1,lower=price,upper=price,direction=direction)
                def observation(end_index):
                    if end_index is None:return None
                    t=vals[end_index-1][0];known=stamp(receipts[t])
                    return dict(bar_start=t,bar_end=(stamp(t)+step).isoformat(),known_at=known.isoformat(),
                        known_before_selection=known<selected,available_after_selection=max(known,selected).isoformat())
                return dict(price_ticks=price,first_range_contact=observation(g["overlap"]),
                    first_reach_or_gap_through=observation(g["far"]),first_strict_penetration=observation(g["wick"]),
                    first_strict_close_beyond=observation(g["close"]))
            levels=dict(bar_start=key,bar_end=end.isoformat(),bar_known_at=receipts[key],
                selection_at=selected.isoformat(),evidence_ref=ref,
                data_high=level(1,h),data_low=level(-1,l),source_candle_selection_confirmed=False)
    if in_scope and release is not None and levels is None:blockers.append("expansion_selection_unresolved")
    ctx=None
    if context is not None:
        shape(context,CONTEXT_KEYS,"manual context")
        known=stamp(context["known_at"])
        if known<=cut:
            d=context["direction"]
            if d is not None and (type(d) is not int or d not in (-1,1)):raise ValueError("Invalid supplied direction")
            for k in ("clean_setup","before_regular_open","perfect_setup"):
                if context[k] is not None and type(context[k]) is not bool:raise ValueError("Invalid tri-state context")
            ctx=dict(direction=d,clean_setup=context["clean_setup"],before_regular_open=context["before_regular_open"],
                perfect_setup=context["perfect_setup"],known_at=known.isoformat(),evidence_ref=ident(context["evidence_ref"]))
    # Direction is a manually supplied comparison, not a bias formula.
    candidate=None
    if levels is not None and ctx is not None and ctx["direction"] in (-1,1):
        name="data_high" if ctx["direction"]==1 else "data_low"
        v=levels[name]
        candidate=dict(reference=name,price_ticks=v["price_ticks"],
            untouched_by_threshold=v["first_reach_or_gap_through"] is None,
            range_contact_reported=v["first_range_contact"] is not None,
            selection_authorized=False)
    premarket=("not_declared" if ctx is None or ctx["before_regular_open"] is None else
        "not_premarket" if ctx["before_regular_open"] is False else
        "exception_declared_not_certified" if ctx["perfect_setup"] is True and ctx["clean_setup"] is True else
        "usual_wait_or_exception_unresolved")
    result=dict(format="fede_day24_news_review/v1",source_id=SOURCE_ID,source_scope=SOURCE_SCOPE,
        market=dict(market),as_of=cut.isoformat(),event=dict(event_id=event_id,currency=currency,impact=impact,
        scheduled_at=scheduled.isoformat(),schedule_known_at=sched_known.isoformat(),schedule_evidence_ref=event["schedule_evidence_ref"],
        release=release),status=status,blockers=blockers,cadence_seconds=cadence_seconds,
        visible_bar_count=len(visible),visible_prefix_sha256=price_hash,
        coverage_end=None if not visible else (visible[-1]["timestamp"]+step).isoformat(),
        levels=levels,manual_context=ctx,directional_reference_comparison=candidate,
        premarket_context=premarket,calendar_completeness_authenticated=False,provider_authenticated=False,
        release_authenticated=False,receipt_authenticated=False,source_cadence_confirmed=False,
        threshold_contact_is_fill=False,source_target_selector_confirmed=False,automatic_entry=False,
        applies_to_2026=False,execution_authorized=False,trade_signal=False,backtest_trade=False)
    return dict(result,review_sha256=digest(result))

def main():
    import argparse
    from pathlib import Path
    from fede_local_journal_ui import strict_json
    from fede_local_journal_backup import write_new
    p=argparse.ArgumentParser(description="Historical Day24 explicit news/expansion review")
    p.add_argument("request",type=Path);p.add_argument("--output",type=Path)
    args=p.parse_args();r=review(**strict_json(args.request.read_text(encoding="utf-8-sig")))
    data=canonical(r)
    if args.output is not None:write_new(args.output,data.encode("utf-8"))
    else:print(data)

if __name__=="__main__":main()
