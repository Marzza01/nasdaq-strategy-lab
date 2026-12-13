"""Historical premium/discount source rule, tied to existing swing and POI inventory.
No new entry gate: source describes confluence, not a mandatory filter.
"""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction
from datetime import datetime
import unicodedata
from fede_ifvg_version_scope import cues,window
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_day17_19_execution_review import ticks
from fede_2026_bound_context_review import digest

ROOT=Path(__file__).resolve().parent
TRACKS={
 "equilibrium":("r9pRDYLd-rY","659754664472d3b84976764a10d6c563608a44874357e4b160348dfe93da8582"),
 "setup":("rg6Pk9doyAU","4c4e64d89a568092bc5f5085a4b2bb392666a063130b44b4618b16d0ad8e27ed"),
 "ideal_context":("pF3-VLd0Tgg","5c5d995d3da8d973886442a0e126e06fc278ae62dd73e7247e46ce77aa12d9f9"),
 "example":("7cpiJbg00J8","2ce16acc7204aa7409aab0fc7af4b7ef3048707a2ea4c5e2bc1e267558a8db55")}
SPANS=[
 ("equilibrium",10,100,("estructura","confluencia valiosa","no siempre es necesaria")),
 ("equilibrium",100,180,("por debajo del 50","por encima del 50","ultimo minimo","ultimo maximo")),
 ("equilibrium",260,350,("ultimo swing high","ultimo swing low","movimientos mas cortos")),
 ("setup",100,145,("entre el 65 y el 78","no utilizo mucho esas zonas","0 y el 50%")),
 ("ideal_context",510,550,("un dia y en 4 horas","zona de descuento","order block")),
 ("example",200,245,("area de descuento","15 minutos","5 minutos","confluencias"))]

def source_rule():
    tracks={}
    for k,(name,h) in TRACKS.items():
        p=next((x for x in (ROOT/"reports/_source_caption_temp").rglob(name+"*.vtt") if sha256(x.read_bytes()).hexdigest()==h),None)
        if p is None:raise ValueError("Missing exact source "+k)
        tracks[k]=cues(p.read_bytes())
    for k,a,b,terms in SPANS:
        s=''.join(x for x in unicodedata.normalize("NFD",window(tracks[k],a,b)) if not unicodedata.combining(x))
        if not all(term in s for term in terms):raise ValueError("Source anchor missing "+k)
    return dict(scope="historical_bootcamp_and_examples",tracks={k:dict(video_id=n,sha256=h) for k,(n,h) in TRACKS.items()},
        spans=[dict(track=k,start=a,end=b) for k,a,b,_ in SPANS],
        midpoint_fraction="1/2",below_midpoint="discount",above_midpoint="premium",
        buy_context="discount",sell_context="premium",structure_primary=True,mandatory=False,
        daily_h4_context_described=True,shorter_ranges_also_described=True,
        ote_approximate_discussion_not_exact_preset=True,universal_swing_selector=None,
        applies_as_mandatory_2026_rule=False,source_midpoint_concept_confirmed=True)

def compare(*,bars,cut,side,timeframe,width,low_id,high_id,poi_id):
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit direction required")
    cut=clock(cut);p=inventory(bars=bars,cut=cut,timeframes=(timeframe,),widths=(width,))["payload"]
    def get(rows,rid):
        found=[r for r in rows if r["reference_id"]==rid]
        if len(found)!=1:raise ValueError("Reference absent or ambiguous")
        return found[0]
    l,h=get(p["liquidity"],low_id),get(p["liquidity"],high_id)
    if l["side"]!=-1 or h["side"]!=1:raise ValueError("Explicit opposite swing references required")
    lo,hi=ticks(l["price"]),ticks(h["price"])
    if lo>=hi:raise ValueError("Positive range required")
    # A directional movement comparison; not an automatic selector.
    if (l["bar_start"]<h["bar_start"])!=(side==1) or l["bar_start"]==h["bar_start"]:raise ValueError("Range chronology mismatch")
    z=get(p["poi"],poi_id)
    zl,zh=ticks(z["lower"]),ticks(z["upper"]);px=ticks(bars[-1]["close"])
    mid=lo+hi
    def position(v):
        if v<lo:return "below_range"
        if v>hi:return "above_range"
        return "discount" if 2*v<mid else "premium" if 2*v>mid else "equilibrium"
    target="discount" if side==1 else "premium"
    # Require entire zone inside the range for a full confluence. Keep overlap distinct.
    zone_inside=lo<=zl<=zh<=hi
    if zone_inside and position(zl)==position(zh)==target:relation="fully_in_favorable_half"
    elif zh>=lo and zl<=hi and (2*max(zl,lo)<mid if side==1 else 2*min(zh,hi)>mid):relation="partially_in_favorable_half"
    else:relation="no_favorable_half_overlap"
    r=dict(format="fede_historical_equilibrium_context/v1",cut=cut.isoformat(),prefix_sha256=p["prefix_sha256"],
       timeframe=timeframe,width=width,side=side,low_id=low_id,high_id=high_id,poi_id=poi_id,
       available_at=max(l["available_at"],h["available_at"],z["available_at"]),
       range_width_ticks=hi-lo,current_fraction_from_low=str(Fraction(px-lo,hi-lo)),
       midpoint_offset_ticks=str(Fraction(mid,2)-px),current_region=position(px),
       favorable_half=target,current_in_favorable_half=position(px)==target,
       poi_relation=relation,poi_same_direction=z["side"]==side,
       poi_far_native_close_unobserved=z["first_native_close_beyond_at"] is None,
       source_midpoint_concept_confirmed=True,source_range_selected=None,source_poi_selected=None,
       automatic_entry_gate=False,source_model_certified=False,execution_authorized=False,
       trade_signal=False,backtest_trade=False,live_order=False)
    return dict(r,review_sha256=digest(r))
