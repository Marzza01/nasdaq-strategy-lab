import unittest,tempfile,pathlib,json
from datetime import datetime,timezone
from campaign_paper import CampaignPaper
class CampaignTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=pathlib.Path(self.tmp.name)/'books.json'
    def start(self,d,**kw):return CampaignPaper(self.path,d,**kw)
    def tick(self,p,d,price=100):
        ns=int(datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp())*10**9
        p.feed(ns,price,1,1,0)
    def position(self,p,k='A'):
        p.positions[k]=dict(side=1,entry=100,ns=p.last,signal_minute=p.minute-1)
    def test_carry_balance_and_peak(self):
        p=self.start('2026-11-09');self.tick(p,'2026-11-09');self.position(p)
        p.check_risk(p.last,115);p.close('A',p.last,110,'test')
        p.finish()
        q=self.start('2026-11-10')
        self.assertEqual(q.opening['A'],25190)
        self.assertEqual(q.peaks['A'],25290)
        self.assertEqual(q.opening['B'],25000)
    def test_daily_reset_and_trailing_permanent(self):
        p=self.start('2026-11-09',daily_loss=100,trailing_loss=250)
        self.tick(p,'2026-11-09');self.position(p,'A');self.position(p,'B')
        p.check_risk(p.last,120)
        p.check_risk(p.last,105)
        self.assertEqual(p.halted['A']['reason'],'trailing_loss')
        p.positions['C']=dict(side=-1,entry=100,ns=p.last,signal_minute=p.minute-1)
        p.check_risk(p.last,105)
        self.assertEqual(p.halted['C']['reason'],'daily_loss')
        p.finish()
        q=self.start('2026-11-10',daily_loss=100,trailing_loss=250)
        self.assertEqual(q.halted['A']['reason'],'trailing_loss')
        self.assertIsNone(q.halted['C'])
        self.assertEqual(q.opening['C'],24890)
    def test_interrupted_refused(self):
        self.start('2026-11-09')
        with self.assertRaisesRegex(ValueError,'unfinished'):self.start('2026-11-10')
    def test_duplicate_and_config(self):
        p=self.start('2026-11-09');self.tick(p,'2026-11-09');p.finish()
        with self.assertRaisesRegex(ValueError,'duplicate'):self.start('2026-11-09')
        with self.assertRaisesRegex(ValueError,'configuration'):self.start('2026-11-10',point=2)
    def test_wrong_date_and_empty(self):
        p=self.start('2026-11-09')
        with self.assertRaises(ValueError):self.tick(p,'2026-11-10')
        with self.assertRaises(ValueError):p.finish()

