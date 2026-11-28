"""132-session OHLCV auction-profile proxies. Not a proprietary strategy reproduction."""
from __future__ import annotations
import json, math, pathlib, random, statistics
from collections import Counter
import pandas as pd
import backtest as engine
from fede_smt_full_sample import load_rth, to_bars
from mnq_multiday import refined

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / 'reports' / 'amt_ohlcv_multiday_132.json'
BIN = 2.0
VALUE_AREA = 0.70
WINDOW = 20
MIN_SHIFT = 2.0


def price_bin(bar: dict) -> float:
    # OHLCV cannot identify volume at every traded price; typical-price assignment is a proxy.
    typical = (float(bar['h']) + float(bar['l']) + float(bar['c'])) / 3.0
    return round(typical / BIN) * BIN


def histogram(bars: list[dict]) -> Counter:
    hist = Counter()
    for bar in bars:
        volume = int(bar['v'])
        if volume > 0:
            hist[price_bin(bar)] += volume
    return hist


def value_area(hist: Counter) -> tuple[float, float, float]:
    if not hist or sum(hist.values()) <= 0:
        raise ValueError('empty profile')
    poc = min(hist, key=lambda price: (-hist[price], price))
    low = high = poc
    total = hist[poc]
    target = sum(hist.values()) * VALUE_AREA
    while total < target and (low > min(hist) or high < max(hist)):
        left_volume = hist.get(round(low - BIN, 8), 0) if low > min(hist) else -1
        right_volume = hist.get(round(high + BIN, 8), 0) if high < max(hist) else -1
        if right_volume > left_volume:
            high = round(high + BIN, 8)
            total += max(right_volume, 0)
        else:
            low = round(low - BIN, 8)
            total += max(left_volume, 0)
    return float(poc), float(low), float(high)


def build_signals(bars: list[dict]) -> dict[str, list[tuple[int, int, int]] | list[int]]:
    migration_state: list[int] = []
    migration_entry: list[tuple[int, int, int]] = []
    rejection_entry: list[tuple[int, int, int]] = []
    diagnostics = Counter()
    for i, bar in enumerate(bars):
        regime = 0
        continuation = 0
        rejection = 0
        if i >= WINDOW:
            previous = bars[i-WINDOW:i]
            old_profile = histogram(previous[:WINDOW//2])
            new_profile = histogram(previous[WINDOW//2:])
            prior_profile = histogram(previous)
            if old_profile and new_profile and prior_profile:
                old_levels = value_area(old_profile)
                new_levels = value_area(new_profile)
                up = all(new > old + MIN_SHIFT - 1e-9 for old, new in zip(old_levels, new_levels))
                down = all(new < old - MIN_SHIFT + 1e-9 for old, new in zip(old_levels, new_levels))
                if up and not down:
                    regime = 1
                elif down and not up:
                    regime = -1
                median_volume = statistics.median(x['v'] for x in previous)
                if regime == 1 and bar['c'] > new_levels[2] and bar['c'] > bar['o'] and bar['v'] >= median_volume:
                    continuation = 1
                    diagnostics['migration_breakout_long'] += 1
                elif regime == -1 and bar['c'] < new_levels[1] and bar['c'] < bar['o'] and bar['v'] >= median_volume:
                    continuation = -1
                    diagnostics['migration_breakout_short'] += 1
                poc, val, vah = value_area(prior_profile)
                if bar['l'] < val and bar['c'] > val and bar['c'] > bar['o'] and bar['v'] >= median_volume:
                    rejection = 1
                    diagnostics['value_reentry_long'] += 1
                elif bar['h'] > vah and bar['c'] < vah and bar['c'] < bar['o'] and bar['v'] >= median_volume:
                    rejection = -1
                    diagnostics['value_reentry_short'] += 1
        migration_state.append(regime)
        migration_entry.append((continuation, 0, 0))
        rejection_entry.append((rejection, 0, 0))
    return {'regime': migration_state, 'migration': migration_entry, 'rejection': rejection_entry, 'diagnostics': dict(diagnostics)}


def summarize(rows: list[dict]) -> dict:
    ledger = [trade for row in rows for trade in row['ledger']]
    daily = [float(row['net_usd']) for row in rows]
    wins = [float(t['net']) for t in ledger if t['net'] > 0]
    losses = [-float(t['net']) for t in ledger if t['net'] < 0]
    equity = peak = drawdown = 0.0
    for trade in ledger:
        equity += float(trade['net'])
        peak = max(peak, equity)
        drawdown = max(drawdown, peak - equity)
    count = len(ledger)
    gross_loss = sum(losses)
    return {
        'sessions': len(rows), 'trades': count,
        'wins': len(wins), 'losses': len(losses),
        'win_rate_pct': round(len(wins)/count*100, 2) if count else None,
        'profit_factor': round(sum(wins)/gross_loss, 3) if gross_loss else None,
        'net_usd': round(sum(daily), 2),
        'mean_session_usd': round(statistics.mean(daily), 2) if daily else 0.0,
        'median_session_usd': round(statistics.median(daily), 2) if daily else 0.0,
        'positive_sessions': sum(x > 0 for x in daily),
        'negative_sessions': sum(x < 0 for x in daily),
        'flat_sessions': sum(x == 0 for x in daily),
        'best_session_usd': round(max(daily), 2) if daily else 0.0,
        'worst_session_usd': round(min(daily), 2) if daily else 0.0,
        'closed_trade_drawdown_usd': round(drawdown, 2),
        'mean_trades_per_session': round(count/len(rows), 2) if rows else 0.0,
        'mean_trade_usd': round(sum(daily)/count, 2) if count else None,
        'exit_reasons': {reason: sum(t['reason'] == reason for t in ledger) for reason in ('stop', 'target', 'time_or_session')},
    }


def cost_stress(rows: list[dict], extras=(0.0, 1.0, 2.0, 5.0)) -> dict:
    trades = [trade for row in rows for trade in row['ledger']]
    result = {}
    for extra in extras:
        nets = [float(trade['net']) - float(extra) for trade in trades]
        wins = sum(value for value in nets if value > 0)
        losses = -sum(value for value in nets if value < 0)
        result[str(extra)] = {
            'trades': len(nets), 'net_usd': round(sum(nets), 2),
            'profit_factor': round(wins/losses, 3) if losses else None,
            'mean_trade_usd': round(statistics.mean(nets), 2) if nets else None,
        }
    return result


def session_bootstrap(rows: list[dict], runs=5000, seed=20261128) -> dict:
    daily = [float(row['net_usd']) for row in rows]
    if not daily:
        return {'runs': 0, 'valid_runs': 0, 'seed': seed}
    rng = random.Random(seed)
    totals = [sum(rng.choices(daily, k=len(daily))) for _ in range(runs)]
    totals.sort()
    n = len(totals)
    return {
        'runs': runs, 'valid_runs': n, 'seed': seed,
        'total_pnl_p05_usd': round(totals[int(.05*(n-1))], 2),
        'total_pnl_p50_usd': round(totals[int(.50*(n-1))], 2),
        'total_pnl_p95_usd': round(totals[int(.95*(n-1))], 2),
        'fraction_positive': round(sum(value > 0 for value in totals)/n, 4),
        'warning': 'descriptive session resampling, not a future-performance probability; assumes sampled sessions are exchangeable',
    }


def main():
    engine.POINT, engine.COST, engine.SLIP = 2.0, 1.50, 0.25
    frames = load_rth()
    days = sorted(frames['MNQ']['session'].unique())
    names = ('A_migration_breakout', 'A_value_rejection', 'B_refined_baseline',
             'C_migration_context', 'C_rejection_context')
    results = {name: [] for name in names}
    diagnostics = Counter()
    prefix_checks = 0
    for day in days:
        bars = to_bars(frames['MNQ'].loc[frames['MNQ']['session'] == day])
        if len(bars) != 120:
            raise RuntimeError(f'{day}: expected 120 RTH bars, got {len(bars)}')
        a = build_signals(bars)
        b = refined(bars)
        # Prefix invariance: future bars cannot alter previously emitted signals/regimes.
        for end in (1, 20, 21, 40, 60, 119, 120):
            partial = build_signals(bars[:end])
            if partial['regime'] != a['regime'][:end] or partial['migration'] != a['migration'][:end] or partial['rejection'] != a['rejection'][:end]:
                raise AssertionError(f'{day}: A proxy look-ahead at prefix {end}')
            if refined(bars[:end]) != b[:end]:
                raise AssertionError(f'{day}: B proxy look-ahead at prefix {end}')
            prefix_checks += 2
        diagnostics.update(a['diagnostics'])
        c_migration = [(0, 0, row[1] if a['regime'][i] == row[1] else 0) for i, row in enumerate(b)]
        c_rejection = [(0, 0, row[1] if a['rejection'][i][0] == row[1] else 0) for i, row in enumerate(b)]
        variants = (a['migration'], a['rejection'], b, c_migration, c_rejection)
        for name, signals, slot in zip(names, variants, (0, 0, 1, 2, 2)):
            result = engine.simulate(bars, signals, slot)
            result['date'] = day
            result['net_usd'] = result['net_usd']
            results[name].append(result)
    summary = {name: summarize(rows) for name, rows in results.items()}
    monthly = {}
    for month in sorted({day[:7] for day in days}):
        monthly[month] = {name: summarize([r for r in rows if r['date'].startswith(month)]) for name, rows in results.items()}
    report = {
        'status': 'exploratory_ohlcv_profile_proxy_not_fabio_reproduction',
        'source': 'MultiAlphas public ES/NQ/MNQ 1-minute OHLCV sample',
        'source_url': 'https://multialphas.com/en/tools/free-futures-data/',
        'date_range': [days[0], days[-1]], 'sessions': len(days),
        'session': '09:30-11:30 America/New_York', 'bars_per_session': 120,
        'execution': {'instrument': 'MNQ', 'contracts': 1, 'point_value_usd': 2.0,
                      'round_trip_fee_usd': 1.50, 'slippage_points_per_side': 0.25,
                      'stop_points': engine.STOP, 'target_points': engine.TARGET,
                      'max_holding_bars': 15, 'stop_first_if_both_touched': True},
        'profile_proxy': {'price_assignment': 'entire 1-minute bar volume assigned to rounded typical price (H+L+C)/3',
                          'bin_points': BIN, 'value_area_fraction': VALUE_AREA,
                          'profile_lookback_bars': WINDOW, 'migration_compare': 'prior 10 bars vs recent 10 bars',
                          'minimum_shift_points': MIN_SHIFT,
                          'rejection': 'sweep prior 20-bar value-area edge, close back inside, candle direction and volume >= prior 20-bar median',
                          'limitations': ['not true volume-at-price; intra-bar traded price distribution unavailable',
                                         'no aggressor-side delta, bid/ask, footprint, BBO, depth or queue',
                                         'cannot validate passive absorption or execution speed',
                                         'engineering hypotheses, not Fabio proprietary rules']},
        'summary': summary, 'monthly': monthly, 'diagnostics': dict(diagnostics),
        'cost_stress_additional_round_trip_cost_usd': {name: cost_stress(rows) for name, rows in results.items()},
        'session_bootstrap_5000': {name: session_bootstrap(rows) for name, rows in results.items()},
        'prefix_invariance_checks': prefix_checks,
        'chronology': 'same 132-session sample as B research; exploratory in-sample proxy, not independent holdout or prospective forward test',
        'session_results': {name: [{'date': row['date'], 'trades': row['trades'], 'net_usd': row['net_usd']} for row in rows] for name, rows in results.items()},
        'ledgers': results,
    }
    OUT.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({'status': report['status'], 'sessions': len(days), 'prefix_invariance_checks': prefix_checks,
                      'diagnostics': dict(diagnostics), 'summary': summary, 'output': str(OUT)}, indent=2))

if __name__ == '__main__':
    main()
