"""Version-separated historical PDCC, HTF geometry and paired-market SMT review."""
from datetime import datetime,date
from fede_structure_liquidity_poi_tool import inventory,normalize_prefix,clock,MIN
from fede_block_geometry_tool import checked
from fede_2026_bound_context_review import digest
from fede_daily_bias_2025 import classify_fede_2025_daily_bias
from fede_m1_htf_source_review392 import compare
from fede_2026_asia_pm_smt_swings import scanner_bars
from fede_smt_pivot_audit import scan_aligned_segment
from fede_local_journal_store import encode

STATE={"higher_highs_lows":"bullish","lower_lows_lower_highs":"bearish",
       "lower_highs_lows":"bearish","mixed_or_equal":"mixed_or_equal","insufficient":"insufficient"}

def daily_review(daily,cut):
    if daily is None:return dict(status="daily_evidence_unavailable",source_2026_formula=None)
    if set(daily)!={"previous","current","evidence_ref"} or not isinstance(daily["evidence_ref"],str) or not daily["evidence_ref"].strip():
        raise ValueError("Explicit daily pair and provenance required")
    a,b=daily["previous"],daily["current"]
    keys={"session_date","close_at","known_at","complete","high","low","close"}
    for x in (a,b):
        if set(x)!=keys or type(x["complete"]) is not bool:raise ValueError("Invalid daily candle")
        if date.fromisoformat(x["session_date"]).isoformat()!=x["session_date"]:raise ValueError("Canonical session date required")
        if not clock(datetime.fromisoformat(x["close_at"]))<=clock(datetime.fromisoformat(x["known_at"]))<=cut:
            raise ValueError("Daily evidence unavailable at cutoff")
        from math import isfinite
        vals=[x[k] for k in ("low","close","high")]
        if any(type(v) not in (int,float) or not isfinite(v) or v<=0 for v in vals) or not vals[0]<=vals[1]<=vals[2]:
            raise ValueError("Invalid daily prices")
    if not a["session_date"]<b["session_date"] or not clock(datetime.fromisoformat(a["close_at"]))<clock(datetime.fromisoformat(b["close_at"])):
        raise ValueError("Daily pair chronology")
    result=classify_fede_2025_daily_bias(current_daily_close=b["close"],previous_day_high=a["high"],previous_day_low=a["low"],
        current_daily_complete=b["complete"],previous_day_complete=a["complete"])
    return dict(status=result["status"],declared_pair=daily,historical_pdcc=result,session_adjacency_authenticated=False,
                daily_anchor_authenticated=False,source_2026_formula=None)

def paired_prefix(nq,es,origin,cut):
    out=[]
    for rows in (nq,es):
        if rows is None:raise ValueError("Both paired prefixes required")
        start,_,data=normalize_prefix(rows,cut)
        if start!=origin:raise ValueError("SMT prefix origin mismatch")
        out.append(data)
    return out

def selected_pair_review(nq,es,origin,cut,selection):
    """Use the existing Day26 lifecycle with explicit evidence on this exact prefix.
    A declared pair is not an automatically selected or authenticated SMT.
    """
    from fede_2026_asia_pm_candidates import aggregate
    from fede_day26_smt_lifecycle_review import review as lifecycle
    from fede_day09_13_28_structural_review import TFS
    keys={"tf","side","references","pair_selection","objective","protected","comparison_objective"}
    if not isinstance(selection,dict) or set(selection)!=keys:raise ValueError("Exact selected SMT request required")
    tf=selection["tf"]
    if type(tf) is not int or tf not in TFS:raise ValueError("Unsupported selected SMT timeframe")
    n,e=paired_prefix(nq,es,origin,cut)
    if len(n)%tf:raise ValueError("Selected SMT needs a completed native cutoff")
    def evidence(r):
        if r is None:return None
        if not isinstance(r,dict) or not isinstance(r.get("available_at"),str):
            raise ValueError("Explicit ISO evidence clock required")
        return dict(r,available_at=datetime.fromisoformat(r["available_at"]))
    refs=selection["references"]
    if not isinstance(refs,dict) or set(refs)!={"NQ","ES"}:raise ValueError("Exact NQ/ES references required")
    if selection["pair_selection"] is None or any(v is None for v in refs.values()):raise ValueError("Selected pair and both references required")
    result=lifecycle(decision=cut,tf=tf,markets=("NQ","ES"),
        bars={"NQ":aggregate(n,tf),"ES":aggregate(e,tf)},
        references={k:evidence(v) for k,v in refs.items()},side=selection["side"],
        **{k:evidence(selection[k]) for k in ("pair_selection","objective","protected","comparison_objective")})
    body=dict(format="fede_selected_smt_context/v1",selection=selection,
        nq_sha256=digest(encode(n)),es_sha256=digest(encode(e)),origin=origin.isoformat(),cut=cut.isoformat(),
        aggregation_anchor="explicit_prefix_origin",historical_lifecycle=result,
        provider_authenticated=False,source_bias=None,source_pair_selected=None,source_protected_selected=None,
        source_expiry=None,source_model_certified=False,execution_authorized=False)
    return dict(body,review_sha256=digest(body))

def paired_smt(nq,es,origin,cut):
    if (nq is None)!=(es is None):raise ValueError("Both paired prefixes required; partial input is not absence")
    if nq is None:return dict(status="paired_market_data_unavailable",configurations=[],source_smt_confirmed=False)
    n,e=paired_prefix(nq,es,origin,cut)
    configs=[]
    for tf in (1,5,15):
        count=len(n)//tf*tf
        for w in (2,3,5):
            events=[]
            if count//tf>=2*w+1:
                r=scan_aligned_segment(scanner_bars(n[:count],tf),scanner_bars(e[:count],tf),tf,w,w,cut.date().isoformat())
                events=r["events"]
            if any(clock(datetime.fromisoformat(x["available_at_utc"]))>cut for x in events):raise ValueError("Future SMT event")
            events=[dict(x,event_id=digest(dict(timeframe=tf,width=w,event=encode(x)))) for x in events]
            configs.append(dict(timeframe=tf,width=w,completed_bars=count//tf,events=events,
                status="geometry_only" if count//tf>=2*w+1 else "insufficient_bars"))
    return dict(status="paired_completed_prefix_geometry",configurations=configs,
        nq_sha256=digest(encode(n)),es_sha256=digest(encode(e)),source_smt_confirmed=False,
        source_expiry=None,source_direction_mapping=None,provider_authenticated=False)

def review(*,output,bars,direction,daily=None,nq=None,es=None,selected_smt=None):
    if direction not in ("bullish","bearish"):raise ValueError("Explicit comparison direction required")
    p,origin,data=checked(output,bars);cut=clock(datetime.fromisoformat(p["cut"]))
    rows=[]
    for width in sorted({x["width"] for x in p["configurations"]}):
        states={str(x["timeframe"]):STATE[x["trend"]] for x in p["configurations"] if x["width"]==width and x["timeframe"] in (15,60,240)}
        if set(states)!={"15","60","240"}:raise ValueError("15m/1h/4h inventory required")
        rows.append(dict(width=width,comparison=compare(states,direction),geometry_not_manual_source_annotations=True))
    payload=dict(format="fede_bias_htf_smt/v1",inventory_sha256=output["payload_sha256"],cut=p["cut"],direction=direction,
        htf=rows,daily=daily_review(daily,cut),smt=paired_smt(nq,es,origin,cut),
        source_bias=None,source_hierarchy=None,source_model_eligibility=None,execution_authorized=False,htf_scope="bounded_local_prefix_not_full_history")
    if selected_smt is not None:
        payload["selected_smt"]=selected_pair_review(nq,es,origin,cut,selected_smt)
        for k in ("nq_sha256","es_sha256"):
            if payload["smt"][k]!=payload["selected_smt"][k]:raise ValueError("Selected pair prefix mismatch")
    return dict(payload=payload,payload_sha256=digest(payload))



def from_observer(*,output,prefix_rows,record_id,htf_history,daily=None,nq=None,es=None,selected_smt=None):
    """Bind the optional selected SMT lifecycle to the same observer cutoff."""
    from fede_structure_liquidity_poi_tool import from_observer as structural
    from fede_2026_model_review_contract import bound_minute_prefix,htf_context_geometry
    if htf_history is None:raise ValueError("Explicit bound HTF history required")
    inv=structural(output=output,prefix_rows=prefix_rows,record_id=record_id)
    p=output["payload"]
    o,c=next((o,c) for o in p["observations"] if o["cadence"]==60 for c in o["candidate_geometry"] if c["record_id"]==record_id)
    minute=bound_minute_prefix(p,prefix_rows,o["completed_bars"])
    bars=[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close) for b in minute]
    direction="bullish" if c["identity"]["side"]==1 else "bearish"
    result=review(output=inv,bars=bars,direction=direction,daily=daily,nq=nq,es=es,selected_smt=selected_smt)["payload"]
    h=htf_context_geometry(payload=p,minute_prefix=minute,prefix_rows=prefix_rows,history=htf_history)
    comparisons=[]
    for w in (1,2):
        for anchor in ("session18","civil00"):
            for boundary in ("within","across"):
                states={str(tf):STATE[h["variants"][f"{tf}m_w{w}_{anchor}_{boundary}"]["state"]] for tf in (15,60,240)}
                comparisons.append(dict(width=w,anchor=anchor,boundary=boundary,comparison=compare(states,direction),geometry_not_manual_source_annotations=True))
    result.update(record_id=record_id,observer_payload_sha256=output["payload_sha256"],
        htf_scope="bound_multisession_geometry",htf_expanded=comparisons,htf_history=h,
        direction_scope="observer_candidate_geometry_not_source_decision")
    return dict(payload=result,payload_sha256=digest(result))

def main():
    import argparse
    from pathlib import Path
    from fede_2026_asia_pm_candidates import load
    from fede_local_journal_store import canonical
    from fede_local_journal_backup import write_new
    from fede_local_journal_ui import strict_json
    from fede_structure_liquidity_poi_tool import MAX_MINUTES
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",type=Path,required=True);p.add_argument("--start",required=True);p.add_argument("--cut",required=True)
    p.add_argument("--direction",choices=("bullish","bearish"),required=True);p.add_argument("--daily-json",type=Path)
    p.add_argument("--selected-smt-json",type=Path);p.add_argument("--nq-csv",type=Path);p.add_argument("--es-csv",type=Path);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();start=clock(datetime.fromisoformat(a.start));cut=clock(datetime.fromisoformat(a.cut));n=(cut-start)//MIN
    if not 0<n<=MAX_MINUTES:p.error("Invalid prefix length")
    if (a.nq_csv is None)!=(a.es_csv is None):p.error("Both paired CSVs required")
    def read(path):
        if path is None:return None
        rows=load(path)
        try:return [rows[start+i*MIN] for i in range(n)]
        except KeyError:raise ValueError("Missing minute in requested prefix") from None
    daily=None
    if a.daily_json is not None:
        with a.daily_json.open("rb") as f:b=f.read(65537)
        if len(b)>65536:raise ValueError("Daily JSON too large")
        daily=strict_json(b.decode("utf-8-sig"))
    selected_smt=None
    if a.selected_smt_json is not None:
        if a.nq_csv is None:p.error("Selected SMT requires both paired CSVs")
        with a.selected_smt_json.open("rb") as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError("Selected SMT JSON too large")
        selected_smt=strict_json(raw.decode("utf-8-sig"))
        if not isinstance(selected_smt,dict):raise ValueError("Explicit selected SMT object required")
    bars=read(a.csv)
    result=review(output=inventory(bars=bars,cut=cut),bars=bars,direction=a.direction,daily=daily,nq=read(a.nq_csv),es=read(a.es_csv),selected_smt=selected_smt)
    write_new(a.output,canonical(result).encode("utf-8"))
if __name__=="__main__":main()
