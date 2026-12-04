"""Audit visible, completed HTF context coverage in the six manual Fede charts."""
from __future__ import annotations
import argparse,csv,hashlib,json,re,zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
import pandas as pd
from fede_b2026_visual_review import load_source_frames,_daily_weekly_bars_as_of,_htf_bars_as_of

ROOT=Path(__file__).resolve().parent
PACKET=ROOT/"reports/fede_b2026_manual_adjudication_packet_6_unique_2026-11-30.csv"
CHARTS=ROOT/"reports/fede_b2026_chart_review_v2/at_ifvg"
DATA=ROOT/"data/multialphas_sample/MNQ_1m_sample.csv"
DAILY=ROOT/"data/derived/fede_full_session/MNQ_daily_context.parquet"
APRIL=ROOT/"data/marketparquet/sample.zip"
JSON_OUT=ROOT/"reports/fede_b2026_htf_context_coverage_2026-12-03.json"
CSV_OUT=ROOT/"reports/fede_b2026_htf_context_coverage_2026-12-03.csv"
PANEL_NAMES={"weekly":"Contexto Semanal","daily":"Contexto Diario","4h":"Contexto 4H","1h":"Contexto 1H","15m":"Contexto 15m"}
TIMEFRAMES={"4h":240,"1h":60,"15m":15}

def parse_svg_panel_counts(svg_text:str)->dict:
    root=ET.fromstring(svg_text)
    texts=[(n.text or "").strip() for n in root.iter() if n.tag.rsplit("}",1)[-1]=="text"]
    out={}
    titles={name:[i for i,t in enumerate(texts) if t.startswith(label)] for name,label in PANEL_NAMES.items()}
    for name,indices in titles.items():
        if len(indices)!=1:raise ValueError(f"expected exactly one {name} panel title, got {len(indices)}")
        start=indices[0]
        next_titles=[i for other,locs in titles.items() if other!=name for i in locs if i>start]
        end=min(next_titles) if next_titles else len(texts)
        matches=[re.fullmatch(r"(\d+) bars",t) for t in texts[start+1:end]]
        counts=[int(m.group(1)) for m in matches if m]
        if len(counts)!=1:raise ValueError(f"expected one {name} bar count, got {counts}")
        labels=[t for t in texts[start+1:end] if re.fullmatch(r"\d{2}-\d{2} \d{2}:\d{2}",t)]
        out[name]={"bar_count":counts[0],"visible_time_labels":labels}
    return out

def _weekly_details(daily,event_date):
    rows=daily.copy()
    rows["trading_date"]=rows.trading_date.astype(str)
    current=rows.loc[rows.trading_date.eq(event_date)]
    if current.empty:raise ValueError(f"missing current trading date {event_date}")
    current_week=str(current.iloc[0].week_key)
    prior=rows.loc[rows.complete.fillna(False).astype(bool)&(rows.week_key.astype(str)<current_week)]
    groups=[]
    for key,g in prior.groupby("week_key",sort=True):
        g=g.sort_values("trading_date")
        if len(g)<4:continue
        groups.append(dict(week_key=str(key),session_count=len(g),first_trading_date=str(g.trading_date.iloc[0]),
            last_trading_date=str(g.trading_date.iloc[-1]),open=float(g.open.iloc[0]),
            high=float(g.high.max()),low=float(g.low.min()),close=float(g.close.iloc[-1]),
            last_bucket_end=str(g.bucket_end.iloc[-1])))
    return groups[-6:],current_week

def build_report():
    raw,_,htf,daily=load_source_frames()
    daily_copy=daily.copy()
    with DATA.open("rb") as f:data_hash=hashlib.sha256(f.read()).hexdigest()
    with DAILY.open("rb") as f:daily_hash=hashlib.sha256(f.read()).hexdigest()
    data_start=pd.Timestamp(raw.timestamp_local.min()).isoformat()
    data_end=pd.Timestamp(raw.timestamp_local.max()).isoformat()
    data_dates=sorted(raw.trading_date.astype(str).unique())
    april_dates=[]
    with zipfile.ZipFile(APRIL) as z:
        april_dates=sorted({m.group(1) for n in z.namelist() if (m:=re.search(r"by_date/futures_1min/(\d{4}-\d{2}-\d{2})\.parquet$",n))})
    rows=[]
    with PACKET.open(encoding="utf-8-sig",newline="") as f:packet=list(csv.DictReader(f))
    if len(packet)!=6 or len({r["event_id"] for r in packet})!=6:raise ValueError("manual packet must contain six unique events")
    for row in packet:
        event=pd.Series({"event_id":row["event_id"],"trading_date":row["trading_date"],"ifvg_available_at":row["ifvg_available_at_et"]})
        as_of=pd.Timestamp(event.ifvg_available_at)
        context=_daily_weekly_bars_as_of(event,daily_copy)
        weekly,current_week=_weekly_details(daily_copy,str(event.trading_date))
        if len(weekly)!=len(context["weekly"]):raise ValueError("weekly aggregation differs from chart builder")
        panels={"weekly":context["weekly"],"daily":context["daily"]}
        for name,tf in TIMEFRAMES.items():panels[name]=_htf_bars_as_of(event,htf,tf,12)
        for name,bars in panels.items():
            if any(pd.Timestamp(b["bucket_end"])>as_of for b in bars):raise ValueError(f"future {name} bar for {event.event_id}")
        chart=CHARTS/(Path(row["chart_path"]).name)
        svg=parse_svg_panel_counts(chart.read_text(encoding="utf-8"))
        computed={name:len(bars) for name,bars in panels.items()}
        observed={name:svg[name]["bar_count"] for name in svg}
        if computed!=observed:raise ValueError(f"SVG/context count mismatch {event.event_id}: {computed} != {observed}")
        event_week=current_week
        weekly_status=("no_prior_completed_week" if len(weekly)==0 else
                       "single_prior_completed_week_only" if len(weekly)==1 else
                       "multiple_prior_completed_weeks_visible_source_minimum_unspecified")
        rows.append(dict(event_id=row["event_id"],trading_date=str(row["trading_date"]),
            ifvg_available_at=as_of.isoformat(),current_week_key=event_week,
            weekly_bar_count=computed["weekly"],weekly_weeks=weekly,
            weekly_context_status=weekly_status,
            multiweek_swing_sequence_visible=len(weekly)>=2,
            daily_bar_count=computed["daily"],four_hour_bar_count=computed["4h"],
            one_hour_bar_count=computed["1h"],fifteen_minute_bar_count=computed["15m"],
            panel_counts_match_svg=True,svg_panels=svg,
            daily_first=str(panels["daily"][0]["timestamp"]) if panels["daily"] else None,
            daily_last=str(panels["daily"][-1]["bucket_end"]) if panels["daily"] else None,
            htf_latest_bucket_end={name:str(bars[-1]["bucket_end"]) if bars else None for name,bars in panels.items() if name in TIMEFRAMES},
            all_selected_bars_pre_event=True,weekly_bias_annotation=None,manual_adjudication=None))
    return dict(source="existing continuous MNQ 1m sample and derived completed bars",
        data_first_timestamp=data_start,data_last_timestamp=data_end,
        trading_dates_count=len(data_dates),data_first_trading_date=data_dates[0],data_last_trading_date=data_dates[-1],
        source_data_sha256=data_hash,daily_context_sha256=daily_hash,
        separate_april_1m_sample_dates=april_dates,
        april_sample_is_contiguous_with_mnq_sample=False,
        april_to_mnq_gap_calendar_days=(pd.Timestamp(data_dates[0])-pd.Timestamp(april_dates[-1])).days,
        rows=rows,summary=dict(events=len(rows),
            single_prior_week_only=sum(r["weekly_bar_count"]==1 for r in rows),
            multiple_prior_weeks=sum(r["weekly_bar_count"]>1 for r in rows),
            all_svg_counts_match=all(r["panel_counts_match_svg"] for r in rows),
            all_selected_bars_pre_event=all(r["all_selected_bars_pre_event"] for r in rows),
            manual_adjudications=0,signals=0,backtest_trades=0),
        interpretation="One prior weekly candle cannot show a multiweek swing sequence. More bars do not automatically determine Daily Bias; source provides no numeric minimum and human review remains required.",
        no_data_interpolated=True,no_source_labels_generated=True)

def write_outputs(report):
    JSON_OUT.write_text(json.dumps(report,indent=2,ensure_ascii=False)+chr(10),encoding="utf-8")
    fields=["trading_date","weekly_bar_count","weekly_context_status","multiweek_swing_sequence_visible",
        "daily_bar_count","four_hour_bar_count","one_hour_bar_count","fifteen_minute_bar_count",
        "panel_counts_match_svg","all_selected_bars_pre_event"]
    with CSV_OUT.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in report["rows"]:w.writerow({k:r[k] for k in fields})

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--write",action="store_true");args=ap.parse_args()
    r=build_report()
    if args.write:write_outputs(r)
    print(json.dumps(r["summary"],ensure_ascii=False))
    for row in r["rows"]:print(row["trading_date"],row["weekly_bar_count"],[x["session_count"] for x in row["weekly_weeks"]],row["daily_bar_count"],row["four_hour_bar_count"],row["one_hour_bar_count"],row["fifteen_minute_bar_count"],row["weekly_context_status"])
