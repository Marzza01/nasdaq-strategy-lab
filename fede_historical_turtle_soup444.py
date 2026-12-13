"""Historical Turtle Soup review: selected HTF liquidity, FVG reaction and optional IFVG.
Separate from the August M1/M3 rules and from any automated strategy selector.
"""
from pathlib import Path
from hashlib import sha256
from datetime import timedelta,datetime,timezone
import unicodedata
from fede_ifvg_version_scope import cues,window
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_2026_bound_context_review import digest
from fede_day17_19_execution_review import ticks
from fede_local_journal_backup import write_new
from fede_local_journal_store import canonical
ROOT=Path(__file__).resolve().parent
CAP=ROOT/"reports/_source_caption_temp/wlsa-_ef7vI.es-orig.vtt"
SHA="52d99a7d3b79bcfe2060cf645bfd2494e5dc73e9ff5582f90daf0746664cf165"
MIN=timedelta(minutes=1)
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD",s.lower()) if not unicodedata.combining(c))
def documentary():
    raw=CAP.read_bytes()
    if sha256(raw).hexdigest()!=SHA:raise ValueError("Source identity mismatch")
    c=cues(raw)
    spans=[(165,245,("una hora 4 horas o un dia","previous day low","falla en el desplazamiento","no una vela que cierre por debajo")),
           (245,330,("order block","breaker block","inverse","previous day high","swing high en 4 horas")),
           (330,410,("liquidez interna","liquidez externa","higher time frames","rompio")),
           (410,490,("equal lows","cerrado por debajo del ultimo swing low"))]
    for a,b,terms in spans:
        if not all(t in norm(window(c,a,b)) for t in terms):raise ValueError("Missing source span "+str(a))
    return dict(video_id="wlsa-_ef7vI",caption_sha256=SHA,spans=[list(x[:2]) for x in spans],
        external_liquidity_examples=["H1","H4","D1","previous_day_high_low"],
        sweep_vs_displacement_distinction=True,internal_poi_examples=["OB","breaker","FVG"],
        ifvg_alignment_preference=True,exact_confirmation_clock=None,exact_source_selectors=None,
        source_model_certified=False,mandatory_2026_gate=False,**FLAGS)
def review(*,bars,cut,side,external_id,poi_id,trigger_id=None,target_id=None):
    cut=clock(cut)
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit side required")
    inv=inventory(bars=bars,cut=cut,timeframes=(1,5,15,30,60,240),widths=(1,2))
    p=inv["payload"];origin=clock(bars[0]["timestamp"])
    # Native H1/H4 geometries depend on the supplied anchor; require hour alignment,
    # and label H4 origin rather than assuming exact exchange alignment.
    if origin.minute:raise ValueError("Hour-aligned prefix required")
    def get(rows,rid):
        f=[v for v in rows if v["reference_id"]==rid]
        if len(f)!=1:raise ValueError("Exact reference absent")
        return f[0]
    ext=get(p["liquidity"],external_id);z=get(p["poi"],poi_id)
    if ext["timeframe"] not in (60,240) or ext["side"]!=-side or z["side"]!=side:
        raise ValueError("External H1/H4 pivot and directional FVG required")
    trigger=None if trigger_id is None else get(p["poi"],trigger_id)
    if trigger is not None and trigger["side"]!=-side:raise ValueError("Opposing IFVG required")
    target=None if target_id is None else get(p["liquidity"],target_id)
    if target is not None and (target["side"]!=side or target["timeframe"] not in (60,240)):raise ValueError("Opposite external target required")
    return _project(bars=bars,cut=cut,side=side,p=p,ext=ext,z=z,trigger=trigger,target=target,
        external_id=external_id,poi_id=poi_id,trigger_id=trigger_id,target_id=target_id)

def _project(*,bars,cut,side,p,ext,z,trigger,target,external_id,poi_id,trigger_id,target_id):
    data=[dict(t=clock(b["timestamp"]),**{k:ticks(b[k]) for k in ("open","high","low","close")}) for b in bars]
    px=ticks(ext["price"]);lo,hi=ticks(z["lower"]),ticks(z["upper"])
    av=datetime.fromisoformat(ext["available_at"]);zav=datetime.fromisoformat(z["available_at"])
    def at(b):return (b["t"]+MIN).isoformat()
    def first(rs,fn):return next((at(b) for b in rs if fn(b)),None)
    after=[b for b in data if b["t"]>=av];field="low" if side==1 else "high"
    sw=next((b for b in after if side*(b[field]-px)<0),None)
    tail=[] if sw is None else [b for b in after if b["t"]>=sw["t"]]
    sweep=None if sw is None else at(sw)
    rec=first(tail,lambda b:side*(b["close"]-px)>0)
    contact=first([b for b in tail if b["t"]>=zav],lambda b:b["low"]<=hi and b["high"]>=lo)
    def rel(a,b):return "unobserved" if a is None or b is None else "before" if a<b else "after" if a>b else "same_completed_minute"
    tr=None
    if trigger is not None:
        w=trigger["first_wick_beyond_at"];c=trigger["first_minute_close_beyond_at"]
        tr=dict(reference_id=trigger_id,available_at=trigger["available_at"],wick=w,close=c,
            close_vs_sweep=rel(c,sweep),close_vs_contact=rel(c,contact),close_vs_reclaim=rel(c,rec))
    tg=None
    if target is not None:
        tp=ticks(target["price"]);f="high" if side==1 else "low"
        reach=first([b for b in data if b["t"]>=datetime.fromisoformat(target["available_at"])],lambda b:side*(b[f]-tp)>=0)
        tg=dict(reference_id=target_id,available_at=target["available_at"],ahead_at_cut=side*(tp-data[-1]["close"])>0,
            first_threshold_reach=reach,untouched_under_completed_prefix=reach is None)
    notes=[]
    if sweep is None:notes.append("external_sweep_unobserved")
    if rec is None:notes.append("strict_reclaim_unobserved")
    if ext["first_minute_close_breach_at"] is not None:notes.append("minute_displacement_observed")
    if ext["first_native_close_breach_at"] is not None:notes.append("native_displacement_observed")
    if contact is None:notes.append("poi_contact_from_sweep_unobserved")
    if z["first_minute_close_beyond_at"] is not None:notes.append("poi_far_close_observed")
    if tr is not None and tr["close_vs_contact"]!="after":notes.append("ifvg_close_not_strictly_after_contact")
    if tg is not None and (not tg["ahead_at_cut"] or not tg["untouched_under_completed_prefix"]):notes.append("target_not_untouched_ahead")
    out=dict(format="fede_historical_turtle_soup_review/v1",cut=cut.isoformat(),side=side,prefix_sha256=p["prefix_sha256"],
        external=dict(reference_id=external_id,timeframe=ext["timeframe"],available_at=ext["available_at"],first_strict_sweep=sweep,
            first_strict_reclaim=rec,sweep_vs_reclaim=rel(sweep,rec),first_minute_close_breach=ext["first_minute_close_breach_at"],
            first_native_close_breach=ext["first_native_close_breach_at"]),
        poi=dict(reference_id=poi_id,timeframe=z["timeframe"],available_at=z["available_at"],first_contact=z["first_overlap_at"],
            first_contact_at_or_after_sweep=contact,contact_vs_sweep=rel(contact,sweep),first_far_wick=z["first_wick_beyond_at"],
            first_far_close=z["first_minute_close_beyond_at"]),
        trigger=tr,target=tg,diagnostics=notes,diagnostics_not_source_vetoes=True,
        native_anchor=p["origin"],daily_external_levels_supported=False,ob_breaker_binding_supported=False,
        bias_selected=None,source_selection_certified=False,source_model_certified=False,intrabar_order_resolved=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def fixture():
    # Synthetic deterministic bars, both H1 external extremes confirmed at 03:00.
    a=datetime(2026,1,6,0,tzinfo=timezone.utc)
    b=[]
    for i in range(190):
        v=(105,110,100,105)
        if i==70:v=(105,120,90,105)
        if 160<=i<165:v=(101,102,100,101)
        if 165<=i<170:v=(103,104,103,104)
        if 170<=i<175:v=(105,107,105,106)
        if i==180:v=(100,101,89,91)
        if i==181:v=(91,94,90,92)
        if i==182:v=(92,93,91,92)
        if i==183:v=(88,89,87,88)
        if i==184:v=(91,105,91,104)
        if 185<=i<190:v=(105,110,104,106)
        b.append(dict(timestamp=a+i*MIN,**dict(zip(("open","high","low","close"),v))))
    cut=a+len(b)*MIN
    p=inventory(bars=b,cut=cut)["payload"]
    ex=next(r for r in p["liquidity"] if r["timeframe"]==60 and r["side"]==-1 and r["price"]==90)
    tg=next(r for r in p["liquidity"] if r["timeframe"]==60 and r["side"]==1 and r["price"]==120)
    z=next(r for r in p["poi"] if r["timeframe"]==5 and r["side"]==1 and r["bar_start"]==(a+170*MIN).isoformat())
    g=next(r for r in p["poi"] if r["timeframe"]==1 and r["side"]==-1 and r["bar_start"]==(a+183*MIN).isoformat())
    return dict(bars=b,cut=cut,side=1,external_id=ex["reference_id"],poi_id=z["reference_id"],trigger_id=g["reference_id"],target_id=tg["reference_id"])
def build():
    return dict(section=444,source=documentary(),synthetic_fixture=review(**fixture()),
        source_example=False,source_model_certified=False,**FLAGS)
if __name__=="__main__":
    r=build()
    write_new(ROOT/"reports/fede_historical_turtle_soup_section444_2026-12-12.json",canonical(r).encode("utf-8"))
    print("FIXTURE",r["synthetic_fixture"],"SHA",digest(r),flush=True)
