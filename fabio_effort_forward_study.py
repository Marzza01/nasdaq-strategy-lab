"""One-day event study of Fabio order-flow features vs subsequent MNQ closes.
Exploratory descriptive analysis only; not a signal, backtest, or trade simulation.
"""
from pathlib import Path
import json
import pandas as pd
from datetime import time

ROOT=Path(__file__).resolve().parent
REPORTS=ROOT/'reports'
SAMPLE=ROOT/'data'/'sample'/'es-nq-tick-sample-2026-11-09'
DERIVED=ROOT/'data'/'derived'/'fabio_orderflow'
HORIZONS=(1,3,5,10,15)
RTH_START=time(9,30)
RTH_END=time(16,0)
NY='America/New_York'


def _group(row):
    if bool(row.aggression_rejected): return 'rejected_aggression'
    if bool(row.aggression_without_progress): return 'aggression_without_close_progress'
    if int(row.aggression_progress_alignment)>0: return 'aligned_progress'
    return 'neutral_or_zero_flow'


def build_event_study(candles:pd.DataFrame, minute_bars:pd.DataFrame, horizons=HORIZONS)->pd.DataFrame:
    required_c={'bucket_end_et','timeframe_minutes','complete_minute_coverage','close','delta_direction','price_direction','aggression_progress_alignment','aggression_rejected','aggression_without_progress'}
    required_m={'ts','close'}
    if not required_c.issubset(candles.columns): raise ValueError(f'missing candle fields: {sorted(required_c-set(candles.columns))}')
    if not required_m.issubset(minute_bars.columns): raise ValueError(f'missing minute fields: {sorted(required_m-set(minute_bars.columns))}')
    mins=minute_bars.copy();mins['ts']=pd.to_datetime(mins.ts,utc=True,errors='raise')
    if mins.ts.isna().any(): raise ValueError('null minute-bar timestamps')
    if mins.ts.duplicated().any(): raise ValueError('duplicate minute-bar timestamps')
    if not mins.ts.is_monotonic_increasing: mins=mins.sort_values('ts')
    mins['close']=pd.to_numeric(mins.close,errors='raise')
    if mins.close.isna().any() or not pd.Series(mins.close).map(pd.notna).all(): raise ValueError('invalid minute-bar closes')
    close_map={t:float(c) for t,c in zip(mins.ts,mins.close,strict=True)}
    rows=[]
    for candle in candles.itertuples(index=False):
        if not bool(candle.complete_minute_coverage): continue
        available=pd.Timestamp(candle.bucket_end_et)
        if available.tzinfo is None: raise ValueError('bucket_end_et must be timezone-aware')
        available=available.tz_convert('UTC')
        delta_dir=int(candle.delta_direction);price_dir=int(candle.price_direction)
        if delta_dir not in (-1,0,1) or price_dir not in (-1,0,1): raise ValueError('direction fields must be -1, 0 or +1')
        group=_group(candle)
        for horizon in horizons:
            if isinstance(horizon,bool) or not isinstance(horizon,int) or horizon<=0: raise ValueError('horizons must be positive integer minutes')
            future_start=available+pd.Timedelta(minutes=horizon-1)
            local=future_start.tz_convert(NY)
            reason=None;future_close=None
            if not (RTH_START<=local.time().replace(tzinfo=None)<RTH_END):
                reason='outside_rth'
            elif future_start not in close_map:
                reason='missing_future_minute'
            else:
                future_close=close_map[future_start]
            forward=(future_close-float(candle.close)) if future_close is not None else None
            rows.append({
                'date':'2026-11-09','instrument':'NQZ6','timeframe_minutes':int(candle.timeframe_minutes),
                'bucket_end_et':available.tz_convert(NY).isoformat(),'horizon_minutes':horizon,
                'outcome_group':group,'delta_direction':delta_dir,'price_direction':price_dir,
                'alignment':int(candle.aggression_progress_alignment),'bar_close':float(candle.close),
                'future_bar_start_et':local.isoformat(),'future_bar_close':future_close,
                'forward_return_points':forward,
                'return_in_delta_direction_points':delta_dir*forward if forward is not None and delta_dir else None,
                'return_in_price_direction_points':price_dir*forward if forward is not None and price_dir else None,
                'future_bar_available':future_close is not None,'missing_reason':reason,
            })
    return pd.DataFrame(rows)


def summarize_study(frame:pd.DataFrame)->pd.DataFrame:
    if frame.empty: return pd.DataFrame(columns=['timeframe_minutes','outcome_group','horizon_minutes','events','observed_forward_bars'])
    rows=[]
    for (tf,group,horizon),g in frame.groupby(['timeframe_minutes','outcome_group','horizon_minutes'],sort=True):
        valid=g[g.forward_return_points.notna()]
        delta=valid.return_in_delta_direction_points.dropna()
        price=valid.return_in_price_direction_points.dropna()
        rows.append({
            'timeframe_minutes':int(tf),'outcome_group':group,'horizon_minutes':int(horizon),
            'events':int(len(g)),'observed_forward_bars':int(len(valid)),
            'mean_forward_points':float(valid.forward_return_points.mean()) if len(valid) else None,
            'median_forward_points':float(valid.forward_return_points.median()) if len(valid) else None,
            'mean_return_in_delta_direction_points':float(delta.mean()) if len(delta) else None,
            'median_return_in_delta_direction_points':float(delta.median()) if len(delta) else None,
            'positive_delta_direction_fraction':float((delta>0).mean()) if len(delta) else None,
            'mean_return_in_price_direction_points':float(price.mean()) if len(price) else None,
            'median_return_in_price_direction_points':float(price.median()) if len(price) else None,
            'positive_price_direction_fraction':float((price>0).mean()) if len(price) else None,
        })
    return pd.DataFrame(rows)


def event_counts_by_group(frame:pd.DataFrame)->dict:
    if frame.empty: return {}
    unique=frame[['timeframe_minutes','bucket_end_et','outcome_group']].drop_duplicates()
    groups=('rejected_aggression','aligned_progress','aggression_without_close_progress','neutral_or_zero_flow')
    result={}
    for tf,subset in unique.groupby('timeframe_minutes',sort=True):
        counts=subset.outcome_group.value_counts()
        result[str(int(tf))]={name:int(counts.get(name,0)) for name in groups}
    return result


def main():
    minute=pd.read_parquet(SAMPLE/'NQ_2026-11-09_1m.parquet')
    event_frames=[]
    for tf in (3,5):
        candles=pd.read_parquet(DERIVED/f'NQZ6_2026-11-09_{tf}m_orderflow.parquet')
        event_frames.append(build_event_study(candles,minute))
    events=pd.concat(event_frames,ignore_index=True)
    summary=summarize_study(events)
    event_path=REPORTS/'fabio_effort_forward_events_2026-11-09.csv'
    summary_path=REPORTS/'fabio_effort_forward_summary_2026-11-09.csv'
    meta_path=REPORTS/'fabio_effort_forward_study_2026-11-09.json'
    events.to_csv(event_path,index=False);summary.to_csv(summary_path,index=False)
    meta={
      'status':'one_day_descriptive_event_study_not_backtest',
      'instrument':'NQZ6','date':'2026-11-09','orderflow_candles':int(events[['timeframe_minutes','bucket_end_et']].drop_duplicates().shape[0]),
      'timeframes_minutes':[3,5],'horizons_minutes':list(HORIZONS),
      'method':'For each completed 3m/5m order-flow candle, compare its close with the close of the future 1m bar ending at each horizon after the candle availability time.',
      'groups':['rejected_aggression','aligned_progress','aggression_without_close_progress','neutral_or_zero_flow'],
      'event_counts_by_timeframe_and_group':event_counts_by_group(events),
      'limitations':['only one trading day and one dated contract','overlapping events and horizons are not independent','future 1m closes are not executable fill prices','no spread, commissions, slippage, BBO, depth, queue position or order simulation','descriptive associations do not establish causality or predictive edge'],
      'outputs':[str(event_path.relative_to(ROOT)),str(summary_path.relative_to(ROOT))]
    }
    meta_path.write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print(json.dumps(meta,indent=2));print(summary.to_string(index=False))

if __name__=='__main__':main()
