"""Versioned Turtle Soup review with declared completed daily references and block geometry.
No source selector or native daily session reconstruction is inferred.
"""
from datetime import date,datetime
from pathlib import Path
from fede_historical_turtle_soup444 import documentary,fixture,_project,FLAGS,MIN
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_block_geometry_tool import block,lifecycle
from fede_day17_19_execution_review import ticks
from fede_2026_bound_context_review import digest
from fede_local_journal_store import canonical
from fede_local_journal_backup import write_new

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_historical_turtle_soup_section445_2026-12-12.json"
def daily_levels(daily,bars,cut):
    """Latest declared daily close must coincide with minute origin: no hidden interval.
    D1 pivot comparator is middle of three explicitly supplied completed sessions.
    """
    origin=clock(bars[0]["timestamp"])
    if not isinstance(daily,dict) or set(daily)!={"candles","evidence_ref"} or not isinstance(daily["evidence_ref"],str) or not daily["evidence_ref"].strip():
        raise ValueError("Explicit daily provenance required")
    candles=daily["candles"]
    if not isinstance(candles,list) or len(candles) not in (1,3):raise ValueError("One or three completed daily candles required")
    prev=None
    for c in candles:
        if set(c)!={"session_date","open_at","close_at","known_at","complete","open","high","low","close"} or c["complete"] is not True:raise ValueError("Completed declared daily candle required")
        day=date.fromisoformat(c["session_date"])
        if day.isoformat()!=c["session_date"]:raise ValueError("Canonical session date required")
        a,b,k=[clock(datetime.fromisoformat(c[f])) for f in ("open_at","close_at","known_at")]
        if not a<b<=k<=origin:raise ValueError("Daily evidence not known at minute origin")
        if prev is not None and (day<=prev[0] or a<prev[1]):raise ValueError("Daily chronology mismatch")
        prev=(day,b)
        o,h,l,cl=[ticks(c[f]) for f in ("open","high","low","close")]
        if not 0<l<=min(o,cl)<=max(o,cl)<=h:raise ValueError("Invalid daily OHLC")
    if prev[1]!=origin:raise ValueError("Daily close must equal minute prefix origin")
    refs=[]
    def add(c,kind,side):
        px=c["high" if side==1 else "low"]
        ident=dict(kind=kind,side=side,price=px,session_date=c["session_date"],daily_declaration_sha256=digest(daily),
            available_at=origin.isoformat(),timeframe=1440)
        r=dict(ident,reference_id=digest(ident))
        r["first_minute_close_breach_at"]=next(((clock(b["timestamp"])+MIN).isoformat() for b in bars if side*(ticks(b["close"])-ticks(px))>0),None)
        r["first_native_close_breach_at"]=None
        refs.append(r)
    for side in (-1,1):
        add(candles[-1],"previous_day_low" if side==-1 else "previous_day_high",side)
        if len(candles)==3:
            field="high" if side==1 else "low";a,b,c=[ticks(x[field]) for x in candles]
            if side*(b-a)>0 and side*(b-c)>0:add(candles[1],"declared_D1_width1_pivot",side)
    return refs
def review(*,bars,cut,side,external_id,poi,trigger_id=None,target_id=None,daily=None):
    cut=clock(cut);origin=clock(bars[0]["timestamp"])
    if type(side) is not int or side not in (-1,1) or origin.minute:raise ValueError("Explicit side and hour-aligned origin required")
    inv=inventory(bars=bars,cut=cut);p=inv["payload"]
    d=[] if daily is None else daily_levels(daily,bars,cut)
    levels=[r for r in p["liquidity"] if r["timeframe"] in (60,240)]+d
    def get(rows,rid):
        matches=[r for r in rows if r["reference_id"]==rid]
        if len(matches)!=1:raise ValueError("Exact reference absent")
        return matches[0]
    ext=get(levels,external_id)
    target=None if target_id is None else get(levels,target_id)
    if ext["side"]!=-side or (target is not None and target["side"]!=side):raise ValueError("External side mismatch")
    if not isinstance(poi,dict):raise ValueError("Explicit POI selection required")
    kind=poi.get("kind")
    block_binding=None
    if kind=="fvg" and set(poi)=={"kind","reference_id"}:
        z=get(p["poi"],poi["reference_id"])
    elif kind in ("block_geometry","breaker_geometry") and set(poi)=={"kind","pivot_id","reference_id"}:
        result=block(output=inv,bars=bars,pivot_id=poi["pivot_id"])
        original=get(result["zones"],poi["reference_id"])
        z=dict(original)
        block_binding=dict(pivot_id=poi["pivot_id"],original_reference_id=original["reference_id"],
            variant=original["variant"],original_available_at=original["available_at"],
            original_native_invalidation=original["first_native_close_beyond_at"],
            original_later_overlap=original["first_overlap_after_native_close_at"],source_label_certified=False)
        if kind=="breaker_geometry":
            cross=original["first_native_close_beyond_at"]
            if cross is None:raise ValueError("Completed native invalidation required before breaker geometry")
            z["side"]=-original["side"];z["available_at"]=cross
            ident=dict(kind=kind,original_reference_id=original["reference_id"],available_at=cross,side=z["side"])
            z["reference_id"]=digest(ident)
            start=(datetime.fromisoformat(cross)-origin)//MIN
            data=[dict(timestamp=clock(b["timestamp"]),**{k:float(b[k]) for k in ("open","high","low","close")}) for b in bars]
            z.update(lifecycle(data,origin,start,z["timeframe"],z["side"],z["lower"],z["upper"]))
    else:raise ValueError("Explicit FVG or block variant required")
    if z["side"]!=side:raise ValueError("POI direction mismatch")
    trigger=None if trigger_id is None else get(p["poi"],trigger_id)
    if trigger is not None and trigger["side"]!=-side:raise ValueError("Opposing IFVG required")
    out=_project(bars=bars,cut=cut,side=side,p=p,ext=ext,z=z,trigger=trigger,target=target,
        external_id=external_id,poi_id=z["reference_id"],trigger_id=trigger_id,target_id=target_id)
    del out["review_sha256"]
    out.update(format="fede_historical_turtle_soup_review/v2",daily_external_levels_supported=True,
        ob_breaker_binding_supported=True,daily_declaration_sha256=None if daily is None else digest(daily),
        daily_session_adjacency_authenticated=False,daily_native_close_evaluated=False,
        daily_reference_availability="declared completed candles at exact minute origin",
        block_binding=block_binding,poi_kind=kind,source_selection_certified=False)
    out["external"]["kind"]=ext["kind"]
    if target is not None:out["target"]["kind"]=target["kind"]
    if ext["timeframe"]==1440:out["external"]["native_close_status"]="not_evaluated_from_minute_prefix"
    if kind=="breaker_geometry" and z["first_overlap_at"] is None:out["diagnostics"].append("breaker_later_overlap_unobserved")
    return dict(out,review_sha256=digest(out))
def daily_fixture(q):
    from datetime import timedelta
    a=q["bars"][0]["timestamp"];days=[]
    for i,(lo,hi) in enumerate(((95,115),(85,125),(90,120))):
        b=a-timedelta(days=2-i);start=b-timedelta(days=1)
        days.append(dict(session_date=start.date().isoformat(),open_at=start.isoformat(),close_at=b.isoformat(),
            known_at=b.isoformat(),complete=True,open=105,high=hi,low=lo,close=105))
    return dict(candles=days,evidence_ref="synthetic declared sessions")
def fixture_requests():
    q=fixture();bars=q["bars"];cut=q["cut"];d=daily_fixture(q)
    refs=daily_levels(d,bars,cut);ex=next(r for r in refs if r["kind"]=="previous_day_low");tg=next(r for r in refs if r["kind"]=="previous_day_high")
    a=dict(bars=bars,cut=cut,side=1,external_id=ex["reference_id"],target_id=tg["reference_id"],
        daily=d,poi=dict(kind="fvg",reference_id=q["poi_id"]),trigger_id=q["trigger_id"])
    # Extend existing synthetic fixture with an explicit post-invalidation overlap.
    bars=[dict(b) for b in bars];bars[185].update(low=88)
    inv=inventory(bars=bars,cut=cut);p=inv["payload"]
    z=next(( (r,v) for r in p["liquidity"] if r["timeframe"]==1 and r["side"]==-1 and r["width"]==1
        for v in block(output=inv,bars=bars,pivot_id=r["reference_id"])["zones"] if v["variant"]=="last_full" and v["first_native_close_beyond_at"] is not None),None)
    if z is None:raise ValueError("Synthetic breaker fixture absent")
    r,v=z
    b=dict(a,bars=bars,poi=dict(kind="breaker_geometry",pivot_id=r["reference_id"],reference_id=v["reference_id"]))
    c=dict(b,side=-1,external_id=tg["reference_id"],target_id=ex["reference_id"],trigger_id=None,poi=dict(b["poi"],kind="block_geometry"))
    return a,b,c
def build():
    a,b,c=fixture_requests()
    return dict(section=445,source=documentary(),synthetic_daily_fvg=review(**a),
        synthetic_breaker=review(**b),synthetic_block=review(**c),source_example=False,
        source_model_certified=False,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("REVIEWS",[(k,r[k]["external"],r[k]["poi_kind"],r[k]["diagnostics"],r[k]["poi"]["first_contact"]) for k in ("synthetic_daily_fvg","synthetic_breaker","synthetic_block")],"SHA",digest(r),flush=True)
