import unittest
from paper_stream import Paper
class PaperTests(unittest.TestCase):
    def test_reject_unclassified(self):
        with self.assertRaises(ValueError):Paper().feed(1,100,2,1,0)
    def test_reject_out_of_order(self):
        p=Paper();p.feed(2,100,1,1,0)
        with self.assertRaises(ValueError):p.feed(1,100,1,1,0)
    def test_gap_halt(self):
        p=Paper();p.feed(1,100,1,1,0)
        with self.assertRaises(ValueError):p.feed(120000000001,100,1,1,0)
    def test_no_trade_without_signal(self):
        p=Paper();p.feed(1,100,1,1,0);p.feed(60000000001,100,1,1,0)
        self.assertEqual(sum(x['trades'] for x in p.finish().values()),0)
if __name__=='__main__':unittest.main()

