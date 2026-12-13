import unittest,json
from fede_october_management_lot_reconciliation494 import review,fixture,build,OUT
class LotReconciliationTests(unittest.TestCase):
 def test_reproduce(self):self.assertEqual(build(),json.loads(OUT.read_text(encoding='utf-8')))
 def test_mixed_exit(self):
    for side in (1,-1):
     r=review(fixture(side));x=r['timeline'][-1]
     self.assertEqual(x['realized_net_usd_exact'],'-4')
     self.assertEqual(x['realized_losses_by_exit_event_usd_exact'],'4')
     self.assertEqual(x['realized_losses_by_lot_usd_exact'],'12')
     self.assertEqual(x['within_exit_profit_offset_usd_exact'],'8')
     self.assertEqual(x['paid_fees_usd_exact'],'4')
     self.assertEqual(x['unallocated_entry_fees_usd_exact'],'0')
     self.assertEqual(x['remaining'],0)
 def test_split_exit_invariance(self):
    a=review(fixture())['timeline'][-1];b=review(fixture(split=True))['timeline'][-1]
    self.assertEqual(a['realized_losses_by_lot_usd_exact'],b['realized_losses_by_lot_usd_exact'])
    self.assertEqual(b['realized_losses_by_exit_event_usd_exact'],'12')
 def test_partial_exit(self):
    q=fixture(split=True);q['events']=q['events'][:-1]
    x=review(q)['timeline'][-1]
    self.assertEqual(x['remaining'],2)
    self.assertEqual(x['weighted_entry_ticks_exact'],'120')
    self.assertEqual(x['unallocated_entry_fees_usd_exact'],'1')
 def test_no_execution(self):
    r=review(fixture())
    for k in ('execution_authorized','source_budget_policy_certified','broker_protection_authenticated','trade_signal','backtest_trade','live_order'):self.assertFalse(r[k])
if __name__=='__main__':unittest.main()
