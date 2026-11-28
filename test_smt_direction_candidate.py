import unittest
from smt_direction_candidate import candidate_smt


def bars(lows, highs):
    return [{'t': i, 'l': lo, 'h': hi} for i, (lo, hi) in enumerate(zip(lows, highs))]

class CandidateSmtDirectionTests(unittest.TestCase):
    def test_long_es_sweeps_low_nq_holds(self):
        nq = bars([10]*11, [20]*11)
        es = bars([10]*10+[9], [20]*11)
        self.assertEqual(candidate_smt(nq, es)[-1], 1)

    def test_short_nq_sweeps_high_es_holds(self):
        nq = bars([10]*11, [20]*10+[21])
        es = bars([10]*11, [20]*11)
        self.assertEqual(candidate_smt(nq, es)[-1], -1)

    def test_no_divergence_returns_zero(self):
        nq = bars([10]*11, [20]*11)
        es = bars([10]*11, [20]*11)
        self.assertEqual(candidate_smt(nq, es)[-1], 0)

    def test_requires_aligned_timestamps(self):
        nq = bars([10]*11, [20]*11)
        es = bars([10]*11, [20]*11)
        es[-1]['t'] = 99
        with self.assertRaisesRegex(ValueError, 'unaligned'):
            candidate_smt(nq, es)

if __name__ == '__main__':
    unittest.main()
