"""Reproducible four-variant MNQ/NQ/ES proxy replay on all audited sessions."""
from __future__ import annotations
import hashlib, json, pathlib, statistics
import pandas as pd
import backtest as engine
from market_data_audit import audit_directory
from mnq_multiday import refined
from smt_replay import smt, filtered
from risk_stress import metrics as stress_metrics, bootstrap

ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / 'data' / 'multialphas_sample'
OUT = ROOT / 'reports' / 'fede_smt_full_sample_132.json'


def load_rth():
    frames = {}
    for symbol in ('ES', 'NQ', 'MNQ'):
        frame = pd.read_csv(DATA / f'{symbol}_1m_sample.csv', parse_dates=['timestamp'])
        frame['timestamp'] = pd.to_datetime(frame['timestamp'], utc=True)
        local = frame['timestamp'].dt.tz_convert('America/New_York')
        minute = local.dt.hour * 60 + local.dt.minute
        mask = (minute >= 570) & (minute < 690)
        frame = frame.loc[mask].copy()
        frame['session'] = local.loc[mask].dt.strftime('%Y-%m-%d')
        frames[symbol] = frame
    return frames


def to_bars(frame):
    return [
        dict(t=row.timestamp.to_pydatetime(), o=float(row.open), h=float(row.high),
             l=float(row.low), c=float(row.close), v=float(row.volume),
             d=0, pv=float(row.close) * float(row.volume))
        for row in frame.sort_values('timestamp').itertuples(index=False)
    ]


def summarize(rows):
    daily = [float(row['net_usd']) for row in rows]
    trades = [trade for row in rows for trade in row['ledger']]
    winners = [trade for trade in trades if trade['net'] > 0]
    losers = [trade for trade in trades if trade['net'] < 0]
    gross_win = sum(trade['net'] for trade in winners)
    gross_loss = -sum(trade['net'] for trade in losers)
    equity = peak = drawdown = 0.0
    for trade in trades:
        equity += float(trade['net'])
        peak = max(peak, equity)
        drawdown = max(drawdown, peak - equity)
    total = round(sum(daily), 2)
    count = len(trades)
    return dict(
        sessions=len(rows), trades=count, wins=len(winners), losses=len(losers),
        breakeven=count-len(winners)-len(losers),
        win_rate_pct=round(len(winners)/count*100, 2) if count else None,
        gross_win_usd=round(gross_win, 2), gross_loss_usd=round(gross_loss, 2),
        profit_factor=round(gross_win/gross_loss, 3) if gross_loss else None,
        net_usd=total,
        mean_session_usd=round(statistics.mean(daily), 2) if daily else 0.0,
        median_session_usd=round(statistics.median(daily), 2) if daily else 0.0,
        positive_sessions=sum(x > 0 for x in daily),
        negative_sessions=sum(x < 0 for x in daily),
        flat_sessions=sum(x == 0 for x in daily),
        best_session_usd=round(max(daily), 2) if daily else 0.0,
        worst_session_usd=round(min(daily), 2) if daily else 0.0,
        closed_trade_drawdown_usd=round(drawdown, 2),
        mean_trades_per_session=round(count/len(rows), 2) if rows else 0.0,
        mean_trade_usd=round(total/count, 2) if count else None,
        required_improvement_per_trade_to_break_even_usd=round(-total/count, 2) if count else None,
        stop_exits=sum(t['reason'] == 'stop' for t in trades),
        target_exits=sum(t['reason'] == 'target' for t in trades),
        time_exits=sum(t['reason'] == 'time_or_session' for t in trades),
    )


def main():
    audit = audit_directory(DATA)
    if audit['common_complete_sessions'] != 132:
        raise RuntimeError(f"expected 132 audited sessions, got {audit['common_complete_sessions']}")
    engine.POINT = 2.0
    engine.COST = 1.50
    engine.SLIP = 0.25
    frames = load_rth()
    sessions = audit['symbols']['ES']['complete_rth_sessions']
    results = {name: [] for name in ('baseline', 'baseline_smt', 'refined', 'refined_smt')}
    selected_checks = {sessions[0], sessions[len(sessions)//2], sessions[-1]}
    for day in sessions:
        bars = {symbol: to_bars(frame.loc[frame['session'] == day]) for symbol, frame in frames.items()}
        if any(len(bars[symbol]) != 120 for symbol in ('ES', 'NQ', 'MNQ')):
            raise RuntimeError(f'{day}: incomplete session after audit')
        nq, es, mnq = bars['NQ'], bars['ES'], bars['MNQ']
        div = smt(nq, es)
        base = engine.signals(mnq)
        alt = refined(mnq)
        if day in selected_checks:
            for end in (1, 2, 10, 11, 20, 60, 119, 120):
                assert engine.signals(mnq[:end]) == base[:end]
                assert refined(mnq[:end]) == alt[:end]
                assert smt(nq[:end], es[:end]) == div[:end]
                assert filtered(base[:end], div[:end]) == filtered(base, div)[:end]
                assert filtered(alt[:end], div[:end]) == filtered(alt, div)[:end]
        variants = (base, filtered(base, div), alt, filtered(alt, div))
        for name, signals in zip(results, variants):
            row = engine.simulate(mnq, signals, 1)
            row['date'] = day
            results[name].append(row)

    summary = {name: summarize(rows) for name, rows in results.items()}
    monthly = {}
    for month in sorted({day[:7] for day in sessions}):
        monthly[month] = {name: summarize([r for r in rows if r['date'].startswith(month)]) for name, rows in results.items()}
    stress = {}
    for name, rows in results.items():
        stress[name] = {
            'additional_round_trip_cost_usd': {str(extra): stress_metrics(rows, extra) for extra in (0, 1, 2, 5)},
            'session_bootstrap_1000': bootstrap(rows, 0.0, runs=1000, seed=20261128),
        }
    report = dict(
        status='exploratory_132_session_sample_not_a_strict_forward_holdout',
        source='MultiAlphas free 1-minute futures sample',
        source_url='https://multialphas.com/en/tools/free-futures-data/',
        date_range=f"{sessions[0]} through {sessions[-1]}",
        sessions=len(sessions), session='09:30-11:30 America/New_York', bars_per_session=120,
        instruments='1 MNQ contract for simulated execution; NQ and ES used only for SMT proxy',
        parameters=dict(point_value_usd=2, round_trip_fee_usd=engine.COST,
                        slippage_points_per_side=engine.SLIP, stop_points=engine.STOP,
                        target_points=engine.TARGET, smt_lookback=10, smt_confirmation_bars=5),
        data_audit=audit,
        summary=summary, monthly=monthly, cost_stress=stress,
        chronology_note='May-August sessions precede the November prototype development and are historical unseen data, but not a prospective forward test. September-November dates overlap an earlier MNQ-only proxy analysis; combined SMT variants were not evaluated there previously. Therefore the combined 132-session report is exploratory, not a clean untouched holdout.',
        limitations=[
            'Simplified engineering proxies, not verified reproductions of Fede rules.',
            'OHLCV only; no aggressor-side trades, BBO, depth, or queue position.',
            'The public sample page does not identify dated contracts or document its continuous-series roll/adjustment method.',
            'One-minute OHLCV fills are estimated; if stop and target both touch in one bar, stop-first is assumed.',
            'Additional-cost scenarios are hypothetical additive costs; they do not model changed fills.',
            'Session bootstrap resamples observed days and ignores serial dependence; it is not a forecast.',
            'Results apply to MNQ at $2/point only; do not pool with NQ P&L.',
        ],
        session_results={name: [{'date': row['date'], 'trades': row['trades'], 'net_usd': row['net_usd'], 'wins': row['wins']} for row in rows] for name, rows in results.items()},
        ledgers=results,
    )
    OUT.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({'sessions': len(sessions), 'summary': summary, 'cost_stress': stress,
                      'output': str(OUT), 'data_audit_status': audit['status']}, indent=2))

if __name__ == '__main__':
    main()
