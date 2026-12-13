"""Chronological first-IFVG research inventory for the later 2026 profile.
No automatic source selector. First observed in a bounded declared prefix, not first trade.
"""
from datetime import timedelta,time
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json
from fede_2026_october_profile import clock,normalize
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs
from fede_2026_bound_context_review import digest
from fede_november_profile431 import documentary,PUBLIC as NOV_REPORT,FLAGS
from fede_ifvg_version_scope import cues,window
from fede_october_native_data414 import ROOT,TICKS,SAMPLE_SHA,TICK_COLUMNS,buckets,regroup15,coverage,file_hash,window as sample_window
from fede_local_journal_backup import write_new

PUBLIC=ROOT/"reports/fede_first_ifvg_chronology_section432_2026-12-12.json"
NOV_SHA="52226177efe9a90fcbea2762847af9aeb252464b311ccf3dc9bc38bc7cfb7cd6"
OCT_SHA="abbf89cc6d61e5be65ca82e1a00d94bfb936990b446bd866b1d6e21d40c0c2e4"
CRITERIA=("wick_far","midpoint_close","far_close","far_directional_body")
def source():
    r=json.loads(NOV_REPORT.read_text(encoding="utf-8"))
    if digest(r)!=NOV_SHA or documentary()!=r:raise ValueError("November source changed")
    raw=(ROOT/"reports/_source_caption_temp/section409/rah441q2CXU.es-orig.vtt").read_bytes()
    if sha256(raw).hexdigest()!=OCT_SHA:raise ValueError("October source changed")
    s=window(cues(raw),529,603)
    if not all(x in s for x in ("invalidado por el cierre","vela contraria","toma de liquidez","primer ifbg","10:15")):raise ValueError("Source anchors missing")
    return dict(november_report_sha256=NOV_SHA,october_caption_sha256=OCT_SHA,
       october_seconds=[529,603],november_seconds=[440,455,500,555],
       direction_and_liquidity_context_documented=True,first_ifvg_documented=True,
       source_first_eligible_selector=None,source_cadence_priority=None,source_tie_break=None)
def minute_refs(rows,start,opening,cut,width):
    """Local preopening 1m pivots, only confirmed before opening."""
    step=timedelta(minutes=1);n=(opening-start)//step
    if len(rows)<n:raise ValueError("Missing preopening minute context")
    refs=[]
    for i in range(width,n-width):
        for side in (-1,1):
            field="high" if side==1 else "low";px=rows[i][field]
            if not all(side*(px-rows[j][field])>0 for j in range(i-width,i+width+1) if j!=i):continue
            # Prior penetration disqualifies this first-opening comparator; no source definition inferred.
            after=rows[i+width+1:n]
            if any(side*(b[field]-px)>0 for b in after):continue
            hit=next((j for j,b in enumerate(rows[n:],n) if side*(b[field]-px)>0 and b["low"]<=px<=b["high"]),None)
            if hit is None:continue
            avail=start+(i+width+1)*step;at=start+(hit+1)*step
            if at>cut:continue
            refs.append(dict(id=digest(dict(origin=start.isoformat(),bar=i,width=width,side=side,price=px)),
                side=side,width=width,bar=(start+i*step).isoformat(),available=avail.isoformat(),first_penetration=at.isoformat()))
    return refs
def views(tape):
    rows,start,cut,step,_=normalize(dict(tape,formation_bar=(clock(tape["start"])+timedelta(seconds=30)).isoformat()))
    if step!=timedelta(seconds=15) or int(start.timestamp())%60:raise ValueError("Aligned 15s tape required")
    local=start.astimezone(NY)
    opening=clock(local.replace(hour=9,minute=30,second=0,microsecond=0).isoformat())
    end=clock(local.replace(hour=10,minute=15,second=0,microsecond=0).isoformat())
    if start!=opening-timedelta(minutes=15) or not opening<cut<=end:raise ValueError("Exact bounded 09:15 prefix to session cutoff required")
    out={}
    for sec in (15,30,60):
        n=sec//15;out[sec]=[dict(timestamp=rows[i]["timestamp"],open=rows[i]["open"],
             high=max(b["high"] for b in rows[i:i+n]),low=min(b["low"] for b in rows[i:i+n]),close=rows[i+n-1]["close"])
             for i in range(0,len(rows)-n+1,n)]
    return rows,start,cut,opening,end,out
def review(tape):
    rows,start,cut,opening,end,series=views(tape)
    refs=[r for w in (1,2) for r in minute_refs(series[60],start,opening,cut,w)]
    events=[]
    for sec,bs in series.items():
        step=timedelta(seconds=sec)
        for g in detect_fvgs(bs):
            i=g.created_index;side=-g.direction;ready=start+(i+1)*step;mid=int(g.lower+g.upper)
            edge=int(g.upper if side==1 else g.lower)
            ident=digest(dict(instrument=tape["instrument"],feed_id=tape["feed_id"],cadence=sec,formation=bs[i]["timestamp"],side=side,lo=int(g.lower),hi=int(g.upper)))
            first={}
            for j,b in enumerate(bs[i+1:],i+1):
                c=b["close"];w=b["high"] if side==1 else b["low"]
                f=side*(c-edge)>0
                for k,ok in zip(CRITERIA,(side*(w-edge)>0,side*(2*c-mid)>0,f,f and side*(c-b["open"])>0)):
                    if ok and k not in first:first[k]=start+(j+1)*step
                if len(first)==len(CRITERIA):break
            for k,t in first.items():
                if not opening<t<end:continue
                previous=[r["id"] for r in refs if r["side"]==-side and clock(r["first_penetration"])<t]
                simultaneous=[r["id"] for r in refs if r["side"]==-side and clock(r["first_penetration"])==t]
                events.append(dict(id=ident,criterion=k,cadence_seconds=sec,side=side,formation=bs[i]["timestamp"],
                   available=ready.isoformat(),observed_at=t.isoformat(),formed_after_open=clock(bs[i]["timestamp"])>=opening,
                   prior_local_liquidity_refs=previous,same_close_local_liquidity_refs=simultaneous))
    events.sort(key=lambda x:(x["observed_at"],x["cadence_seconds"],x["id"],x["criterion"]))
    # Both directions explicitly hypothetical; no inferred trend, ranking or daily bias.
    summaries={}
    for side in (-1,1):
        for sec in (15,30,60,"all"):
            for k in CRITERIA:
                base=[e for e in events if e["side"]==side and e["criterion"]==k and (sec=="all" or e["cadence_seconds"]==sec)]
                for name,subset in (("all_formed",base),("formed_after_open",[e for e in base if e["formed_after_open"]]),
                     ("prior_local_liquidity",[e for e in base if e["prior_local_liquidity_refs"]]),
                     ("prior_or_same_close",[e for e in base if e["prior_local_liquidity_refs"] or e["same_close_local_liquidity_refs"]])):
                    t=subset[0]["observed_at"] if subset else None
                    summaries[f"{side}:{sec}:{k}:{name}"]=dict(count=len(subset),first_at=t,
                        first_ids=[e["id"] for e in subset if e["observed_at"]==t])
    out=dict(format="fede_first_ifvg_chronology/v1",cut=cut.isoformat(),origin=start.isoformat(),ny_day=opening.astimezone(NY).date().isoformat(),
       instrument=tape["instrument"],feed_id=tape["feed_id"],provenance=tape["provenance"],prefix_sha256=digest(rows),
       completed_bars={str(s):len(b) for s,b in series.items()},events=events,local_liquidity_references=refs,summaries=summaries,
       local_liquidity_scope="preopen_0915_0930_confirmed_1m_pivots_width1_or2_only",
       same_close_order_unresolved=True,first_available_after_open_strict=True,end_exclusive=True,
       prior_history_before_0915_unavailable=True,htf_direction_selected=None,source_poi_selected=None,
       source_first_ifvg_selected=None,source_model_certified=False,provider_authenticated=False,**FLAGS)
    return dict(out,review_sha256=digest(out))

def historical_tape():
    import pandas as pd
    if file_hash(TICKS)!=SAMPLE_SHA:raise ValueError("Sample identity mismatch")
    a,_=sample_window("2026-11-09");b=a+pd.Timedelta(minutes=60)
    tick=pd.read_parquet(TICKS,columns=list(TICK_COLUMNS),filters=[("ts",">=",a),("ts","<",b)])
    f=buckets(tick,15,a,b)
    if not coverage(f,a,b,15)["complete"]:raise ValueError("Incomplete tick buckets")
    bars=[]
    for t,r in f.iterrows():
        v={k+"_ticks":int(round(r[k]*4)) for k in ("open","high","low","close")}
        if any(abs(r[k]*4-v[k+"_ticks"])>1e-8 for k in ("open","high","low","close")):raise ValueError("Off tick grid")
        bars.append(dict(timestamp=t.isoformat(),**v))
    return dict(instrument="MNQ",feed_id="HFD_MNQZ6_sample_20261109",provenance="declared_native_closed_bars",
        cadence_seconds=15,start=a.isoformat(),cut=b.isoformat(),bars=bars)

def build():
    q=historical_tape();r=review(q)
    return dict(section=432,source=source(),market_sample_sha256=SAMPLE_SHA,
       market_date="2026-11-09",precedes_november_publication=True,
       data_provenance="15s reconstructed from actual vendor trade rows; 30s/60s derived",raw_prices_published=False,
       historical=r,not_source_trade_reproduction=True,official_results_changed=False,execution_authorized=False)
if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"))
    p=r["historical"];print("BARS",p["completed_bars"],"EVENTS",len(p["events"]),"REFS",len(p["local_liquidity_references"]))
    for s in (-1,1):
        for tf in (15,30,60,"all"):
            print(s,tf,[(k,p["summaries"][f"{s}:{tf}:far_close:{k}"]["first_at"],p["summaries"][f"{s}:{tf}:far_close:{k}"]["count"]) for k in ("all_formed","formed_after_open","prior_local_liquidity","prior_or_same_close")])
    print("SHA",digest(r))
