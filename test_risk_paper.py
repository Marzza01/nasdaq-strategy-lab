import unittest
from unittest.mock import patch
from risk_paper import RiskPaper
from multi_paper import MultiPaper
class RiskPaperTests(unittest.TestCase):
    def position(self,p,k='A',entry=100,side=1):
        p.positions[k]=dict(side=side,entry=entry,ns=1,signal_minute=0)
    def test_open_loss_halts_only_affected_book(self):
        p=RiskPaper(daily_loss=100);self.position(p)
        p.check_risk(2,95)
        self.assertEqual(p.halted['A']['reason'],'daily_loss')
        self.assertIsNone(p.positions['A']);self.assertIsNone(p.halted['B'])
        self.assertAlmostEqual(p.realized['A'],-110)
    def test_trailing_from_unrealized_peak(self):
        p=RiskPaper(trailing_loss=100);self.position(p)
        p.check_risk(2,110);p.check_risk(3,104)
        self.assertEqual(p.halted['A']['reason'],'trailing_loss')
    def test_block_halted_and_reserve(self):
        p=RiskPaper();p.halted['A']={'reason':'daily_loss'};p.realized['B']=-200
        with patch.object(MultiPaper,'close_bar',return_value=dict(A=1,B=1,C=1)):
            self.assertEqual(p.close_bar(),dict(A=0,B=0,C=1))
    def test_gap_overshoot(self):
        p=RiskPaper();self.position(p);p.feed(2,60,1,1,0)
        self.assertEqual(p.halted['A']['reason'],'daily_loss')
        self.assertLess(p.realized['A'],-500)
    def test_invalid_limits(self):
        with self.assertRaises(ValueError):RiskPaper(daily_loss=0)
    def test_no_implicit_session_reset(self):
        p=RiskPaper();p.feed(1,100,1,1,0)
        with self.assertRaises(ValueError):p.feed(86400000000001,100,1,1,0)

