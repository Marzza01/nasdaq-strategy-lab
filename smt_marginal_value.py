"""Event-level diagnostic for the marginal value of the existing SMT confirmation."""
from __future__ import annotations
import json, pathlib, random, statistics
from collections import Counter, defaultdict
import backtest as engine
from fede_smt_full_sample import load_rth, to_bars
from mnq_multiday import refined
from smt_replay import smt

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / 'reports' / 'smt_marginal_value_132.json'
WINDOW = 5


def classify_signal(side: int, divergences: list[int], index: int, window: int = WINDOW) -> tuple[bool, str]:
    if side not in (-1, 1):
        raise ValueError('side must be -1 or 1')
    if index < 0 or index >= len(divergences):
        raise IndexError('signal index outside divergence series')
    recent = [value for value in divergences[max(0, index-window+1):index+1] if value]
    if not recent:
        return False, 'no_recent_smt'
    if recent[-1] == side:
        return True, 'confirmed'
    return False, 'opposite_smt'


def simulate_event(bars: list[dict], index: int, side: int) -> dict | None:
    """Score one candidate independently; overlapping event outcomes are allowed."""
    if side not in (-1, 1):
        raise ValueError('side must be -1 or 1')
    if index < 0 or index >= len(bars):
        raise IndexError('signal index outside bars')
    if index >= len(bars) - 1:
        return None
    entry_index = index + 1
    entry = bars[entry_index]['o'] + side * engine.SLIP
    stop = entry - side * engine.STOP
    target = entry + side * engine.TARGET
    last_index = min(entry_index + 15, len(bars))
    exit_index = None
    for q in range(entry_index, last_index):
        bar = bars[q]
        stop_hit = bar['l'] <= stop if side == 1 else bar['h'] >= stop
        target_hit = bar['h'] >= target if side == 1 else bar['l'] <= target
        if stop_hit:
            raw = min(stop, bar['o']) if side == 1 else max(stop, bar['o'])
            reason = 'stop'
            exit_index = q
            break
        if target_hit:
            raw = target
            reason = 'target'
            exit_index = q
            break
    if exit_index is None:
        exit_index = last_index - 1
        raw = bars[exit_index]['c']
        reason = 'time_or_session'
    exit_price = raw - side * engine.SLIP
    net = (exit_price - entry) * side * engine.POINT - engine.COST
    return {
        'signal': bars[index]['t'].isoformat(),
        'entry': bars[entry_index]['t'].isoformat(),
        'exit': bars[exit_index]['t'].isoformat(),
        'side': side,
        'net': round(net, 2),
        'reason': reason,
    }


def summarize(events: list[dict]) -> dict:
    values = [float(e['net']) for e in events]
    wins = [x for x in values if x > 0]
    losses = [x for x in values if x < 0]
    gross_win = sum(wins)
    gross_loss = -sum(losses)
    return {
        'events': len(values), 'wins': len(wins), 'losses': len(losses),
        'breakeven': len(values)-len(wins)-len(losses),
        'win_rate_pct': round(len(wins)/len(values)*100, 2) if values else None,
        'profit_factor': round(gross_win/gross_loss, 3) if gross_loss else None,
        'net_usd': round(sum(values), 2),
        'mean_per_event_usd': round(statistics.mean(values), 2) if values else None,
        'median_per_event_usd': round(statistics.median(values), 2) if values else None,
        'best_event_usd': round(max(values), 2) if values else None,
        'worst_event_usd': round(min(values), 2) if values else None,
        'exit_reasons': dict(Counter(e['reason'] for e in events)),
    }


def session_cluster_bootstrap(by_session: dict[str, dict[str, list[float]]], runs=2000, seed=20261128) -> dict:
    days = sorted(by_session)
    rng = random.Random(seed)
    differences = []
    for _ in range(runs):
        sample = rng.choices(days, k=len(days))
        accepted = [x for day in sample for x in by_session[day]['accepted']]
        rejected = [x for day in sample for x in by_session[day]['rejected']]
        if accepted and rejected:
            differences.append(statistics.mean(accepted) - statistics.mean(rejected))
    differences.sort()
    if not differences:
        return {'runs': runs, 'valid_runs': 0, 'seed': seed}
    n = len(differences)
    return {
        'runs': runs, 'valid_runs': n, 'seed': seed,
        'accepted_minus_rejected_mean_p05': round(differences[int(.05*(n-1))], 3),
        'accepted_minus_rejected_mean_p50': round(differences[int(.50*(n-1))], 3),
        'accepted_minus_rejected_mean_p95': round(differences[int(.95*(n-1))], 3),
        'fraction_positive': round(sum(x > 0 for x in differences)/n, 3),
    }


def main():
    engine.POINT = 2.0
    engine.COST = 1.50
    engine.SLIP = 0.25
    frames = load_rth()
    days = sorted(frames['MNQ']['session'].unique())
    results = {}
    for model_name in ('base_B', 'refined_B'):
        groups = {'accepted': [], 'rejected': []}
        by_session = {day: {'accepted': [], 'rejected': []} for day in days}
        by_direction = {direction: {'accepted': [], 'rejected': []} for direction in ('long', 'short')}
        by_month = defaultdict(lambda: {'accepted': [], 'rejected': []})
        reason_counts = Counter()
        for day in days:
            es = to_bars(frames['ES'].loc[frames['ES']['session'] == day])
            nq = to_bars(frames['NQ'].loc[frames['NQ']['session'] == day])
            mnq = to_bars(frames['MNQ'].loc[frames['MNQ']['session'] == day])
            divergence = smt(nq, es)
            signals = engine.signals(mnq) if model_name == 'base_B' else refined(mnq)
            for index, signal in enumerate(signals):
                side = int(signal[1])
                if not side:
                    continue
                accepted, reason = classify_signal(side, divergence, index)
                outcome = simulate_event(mnq, index, side)
                if outcome is None:
                    reason_counts['unexecutable_last_bar'] += 1
                    continue
                outcome.update(date=day, accepted_by_smt=accepted, smt_classification=reason)
                group = 'accepted' if accepted else 'rejected'
                groups[group].append(outcome)
                by_session[day][group].append(outcome['net'])
                by_direction['long' if side == 1 else 'short'][group].append(outcome)
                by_month[day[:7]][group].append(outcome)
                reason_counts[reason] += 1
        accepted = groups['accepted']
        rejected = groups['rejected']
        accepted_daily = [sum(x['accepted']) for x in by_session.values() if x['accepted']]
        rejected_daily = [sum(x['rejected']) for x in by_session.values() if x['rejected']]
        results[model_name] = {
            'accepted': summarize(accepted),
            'rejected': summarize(rejected),
            'accepted_active_sessions': len(accepted_daily),
            'rejected_active_sessions': len(rejected_daily),
            'accepted_mean_net_per_active_session_usd': round(statistics.mean(accepted_daily), 2) if accepted_daily else None,
            'rejected_mean_net_per_active_session_usd': round(statistics.mean(rejected_daily), 2) if rejected_daily else None,
            'session_cluster_bootstrap_difference': session_cluster_bootstrap(by_session),
            'by_direction': {direction: {group: summarize(events) for group, events in values.items()} for direction, values in by_direction.items()},
            'by_month': {month: {group: summarize(events) for group, events in values.items()} for month, values in sorted(by_month.items())},
            'classification_counts': dict(reason_counts),
            'event_ledgers': groups,
        }
    report = {
        'status': 'diagnostic_event_level_not_portfolio_backtest',
        'sessions': len(days), 'date_range': [days[0], days[-1]],
        'execution': {'instrument': 'MNQ', 'contracts': 1, 'point_value_usd': 2.0,
                      'round_trip_fee_usd': 1.50, 'slippage_points_per_side': 0.25,
                      'stop_points': engine.STOP, 'target_points': engine.TARGET,
                      'max_holding_bars': 15},
        'filter': {'source_markets': ['NQ', 'ES'], 'lookback_bars': 10,
                   'confirmation_window_bars': WINDOW,
                   'rule': 'most recent nonzero SMT divergence in current/prior four bars must match candidate direction'},
        'interpretation': [
            'Each raw candidate signal is simulated independently using the same next-bar entry and exit assumptions.',
            'Candidate events can overlap; these results are not an executable portfolio or additive account P&L.',
            'The accepted/rejected comparison is descriptive and clustered by session in the bootstrap; it is not a future-performance probability.',
            'All candidates, including rejected signals, are scored to estimate marginal filter selectivity without changing the strategy.'
        ],
        'results': results,
    }
    OUT.write_text(json.dumps(report, indent=2), encoding='utf-8')
    for name, result in results.items():
        print(name, json.dumps({k: v for k, v in result.items() if k != 'event_ledgers'}, indent=2))
    print('OUTPUT', OUT)

if __name__ == '__main__':
    main()
