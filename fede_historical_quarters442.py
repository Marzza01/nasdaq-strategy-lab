"""Historical quarter theory (Bootcamp day 30), causal context only.
Distinct from midnight True Day Open, killzones, and the August 2026 framework.
"""
from datetime import date,datetime,time,timedelta,timezone
from pathlib import Path
from hashlib import sha256
import unicodedata,json
from fede_2026_source_schedule import NY
from fede_structure_liquidity_poi_tool import clock
from fede_day17_19_execution_review import ticks
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_shared_session_bar_extension440 import SOURCE,SHA as MARKET_SHA
from fede_october_native_data414 import file_hash,coverage
from fede_2026_subminute_coverage import aggregate_complete
from fede_local_journal_backup import write_new

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_historical_quarters_section442_2026-12-12.json"
CAP=ROOT/"reports/_source_caption_temp/LKD0vQlI1yQ.es.vtt"
CAP_SHA="7b1d3f7c43eab4b18967a6e3ce8d314721bbd5845d22960f21b87e09c68b261c"
MIN=timedelta(minutes=1);QUARTER=90*MIN
NAMES=("Asia","London","NY_AM","NY_PM")
PATTERNS=(("accumulation","manipulation","distribution","continuation_or_retracement"),
          ("continuation","accumulation","manipulation","distribution"))
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def norm(s):return "".join(c for c in unicodedata.normalize("NFD",s.lower()) if not unicodedata.combining(c))
def documentary():
    raw=CAP.read_bytes()
    if sha256(raw).hexdigest()!=CAP_SHA:raise ValueError("Source identity mismatch")
    c=cues(raw)
    spans=[(8,54,("cuatro ciclos de 6 horas","hora y media")),
           (75,153,("enero febrero y marzo","semana uno","lunes martes","viernes no se incluyen")),
           (155,274,("90 minutos","19:30","22:30","londres")),
           (276,345,("q1 una acumulacion","q2 una manipulacion","q3 que es nuestra sesion","q1 tenga una continuacion","q4 tiene una distribucion","confluencia extra")),
           (348,429,("una vez cada tanto","inicio del precio en cada q2","por encima del true open","compras por debajo del true open")),
           (545,604,("10 y med a","retroceso del cuarto anterior")),
           (675,706,("no suelo operar ese","lunch"))]
    for a,b,terms in spans:
        t=norm(window(c,a,b))
        if not all(v in t for v in terms):raise ValueError("Source anchor missing "+str(a))
    return dict(format="fede_historical_quarter_theory_source/v1",video_id="LKD0vQlI1yQ",
        publication_date="2025-03-18",caption_sha256=CAP_SHA,spans=[list(v[:2]) for v in spans],
        annual_quarters=[[1,2,3],[4,5,6],[7,8,9],[10,11,12]],
        monthly_quarters="weeks 1-4; exact week boundaries and fifth week unspecified",
        weekly_quarters=["Monday","Tuesday","Wednesday","Thursday"],friday_outside_weekly_pattern=True,
        intraday_session_hours=6,intraday_quarter_minutes=90,
        session_start_clocks=["18:00","00:00","06:00","12:00"],ny_clock_mapping="engineering interpretation of narrated session clocks",
        ny_am_quarter_starts=["06:00","07:30","09:00","10:30"],
        patterns=[list(v) for v in PATTERNS],true_open="opening price of Q2 in each theoretical session",
        above_true_open="sell_context",below_true_open="buy_context",equality_unspecified=True,
        optional_confluence=True,not_entry_model=True,usual_am_q4_avoidance=True,
        phase_classifier=None,mandatory_2026_filter=False,source_model_certified=False,**FLAGS)
def schedule(day):
    if type(day) is not date:raise ValueError("Exact NY civil date required")
    starts=[datetime.combine(day-timedelta(days=1),time(18),NY)]
    starts.extend(datetime.combine(day,time(h),NY) for h in (0,6,12,18))
    # Explicit civil schedule; withhold on DST transition rather than fabricate 90-min absolute quarters.
    if any(b.astimezone(timezone.utc)-a.astimezone(timezone.utc)!=4*QUARTER for a,b in zip(starts,starts[1:])):
        raise ValueError("DST transition theoretical schedule unsupported")
    return {name:tuple((starts[i]+j*QUARTER).astimezone(timezone.utc) for j in range(5)) for i,name in enumerate(NAMES)}
def compare(*,bars,cut,day):
    cut=clock(cut);windows=schedule(day)
    if not windows["Asia"][0]<=cut<=windows["NY_PM"][-1]:raise ValueError("Cut outside theoretical day")
    if not 1<=len(bars)<=1440:raise ValueError("Bounded completed minute bars required")
    rows={};prev=None
    for b in bars:
        t=clock(b["timestamp"])
        if (prev is not None and t<=prev) or t+MIN>cut or t<windows["Asia"][0]:raise ValueError("Invalid causal minute prefix")
        v=tuple(ticks(b[k]) for k in ("open","high","low","close"))
        if not 0<v[2]<=min(v[0],v[3])<=max(v[0],v[3])<=v[1]:raise ValueError("Invalid OHLC")
        rows[t]=v;prev=t
    current=rows.get(cut-MIN);last=None if current is None else current[3]
    def span(a,b):
        return [a+j*MIN for j in range(max(0,(b-a)//MIN))]
    sessions={}
    for name,w in windows.items():
        qs=[];prior=None
        for i,(a,b) in enumerate(zip(w,w[1:]),1):
            expect=span(a,min(cut,b));present=[rows[t] for t in expect if t in rows]
            state="not_started" if not expect else "incomplete_coverage" if len(present)!=len(expect) else "complete" if cut>=b else "forming"
            q=dict(quarter=i,start=a.isoformat(),end=b.isoformat(),state=state,expected=len(expect),observed=len(present),
                available_at=b.isoformat() if state=="complete" else None,range_ticks=None,net_change_ticks=None,
                prior_complete_range_observation=None,phase=None)
            if state in ("complete","forming"):
                hi=max(r[1] for r in present);lo=min(r[2] for r in present)
                q.update(range_ticks=hi-lo,net_change_ticks=present[-1][3]-present[0][0])
                if prior is not None:
                    ph,pl=prior
                    q["prior_complete_range_observation"]=dict(strict_high_wick=hi>ph,strict_low_wick=lo<pl,
                        strict_high_close=any(r[3]>ph for r in present),strict_low_close=any(r[3]<pl for r in present),
                        last_close_inside=pl<=present[-1][3]<=ph,phase_inferred=False)
                prior=(hi,lo) if state=="complete" else None
            else:prior=None
            qs.append(q)
        op=rows.get(w[1]);delta=None if op is None or last is None or cut<=w[1] or cut>w[-1] else last-op[0]
        sessions[name]=dict(quarters=qs,true_open=dict(start=w[1].isoformat(),
            available_at=(w[1]+MIN).isoformat() if op is not None else None,
            observed_exact_q2_open=op is not None,close_offset_ticks=delta,
            historical_context=None if delta is None or delta==0 else "sell_context" if delta>0 else "buy_context",
            not_daily_midnight_open=True),pattern_selected=None)
    out=dict(format="fede_historical_quarter_context/v1",day=day.isoformat(),cut=cut.isoformat(),
        source_caption_sha256=CAP_SHA,session_clock_basis="NY civil engineering interpretation",
        prefix_sha256=digest([(t.isoformat(),r) for t,r in rows.items()]),
        sessions=sessions,annual_quarter=(day.month-1)//3+1,
        weekly_quarter=day.weekday()+1 if day.weekday()<4 else None,
        monthly_quarter=None,source_phase_classifier=None,optional_confluence_only=True,
        missing_coverage_not_inferred=True,source_model_certified=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def build():
    import pandas as pd
    d=date(2026,11,10);a=pd.Timestamp("2026-11-10 06:00",tz=NY).tz_convert("UTC")
    b=pd.Timestamp("2026-11-10 10:15",tz=NY).tz_convert("UTC")
    if file_hash(SOURCE)!=MARKET_SHA:raise ValueError("Archive changed")
    x=pd.read_parquet(SOURCE);x=x[(x.ts>=a)&(x.ts<b)]
    f,partial=aggregate_complete(x,60)
    if partial or not coverage(f,a,b,60)["complete"]:raise ValueError("Missing historical prefix")
    rows=[dict(timestamp=t.to_pydatetime(),**{k:float(v[k]) for k in ("open","high","low","close")}) for t,v in f.iterrows()]
    r=compare(bars=rows,cut=b.to_pydatetime(),day=d)
    return dict(section=442,source=documentary(),market_sha256=MARKET_SHA,market_example=r,
        observed_minutes=len(rows),raw_prices_published=False,not_source_example=True,
        prior_archive_exposed=True,source_model_certified=False,execution_authorized=False)
if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    print("AM",r["market_example"]["sessions"]["NY_AM"],"SHA",digest(r),flush=True)
