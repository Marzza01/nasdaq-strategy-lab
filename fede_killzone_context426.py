"""Historical TFO context comparator, independent of vendor script and August rules."""
from datetime import datetime,date,time,timedelta,timezone
from pathlib import Path
from hashlib import sha256
import json,unicodedata
from fede_2026_source_schedule import NY
from fede_structure_liquidity_poi_tool import clock
from fede_day17_19_execution_review import ticks
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_october_native_data414 import MONTHS,PUBLIC as COVERAGE,file_hash
from fede_2026_subminute_coverage import aggregate_complete
from fede_local_journal_backup import write_new

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_killzone_context_section426_2026-12-12.json"
SHA="95d2690118fe0ac12c1124fb1c426339734ce37cfdeb04c113eff73e257e0c07"
MIN=timedelta(minutes=1)
NAMES=("Asia","London","NY_AM","NY_PM")

def documentary():
    p=next((p for p in (ROOT/"reports/_source_caption_temp").rglob("rYrrDLdnge4*.vtt") if sha256(p.read_bytes()).hexdigest()==SHA),None)
    if p is None:raise ValueError("Historical track missing")
    c=cues(p.read_bytes())
    def norm(s):return ''.join(x for x in unicodedata.normalize("NFD",s) if not unicodedata.combining(x))
    spans=[(115,130,("pivots de tfo","trade forop")),(142,148,("no utilizo",)),
           (169,188,("30 minutos","sesiones")),(316,350,("maximo de asia","minimo de asia","minimo de londres","display text","true day open")),
           (360,395,("desde las 00","new york midnight open","ventas","compras","direccion del dia"))]
    for a,b,terms in spans:
        if not all(t in norm(window(c,a,b)) for t in terms):raise ValueError("Source anchor missing")
    return dict(video_id="rYrrDLdnge4",publication_date="2025-06-22",caption_sha256=SHA,
        spans=[list(x[:2]) for x in spans],indicator="ICT Killzones + Pivots [TFO]",author="tradeforopp",
        display=dict(text_color="black",boxes=False,display_text=False,day_labels=False,daily_separator_used=False,
            true_day_open=True,asia_high=True,asia_low=None,london_high=True,london_low_relevant=True,
            exact_london_low_toggle=None,session_segmentation_example_minutes=30),
        relevant_levels=["Asia high","Asia low","London high","London low"],
        midnight=dict(ny_clock="00:00",above="potential_sell_context",below="potential_buy_context",
            daily_direction_determined=False),exact_session_settings=None,exact_pivot_lifecycle=None,
        current_2026_usage_confirmed=False,audio_chart_verified=False,source_profile_certified=False)

def minute_range(a,b):
    return (a+i*MIN for i in range((b-a)//MIN))
def compare(*,bars,cut,day,windows):
    cut=clock(cut)
    if type(day) is not date or cut.astimezone(NY).date()!=day:raise ValueError("Exact NY civil date required")
    if set(windows)!=set(NAMES):raise ValueError("Explicit four session intervals required")
    if not 1<=len(bars)<=3000:raise ValueError("Bounded closed bars required")
    rows={}
    previous=None
    for r in bars:
        t=clock(r["timestamp"])
        if previous is not None and t<=previous or t+MIN>cut:raise ValueError("Ordered unique completed bars required")
        o,h,l,c=(ticks(r[k]) for k in ("open","high","low","close"))
        if not 0<l<=min(o,c)<=max(o,c)<=h:raise ValueError("Invalid OHLC")
        rows[t]=(o,h,l,c);previous=t
    current=rows.get(cut-MIN);entry=None if current is None else current[3]
    mid=datetime.combine(day,time(0),NY).astimezone(timezone.utc)
    m=rows.get(mid)
    delta=None if m is None or entry is None else entry-m[0]
    midnight=dict(timestamp=mid.isoformat(),available_at=(mid+MIN).isoformat() if m is not None else None,
       status="observed_completed_midnight_bar" if m is not None else "exact_midnight_bar_unavailable",
       close_offset_ticks=delta,relation=None if delta is None else "above" if delta>0 else "below" if delta<0 else "equal",
       historical_context=None if delta is None or delta==0 else "potential_sell_context" if delta>0 else "potential_buy_context",
       daily_direction=None,no_nearest_bar_substitution=True)
    result={}
    last_end=None
    for name in NAMES:
        a,b=map(clock,windows[name])
        if not a<b or b-a>timedelta(hours=24) or (last_end is not None and a<last_end):
            raise ValueError("Ordered nonoverlapping explicit windows required")
        if a.astimezone(NY).date() not in (day-timedelta(days=1),day) or b.astimezone(NY).date() not in (day,day-timedelta(days=1)):
            raise ValueError("Window outside declared civil-day context")
        last_end=b
        elapsed=max(0,(min(cut,b)-a)//MIN)
        expected=list(minute_range(a,min(cut,b))) if cut>a else []
        present=[rows[t] for t in expected if t in rows]
        s=dict(start=a.isoformat(),end=b.isoformat(),elapsed_minutes=elapsed,observed_minutes=len(present),
            missing_minutes=elapsed-len(present),state="not_started" if cut<=a else "incomplete_coverage" if len(present)!=elapsed else "forming" if cut<b else "complete",
            high=None,low=None)
        if s["state"] in ("forming","complete"):
            hi=max(r[1] for r in present);lo=min(r[2] for r in present)
            for k,px,side in (("high",hi,1),("low",lo,-1)):
                obs=dict(equal=None,touch_or_cross=None,strict_wick=None,strict_close=None)
                after=list(minute_range(b,cut)) if cut>=b else []
                missing=sum(t not in rows for t in after)
                # Observations survive missing later bars but cannot claim exact first crossing through gaps.
                prefix=True
                for t in after:
                    if t not in rows:prefix=False;continue
                    r=rows[t];w=side*(r[1 if side==1 else 2]-px);c=side*(r[3]-px)
                    for label,ok in (("equal",w==0),("touch_or_cross",w>=0),("strict_wick",w>0),("strict_close",c>0)):
                        if ok and obs[label] is None:obs[label]=dict(at=(t+MIN).isoformat(),complete_prefix_before_observation=prefix)
                s[k]=dict(offset_from_current_close_ticks=None if entry is None else px-entry,
                    final_available_at=b.isoformat() if cut>=b else None,observations=obs,
                    post_window_missing_minutes=missing,unbreached_certified=False)
        result[name]=s
    out=dict(format="fede_historical_killzone_context/v1",ny_civil_date=day.isoformat(),cut=cut.isoformat(),
       prefix_sha256=digest([(t.isoformat(),r) for t,r in rows.items()]),midnight=midnight,sessions=result,
       window_origin="explicit_user_or_research_configuration",vendor_parity=False,source_exact_windows_certified=False,
       daily_bias_selected=None,provider_authenticated=False,source_model_certified=False,execution_authorized=False,
       trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,review_sha256=digest(out))

def illustrative_windows(day):
    # Examples only; not the TFO default or Fede's exact saved settings.
    prev=day-timedelta(days=1)
    def t(d,h,m=0):return datetime.combine(d,time(h,m),NY)
    return dict(Asia=(t(prev,20),t(day,0)),London=(t(day,2),t(day,5)),
                NY_AM=(t(day,9,30),t(day,11)),NY_PM=(t(day,13,30),t(day,16)))

def build():
    import pandas as pd
    p=MONTHS/"cme.mnq.bars.10s.2026-10.parquet"
    cov=json.loads(COVERAGE.read_text(encoding="utf-8"))
    if file_hash(p)!=cov["source_files"][p.name]:raise ValueError("Archive identity mismatch")
    d=date(2026,10,9);w=illustrative_windows(d)
    a=w["Asia"][0].astimezone(timezone.utc);b=datetime.combine(d,time(10,15),NY).astimezone(timezone.utc)
    x=pd.read_parquet(p);x=x[(x.ts>=a)&(x.ts<b)];f,_=aggregate_complete(x,60)
    bars=[dict(timestamp=t.to_pydatetime(),**{k:float(v[k]) for k in ("open","high","low","close")}) for t,v in f.iterrows()]
    r=compare(bars=bars,cut=b,day=d,windows=w)
    return dict(section=426,documentary=documentary(),historical=r,market_provenance="complete_minutes_from_local_10s",
       historical_window_settings_illustrative=True,raw_prices_published=False,official_results_changed=False,execution_authorized=False)

if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"));print(json.dumps(r["historical"],indent=2))
