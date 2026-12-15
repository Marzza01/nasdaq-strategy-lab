"""Historical confluence workspace: one received prefix, three distinct references.

Existing Day20/Day30/TFO comparators are reused. No mandatory 2026 gate,
phase classifier, vendor settings or direction is inferred.
"""
from datetime import date,datetime,time,timedelta,timezone
from fede_2026_source_schedule import NY
from fede_2026_opportunity_ledger_review import ident
from fede_august_session_market_consistency import stamp
from fede_dossier_contract_evidence import contract_id
from fede_day17_19_execution_review import ticks
from fede_structure_liquidity_poi_tool import clock
from fede_historical_quarters442 import schedule,compare as quarters
from fede_killzone_context426 import compare as killzones
from fede_historical_equilibrium427 import compare as equilibrium
from fede_local_journal_store import digest,canonical

MIN=timedelta(minutes=1)
FIELDS=("open","high","low","close")
SOURCES=["r9pRDYLd-rY","LKD0vQlI1yQ","rYrrDLdnge4"]

def shape(value,keys,label):
    if not isinstance(value,dict) or set(value)!=set(keys):raise ValueError("Exact "+label+" required")

def received(rows,cut):
    """Validate all supplied rows; reveal only completed bars received by cut."""
    if not isinstance(rows,list) or len(rows)>1500:raise ValueError("Bounded bar list required")
    visible=[];receipts={};encoded=[];prev=None
    for r in rows:
        shape(r,("timestamp","known_at",*FIELDS),"minute and receipt")
        t=clock(stamp(r["timestamp"]));known=stamp(r["known_at"])
        if prev is not None and t<=prev:raise ValueError("Ordered unique minute starts required")
        if known<t+MIN:raise ValueError("Receipt before minute completion")
        prev=t
        v=tuple(ticks(r[k]) for k in FIELDS)
        if not 0<v[2]<=min(v[0],v[3])<=max(v[0],v[3])<=v[1]:raise ValueError("Invalid OHLC")
        if known<=cut:
            visible.append(dict(timestamp=t,**{k:x/4 for k,x in zip(FIELDS,v)}))
            receipts[t]=known;encoded.append([t.isoformat(),list(v),known.isoformat()])
    return visible,receipts,digest(encoded)

def contiguous(rows,cut):
    return bool(rows) and rows[-1]["timestamp"]+MIN==cut and all(
        b["timestamp"]-a["timestamp"]==MIN for a,b in zip(rows,rows[1:]))

def opening(item,receipts,cut):
    start=stamp(item["start"] if "start" in item else item["timestamp"])
    known=receipts.get(start)
    # Distinguish nominal minute completion from supplied receipt.
    last=receipts.get(cut-MIN)
    offset=item["close_offset_ticks"]
    return dict(anchor_at=start.isoformat(),anchor_bar_known_at=None if known is None else known.isoformat(),
        last_close_known_at=None if last is None else last.isoformat(),
        comparison_known_at=None if offset is None else max(known,last).isoformat(),
        close_offset_ticks=offset,relation=None if offset is None else "above" if offset>0 else "below" if offset<0 else "equal",
        source_direction=None)

def review(*,market,day,cut,bars,windows,selection=None):
    shape(market,("instrument","contract","feed_id"),"market identity")
    contract_id(market["contract"],market["instrument"]);ident(market["feed_id"])
    if isinstance(day,str):day=date.fromisoformat(day)
    cut=clock(stamp(cut))
    if type(day) is not date or cut.astimezone(NY).date()!=day:raise ValueError("Exact NY civil date required")
    start=datetime.combine(day-timedelta(days=1),time(18),NY).astimezone(timezone.utc)
    if not isinstance(windows,dict) or set(windows)!={"Asia","London","NY_AM","NY_PM"}:raise ValueError("Four explicit killzone windows required")
    windows={k:tuple(clock(stamp(x)) for x in pair) for k,pair in windows.items()}
    # Scope bars to this theoretical day origin; no future-day receipt leakage.
    if any(stamp(r["timestamp"])<start for r in bars):raise ValueError("Bar predates theoretical day origin")
    visible,receipts,prefix_hash=received(bars,cut)
    q=None;k=None;qs="no_received_bars";ks="no_received_bars"
    anchors={}
    if visible:
        k=killzones(bars=visible,cut=cut,day=day,windows=windows)
        ks="reviewed"
        anchors["midnight_open"]=opening(k["midnight"],receipts,cut)
        try:w=schedule(day)
        except ValueError:qs="dst_transition_unsupported"
        else:
            if cut>w["NY_PM"][-1]:qs="outside_theoretical_day"
            else:
                q=quarters(bars=visible,cut=cut,day=day);qs="reviewed"
                for name,s in q["sessions"].items():
                    anchors[name+"_q2_open"]=opening(s["true_open"],receipts,cut)
    selected=None
    if selection is not None:
        shape(selection,("selected_at","evidence_ref","side","timeframe","width","low_id","high_id","poi_id"),"equilibrium selection")
        selected_at=clock(stamp(selection["selected_at"]));ident(selection["evidence_ref"])
        if not start<selected_at<=cut:raise ValueError("Equilibrium selection clock outside review")
        prior,_,prior_hash=received(bars,selected_at)
        if not contiguous(prior,selected_at):raise ValueError("Selection requires complete received prefix")
        args={k:selection[k] for k in ("side","timeframe","width","low_id","high_id","poi_id")}
        initial=equilibrium(bars=prior,cut=selected_at,**args)
        current=None
        if contiguous(visible,cut) and visible[0]["timestamp"]==prior[0]["timestamp"]:
            current=equilibrium(bars=visible,cut=cut,**args)
        selected=dict(selected_at=selected_at.isoformat(),evidence_ref=selection["evidence_ref"],
            selection_received_prefix_sha256=prior_hash,review_received_prefix_sha256=prefix_hash,
            at_selection=initial,at_review=current,current_status="reviewed" if current is not None else "received_prefix_incomplete_or_changed_origin",
            source_range_selector_confirmed=False,automatic_range_replacement=False)
    body=dict(format="fede_historical_confluence_review/v1",source_scope="HISTORICAL_2025_ONLY",
        source_ids=SOURCES,market=dict(market),day=day.isoformat(),cut=cut.isoformat(),
        received_prefix_sha256=prefix_hash,received_minute_count=len(visible),
        quarter_status=qs,killzone_status=ks,quarter_context=q,killzone_context=k,
        opening_references=anchors,equilibrium_selection=selected,
        child_geometry_times_are_nominal_bar_completion=True,receipt_clocks_are_declared=True,
        daily_bias_selected=None,phase_selected=None,combined_confluence_score=None,
        source_model_certified=False,provider_authenticated=False,receipt_authenticated=False,
        vendor_parity=False,applies_to_2026=False,execution_authorized=False,trade_signal=False)
    return dict(body,review_sha256=digest(body))

def main():
    import argparse
    from pathlib import Path
    from fede_live_observer_store import strict_json
    from fede_local_journal_backup import write_new
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("request",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args();r=review(**strict_json(a.request.read_text(encoding="utf-8-sig")))
    body=canonical(r)
    if a.output:write_new(a.output,body.encode("utf-8"))
    else:print(body)

if __name__=="__main__":main()
