"""Causal, descriptive regime attribution for frozen A/B/C proxy ledgers."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from statistics import mean, median
from zoneinfo import ZoneInfo
import pandas as pd

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/"reports"/"amt_ohlcv_multiday_132.json"
DATA=ROOT/"data"/"derived"/"fede_full_session"
DAILY=DATA/"MNQ_1380m.parquet"
SNAPSHOTS=DATA/"MNQ_htf_snapshots.parquet"
OUT_JSON=ROOT/"reports"/"hybrid_regime_attribution_132.json"
OUT_CSV=ROOT/"reports"/"hybrid_regime_attribution_132.csv"
OUT_MD=ROOT/"HYBRID_REGIME_ATTRIBUTION_2026-11-29.md"
NY=ZoneInfo("America/New_York")
MIN_RANGE_HISTORY=20

def _direction(o,c):
    if pd.isna(o) or pd.isna(c): return 0
    return 1 if float(c)>float(o) else -1 if float(c)<float(o) else 0

def _range_bucket(value, history):
    if value is None or pd.isna(value) or len(history)<MIN_RANGE_HISTORY:
        return "insufficient_history",None
    clean=[float(x) for x in history if pd.notna(x)]
    if len(clean)<MIN_RANGE_HISTORY: return "insufficient_history",None
    rank=sum(x<=float(value) for x in clean)/len(clean)
    if rank<=1/3: return "low",rank
    if rank<=2/3: return "middle",rank
    return "high",rank

def build_daily_regimes(daily):
    required={"trading_date","open","high","low","close"}
    if not required.issubset(daily.columns):
        raise ValueError(f"missing daily columns: {required-set(daily.columns)}")
    frame=daily.sort_values("trading_date").reset_index(drop=True).copy()
    frame["trading_date"]=frame["trading_date"].astype(str)
    ranges=(frame["high"].astype(float)-frame["low"].astype(float)).tolist()
    records=[]
    for i,row in frame.iterrows():
        if i==0:
            records.append({"trading_date":row["trading_date"],"prev_day_direction":"unknown",
                "prev_day_close_location":"unknown","prev_day_close_position":None,
                "prev_day_range":None,"prev_day_range_rank":None,
                "prev_day_range_bucket":"insufficient_history","range_history_count":0,
                "range_reference_end_date":None})
            continue
        prev=frame.iloc[i-1]
        prev_range=float(ranges[i-1])
        close_pos=((float(prev["close"])-float(prev["low"]))/prev_range if prev_range>0 else None)
        if close_pos is None: close_location="unknown"
        elif close_pos<=1/3: close_location="lower_third"
        elif close_pos>=2/3: close_location="upper_third"
        else: close_location="middle_third"
        history=ranges[max(0,i-MIN_RANGE_HISTORY-1):i-1]
        bucket,rank=_range_bucket(prev_range,history)
        records.append({
            "trading_date":row["trading_date"],
            "prev_day_direction":"up" if float(prev["close"])>float(prev["open"]) else "down" if float(prev["close"])<float(prev["open"]) else "flat",
            "prev_day_close_location":close_location,
            "prev_day_close_position":close_pos,
            "prev_day_range":prev_range,
            "prev_day_range_rank":rank,
            "prev_day_range_bucket":bucket,
            "range_history_count":len(history),
            "range_reference_end_date":str(frame.iloc[i-2]["trading_date"]) if i>=2 else None,
        })
    result = pd.DataFrame(records)
    for column in ("prev_day_close_position", "prev_day_range", "prev_day_range_rank"):
        result[column] = pd.to_numeric(result[column], errors="coerce").astype("float64")
    result["range_history_count"] = result["range_history_count"].astype("int64")
    return result

def _window_for_signal(signal_local):
    minute=signal_local.hour*60+signal_local.minute
    if 8*60<=minute<9*60+30: return "asia_0800_0930"
    if 9*60+30<=minute<11*60+30: return "ny_am_0930_1130"
    raise ValueError(f"signal outside known backtest windows: {signal_local.isoformat()}")

def _htf_state(snapshot):
    directions={f"{tf}m":_direction(snapshot.get(f"last_{tf}m_open"),snapshot.get(f"last_{tf}m_close")) for tf in (240,60,15)}
    nonzero=[v for v in directions.values() if v!=0]
    if len(nonzero)==3 and len(set(nonzero))==1: state="3_of_3_same_candle_direction"
    elif nonzero and max(nonzero.count(1),nonzero.count(-1))>=2: state="2_of_3_or_more_same_candle_direction"
    else: state="mixed_or_neutral_candle_direction"
    return state,directions

def _load_context_maps():
    daily=build_daily_regimes(pd.read_parquet(DAILY))
    daily_map=daily.set_index("trading_date").to_dict("index")
    snapshots=pd.read_parquet(SNAPSHOTS)
    snapshot_map={(str(r["trading_date"]),str(r["window"])):r for r in snapshots.to_dict("records")}
    return daily,daily_map,snapshot_map

def _attach_trade_context(trade,session_date,daily_map,snapshot_map):
    signal=pd.Timestamp(trade["signal"])
    if signal.tzinfo is None: raise ValueError("trade signal timestamp must be timezone-aware")
    local=signal.tz_convert(NY)
    if local.date().isoformat()!=session_date:
        raise ValueError(f"signal local date {local.date()} != ledger date {session_date}")
    minute=local.hour*60+local.minute
    if 8*60<=minute<9*60+30: window="asia_0800_0930"; snap_window=window
    elif 9*60+30<=minute<11*60+30: window="ny_am_0930_1130"; snap_window="ny_am_0930_1100"
    else: raise ValueError(f"signal outside known backtest windows: {local.isoformat()}")
    snapshot=snapshot_map.get((session_date,snap_window))
    if snapshot is None: raise ValueError(f"missing pre-window snapshot for {session_date} {snap_window}")
    available=pd.Timestamp(snapshot["context_available_at"])
    if available.tzinfo is None or available>signal:
        raise ValueError("pre-window context is missing timezone or occurs after trade signal")
    htf_state,htf_dirs=_htf_state(snapshot)
    daily=daily_map.get(session_date)
    if daily is None: raise ValueError(f"missing prior-day regime for {session_date}")
    return {**daily,"signal_local":local.isoformat(),"context_window":window,
        "snapshot_window":snap_window,"context_available_at":available.isoformat(),
        "context_age_minutes":round((signal-available).total_seconds()/60,2),
        "htf_candle_direction_state":htf_state,
        "htf_240m_candle_direction":htf_dirs["240m"],
        "htf_60m_candle_direction":htf_dirs["60m"],
        "htf_15m_candle_direction":htf_dirs["15m"],
        "htf_candle_directions_are_daily_bias":False}

def _metrics(trades):
    values=[float(t["net"]) for t in trades]
    wins=[x for x in values if x>0]; losses=[x for x in values if x<0]
    gross_win=sum(wins); gross_loss=-sum(losses)
    return {"trades":len(values),"sessions":len({t["date"] for t in trades}),
        "wins":len(wins),"losses":len(losses),
        "win_rate_pct":round(100*len(wins)/len(values),2) if values else None,
        "profit_factor":round(gross_win/gross_loss,4) if gross_loss else None,
        "net_usd":round(sum(values),2),
        "mean_trade_usd":round(mean(values),2) if values else None,
        "median_trade_usd":round(median(values),2) if values else None}

def _aggregate(trades,key,axis):
    groups={}
    for trade in trades: groups.setdefault(str(trade.get(key,"unknown")),[]).append(trade)
    return [{"axis":axis,"regime":regime,**_metrics(subset)} for regime,subset in sorted(groups.items())]

def run_audit():
    if not SOURCE.exists() or not DAILY.exists() or not SNAPSHOTS.exists():
        raise FileNotFoundError("frozen ledgers or causal context parquet inputs are missing")
    daily_regimes,daily_map,snapshot_map=_load_context_maps()
    source_bytes=SOURCE.read_bytes(); source=json.loads(source_bytes)
    rows=[]; violations=[]
    for model,sessions in source["ledgers"].items():
        for session in sessions:
            session_date=str(session["date"])
            for item in session.get("ledger",[]):
                context=_attach_trade_context(item,session_date,daily_map,snapshot_map)
                signal=pd.Timestamp(item["signal"]); context_time=pd.Timestamp(context["context_available_at"])
                if context_time>signal: violations.append({"model":model,"signal":item["signal"]})
                rows.append({"model":model,"date":session_date,"signal":item["signal"],
                    "entry":item.get("entry"),"exit":item.get("exit"),
                    "side":int(item.get("side",0)),"net":float(item["net"]),
                    "reason":item.get("reason"),**context})
    by_model={}; by_regime=[]
    for model in sorted({r["model"] for r in rows}):
        subset=[r for r in rows if r["model"]==model]
        by_model[model]=_metrics(subset)
        for key,axis in (
            ("prev_day_direction","previous_day_candle_direction"),
            ("prev_day_close_location","previous_day_close_location"),
            ("prev_day_range_bucket","previous_day_range_tercile_vs_prior_20"),
            ("htf_candle_direction_state","completed_4h_1h_15m_candle_direction")):
            by_regime.extend({"model":model,**item} for item in _aggregate(subset,key,axis))
    report={"status":"descriptive_causal_regime_attribution_not_filter_or_oos_test",
        "source_file":str(SOURCE.relative_to(ROOT)),
        "source_sha256":hashlib.sha256(source_bytes).hexdigest(),
        "date_range":source.get("date_range"),"session_count":source.get("sessions"),
        "regime_features":["previous completed day candle direction",
            "previous completed day close location in thirds",
            "previous completed day range rank versus the 20 completed sessions before that day",
            "last completed 4h/1h/15m candle directions at the session-window open"],
        "causality":{"signal_context_future_violations":len(violations),
            "all_signal_timestamps_timezone_aware":True,
            "previous_day_range_reference_uses_only_older_completed_sessions":True,
            "htf_directions_are_descriptive_not_daily_bias":True,
            "no_intraday_trade_outcome_data_used_to_assign_regime":True},
        "counts":{"ledger_trade_rows":len(rows),"models":len(by_model),
            "distinct_trading_dates":len({r["date"] for r in rows}),
            "signals_in_asia_window":sum(r["context_window"]=="asia_0800_0930" for r in rows),
            "signals_in_ny_am_window":sum(r["context_window"]=="ny_am_0930_1130" for r in rows)},
        "by_model":by_model,"by_regime":by_regime,"trade_context_rows":rows,
        "interpretation_limits":["The 132-session ledgers were used during development and are not an untouched holdout.",
            "Regime labels are descriptive covariates, not Fede Daily Bias or Fabio regime definitions.",
            "The HTF candle directions are not trend labels and do not validate SMT/CISD.",
            "Subgroups are small and exploratory; do not promote a direction, regime or threshold as a trading filter.",
            "The ledgers are OHLCV proxies with inherited simulated fills, not authenticated fills or full proprietary strategies.",
            "No parameters, signals, baseline ledgers, or live execution settings are changed."]}
    if violations: raise AssertionError(f"future context violations: {violations[:3]}")
    return report

def write_outputs(report):
    OUT_JSON.write_text(json.dumps(report,indent=2),encoding="utf-8")
    pd.DataFrame(report["by_regime"]).to_csv(OUT_CSV,index=False)
    lines=["# Causal regime attribution of frozen A/B/C proxy ledgers","",
        "Date: 2026-11-29","",
        "Descriptive attribution only. It does not change a signal, choose a regime filter, or establish out-of-sample profitability.","",
        f"- Sessions: {report['session_count']}",
        f"- Trade rows attributed: {report['counts']['ledger_trade_rows']}",
        f"- Distinct trade dates: {report['counts']['distinct_trading_dates']}",
        f"- Causality violations: {report['causality']['signal_context_future_violations']}",
        f"- Frozen ledger SHA-256: {report['source_sha256']}","",
        "## Frozen model totals","","| Model | Trades | Win rate | PF | Net USD | Mean/trade USD |",
        "|---|---:|---:|---:|---:|---:|"]
    for model,m in sorted(report["by_model"].items()):
        lines.append(f"| {model} | {m['trades']} | {m['win_rate_pct']}% | {m['profit_factor']} | {m['net_usd']:.2f} | {m['mean_trade_usd']:.2f} |")
    axes=sorted({x["axis"] for x in report["by_regime"]})
    for axis in axes:
        lines.extend(["",f"## {axis.replace('_',' ').title()}","","| Model | Regime | Trades | Sessions | Win rate | PF | Net USD |","|---|---|---:|---:|---:|---:|---:|"])
        for item in report["by_regime"]:
            if item["axis"]==axis:
                lines.append(f"| {item['model']} | {item['regime']} | {item['trades']} | {item['sessions']} | {item['win_rate_pct']}% | {item['profit_factor']} | {item['net_usd']:.2f} |")
    lines.extend(["","## Interpretation limits","",
        "- Prior-day candle direction and close location are descriptions, not a Daily Bias rule.",
        "- The prior-day range bucket is ranked only against the 20 completed sessions before yesterday; fewer than 20 observations are labeled insufficient.",
        "- The 4H/1H/15m candle directions use the last completed bars available at the window open; they are not trend or SMT direction labels.",
        "- Every regime is assigned before the trade signal. No current-session post-entry price is used to define a regime.",
        "- The 132 sessions are a development sample already seen; subgroup results are exploratory and may not be used to promote filters.",
        "- A and B remain OHLCV proxies, not authenticated reproductions of Fabio or Fede. C1 is a fragile exploratory consensus proxy.",
        "- No strategy parameters, baselines, entry/exit rules, or real-money settings were changed.","",
        "## Next gate","",
        "Use this atlas only to formulate one pre-registered regime hypothesis. Validate A and B independently, then compare C2 router and C3 parallel portfolio on a new untouched chronological sample. Do not tune against these 132 sessions."])
    OUT_MD.write_text("\n".join(lines)+"\n",encoding="utf-8")

def main():
    report=run_audit(); write_outputs(report)
    print(json.dumps({"status":report["status"],"counts":report["counts"],
        "by_model":report["by_model"],"causality":report["causality"],
        "outputs":[str(p.relative_to(ROOT)) for p in (OUT_JSON,OUT_CSV,OUT_MD)]},indent=2))

if __name__=="__main__": main()
