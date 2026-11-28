import unittest
import pandas as pd
from market_data_audit import audit_frame, audit_frames


def sample_frame(day='2026-05-26'):
    local = pd.date_range(f'{day} 09:30', periods=120, freq='min', tz='America/New_York')
    ts = local.tz_convert('UTC')
    base = 20000.0
    return pd.DataFrame({
        'timestamp': ts,
        'open': [base] * 120,
        'high': [base + .25] * 120,
        'low': [base - .25] * 120,
        'close': [base] * 120,
        'volume': [100] * 120,
    })


class MarketDataAuditTests(unittest.TestCase):
    def test_valid_symbol_and_complete_session(self):
        frame, summary = audit_frame('MNQ', sample_frame())
        self.assertEqual(len(frame), 120)
        self.assertEqual(summary['complete_rth_sessions'], ['2026-05-26'])

    def test_requires_explicit_timezone(self):
        frame = sample_frame()
        frame['timestamp'] = frame['timestamp'].dt.tz_localize(None)
        with self.assertRaisesRegex(ValueError, 'explicit timezone'):
            audit_frame('MNQ', frame)

    def test_rejects_duplicate_timestamps(self):
        frame = sample_frame()
        frame.loc[1, 'timestamp'] = frame.loc[0, 'timestamp']
        with self.assertRaisesRegex(ValueError, 'duplicate timestamps'):
            audit_frame('MNQ', frame)

    def test_rejects_unsorted_timestamps(self):
        frame = sample_frame()
        frame.loc[[0, 1], :] = frame.loc[[1, 0], :].to_numpy()
        with self.assertRaisesRegex(ValueError, 'not sorted'):
            audit_frame('MNQ', frame)

    def test_rejects_invalid_ohlc(self):
        frame = sample_frame()
        frame.loc[0, 'low'] = 20001
        with self.assertRaisesRegex(ValueError, 'invalid OHLCV'):
            audit_frame('MNQ', frame)

    def test_rejects_negative_volume(self):
        frame = sample_frame()
        frame.loc[0, 'volume'] = -1
        with self.assertRaisesRegex(ValueError, 'invalid OHLCV'):
            audit_frame('MNQ', frame)

    def test_rejects_off_tick_prices(self):
        frame = sample_frame()
        frame.loc[0, 'close'] = 20000.1
        with self.assertRaisesRegex(ValueError, 'off .* tick grid'):
            audit_frame('MNQ', frame)

    def test_rejects_missing_columns(self):
        frame = sample_frame().drop(columns=['volume'])
        with self.assertRaisesRegex(ValueError, 'missing columns'):
            audit_frame('MNQ', frame)

    def test_requires_three_synchronized_symbols(self):
        frames = {s: sample_frame() for s in ('ES', 'NQ', 'MNQ')}
        report = audit_frames(frames)
        self.assertEqual(report['common_complete_sessions'], 1)
        self.assertEqual(report['aligned_rth_bars_per_symbol'], 120)

    def test_rejects_misaligned_session_sets(self):
        frames = {s: sample_frame() for s in ('ES', 'NQ', 'MNQ')}
        frames['ES'] = frames['ES'].iloc[:-1].copy()
        with self.assertRaisesRegex(ValueError, 'session sets differ'):
            audit_frames(frames)

    def test_rejects_misaligned_timestamps_inside_complete_session(self):
        frames = {s: sample_frame() for s in ('ES', 'NQ', 'MNQ')}
        frames['NQ'].loc[:, 'timestamp'] += pd.Timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError, 'timestamps not aligned'):
            audit_frames(frames)

    def test_rejects_empty_session_sample(self):
        frames = {s: sample_frame().iloc[:60].copy() for s in ('ES', 'NQ', 'MNQ')}
        with self.assertRaisesRegex(ValueError, 'no common complete'):
            audit_frames(frames)

if __name__ == '__main__':
    unittest.main()
