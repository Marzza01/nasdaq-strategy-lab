"""Candidate SMT interpretation transcribed from an unofficial third-party setup note.
Not an authoritative Fede rule; kept separate from the frozen baseline."""
from __future__ import annotations
import json, pathlib, statistics
from collections import Counter
import backtest as engine
from fede_smt_full_sample import load_rth, to_bars
from smt_replay import smt, filtered
from smt_marginal_value import classify_signal, simulate_event, summarize, session_cluster_bootstrap

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / 'reports' / 'smt_direction_candidate_132.json'
LOOKBACK = 10


def candidate_smt(nq, es):
    if len(nq) != len(es) or any(a['t'] != b['t'] for a, b in zip(nq, es)):
        raise ValueError('unaligned markets')
    out = []
    for i, (n, e) in enumerate(zip(nq, es)):
        if i < LOOKBACK:
            out.append(0)
            continue
        pn, pe = nq[i-LOOKBACK:i], es[i-LOOKBACK:i]
        # Candidate convention from an unofficial public setup summary:
        # long = ES takes a lower low while NQ holds; short = NQ takes a higher high while ES holds.
        bull = e['l'] < min(x['l'] for x in pe) and n['l'] >= min(x['l'] for x in pn)
        bear = n['h'] > max(x['h'] for x in pn) and e['h'] <= max(x['h'] for x in pe)
        out.append(1 if bull and not bear else -1 if bear and not bull else 0)
    return out


def main():
    engine.POINT, engine.COST, engine.SLIP = 2.0, 1.50, 0.25
    frames = load_rth()
    days = sorted(frames['MNQ']['session'].unique())
    report = {'status': 'candidate_interpretation_exploratory_not_official_rule',
              'source_note': 'Unofficial third-party Scribd setup summary; user has not confirmed this as Fede-authored or authoritative.',
              'source_url': 'https://es.scribd.com/document/1072909286/Setup-a-Fede-Esses',
              'candidate_definition': {'long': 'ES makes lower low; NQ does not', 'short': 'NQ makes higher high; ES does not', 'lookback_bars': LOOKBACK, 'confirmation_window': 5},
              'comparison': {}, 'sessions': len(days), 'date_range': [days[0], days[-1]],
              'execution': {'instrument': 'MNQ', 'contracts': 1, 'point_value_usd': 2, 'round_trip_fee_usd': 1.5, 'slippage_points_per_side': .25, 'stop_points': engine.STOP, 'target_points': engine.TARGET}}
    for name in ('base_B', 'refined_B'):
        groups = {'accepted': [], 'rejected': []}
        by_session = {day: {'accepted': [], 'rejected': []} for day in days}
        by_direction = {'long': {'accepted': [], 'rejected': []}, 'short': {'accepted': [], 'rejected': []}}
        counts = Counter()
        for day in days:
            es = to_bars(frames['ES'].loc[frames['ES']['session'] == day])
            nq = to_bars(frames['NQ'].loc[frames['NQ']['session'] == day])
            mnq = to_bars(frames['MNQ'].loc[frames['MNQ']['session'] == day])
            candidate = candidate_smt(nq, es)
            base = engine.signals(mnq) if name == 'base_B' else __import__('mnq_multiday').refined(mnq)
            for i, sig in enumerate(base):
                side = int(sig[1])
                if not side:
                    continue
                accepted, reason = classify_signal(side, candidate, i)
                outcome = simulate_event(mnq, i, side)
                if outcome is None:
                    counts['unexecutable_last_bar'] += 1
                    continue
                group = 'accepted' if accepted else 'rejected'
                outcome.update(date=day, direction='long' if side == 1 else 'short', classification=reason)
                groups[group].append(outcome)
                by_session[day][group].append(outcome['net'])
                by_direction[outcome['direction']][group].append(outcome)
                counts[reason] += 1
        report['comparison'][name] = {
            'accepted': summarize(groups['accepted']), 'rejected': summarize(groups['rejected']),
            'by_direction': {d: {g: summarize(v) for g, v in gr.items()} for d, gr in by_direction.items()},
            'session_cluster_bootstrap_difference': session_cluster_bootstrap(by_session),
            'classification_counts': dict(counts), 'event_ledgers': groups}
    OUT.write_text(json.dumps(report, indent=2), encoding='utf-8')
    for model, res in report['comparison'].items():
        print(model, json.dumps({k: v for k, v in res.items() if k != 'event_ledgers'}, indent=2))
    print('OUTPUT', OUT)

if __name__ == '__main__':
    main()
