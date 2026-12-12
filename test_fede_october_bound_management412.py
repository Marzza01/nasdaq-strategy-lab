import unittest
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from fede_october_bound_management412 import geometry,review,verify,view

START=datetime(2026,10,9,13,30,tzinfo=timezone.utc)
def stamp(i):return (START+timedelta(seconds=i)).isoformat()
def tape():
    # 15s initial bearish FVG formed at 30, first bullish midpoint at 60.
    # 30s bearish FVG formed at 120, close beyond upper at 180.
    data=[(125,130,120,125),(125,128,120,122),(100,105,98,100),(100,119,99,116),
          (116,118,110,115),(115,117,110,112),(112,113,100,101),(101,103,95,96),
          (96,99,90,95),(95,99,91,97),(97,114,95,113),(113,116,110,115),
          (115,119,111,118),(118,121,115,120),(120,123,117,122),(122,125,119,124)]
    return dict(instrument="MNQ",feed_id="synthetic",provenance="synthetic_test",cadence_seconds=15,start=stamp(0),cut=stamp(240),
        bars=[dict(timestamp=stamp(i*15),open_ticks=o,high_ticks=h,low_ticks=l,close_ticks=c) for i,(o,h,l,c) in enumerate(data)])
def packet():
    t=tape()
    initial=dict(kind="ifvg",cadence_seconds=15,formation_bar=stamp(30),criterion="midpoint_close")
    confirm=dict(kind="ifvg",cadence_seconds=30,formation_bar=stamp(120),criterion="far_close")
    z=geometry(t,START+timedelta(seconds=181),1,confirm)
    def event(i,kind,**extra):return dict(id=str(i),kind=kind,at=stamp(i),known_at=stamp(i),evidence_ref="fixture",**extra)
    m=dict(instrument="MNQ",side=1,cut=t["cut"],plan=dict(known_at=stamp(0),evidence_ref="fixture",initial_stop_ticks=80,
       trade_budget_usd=100,daily_budget_usd=200,prior_daily_loss_usd=0,exit_fee_per_contract_usd=1,slippage_ticks=1),
       events=[event(61,"entry",price_ticks=116,contracts=1,fee_usd=1,confirmation_id=None),
         event(181,"confirmation",basis="30s_ifvg",reference_id=z["reference_id"]),
         event(182,"entry",price_ticks=115,contracts=1,fee_usd=1,confirmation_id="181")])
    return dict(tape=t,management=m,initial_selection=initial,confirmations={"181":confirm},stops={})
class BoundTests(unittest.TestCase):
    def test_link(self):
        q=packet();r=review(q);self.assertTrue(verify(q,r))
        self.assertEqual(r["initial"]["observed_at"],stamp(60))
        self.assertEqual(r["bindings"]["181"]["observed_at"],stamp(180))
        self.assertTrue(r["bindings"]["181"]["derived_cadence"])
        self.assertFalse(r["execution_authorized"])
    def test_wrong_reference_and_future(self):
        q=packet();q["management"]["events"][1]["reference_id"]="foreign"
        with self.assertRaisesRegex(ValueError,"identity"):review(q)
        q=packet();q["management"]["events"][1].update(at=stamp(179),known_at=stamp(179))
        with self.assertRaises(ValueError):review(q)
    def test_partial_aggregate(self):
        rows,_,_=view(tape(),START+timedelta(seconds=179),30)
        self.assertEqual(len(rows),5)
    def test_structure_and_support(self):
        t=tape()
        sel=dict(kind="protected_reference",cadence_seconds=15,break_pivot_bar=stamp(60),protected_pivot_bar=stamp(120),width=1)
        # 60s bar high 118 is not a strict pivot (prior high 119).
        with self.assertRaises(ValueError):geometry(t,START+timedelta(seconds=240),1,sel)
    def test_wrong_tape(self):
        q=packet();q["tape"]["instrument"]="NQ"
        with self.assertRaises(ValueError):review(q)

    def test_protected_stop_binding(self):
        q=packet();t=q["tape"]
        sel=dict(kind="protected_reference",cadence_seconds=15,break_pivot_bar=stamp(45),protected_pivot_bar=stamp(120),width=1)
        z=geometry(t,START+timedelta(seconds=226),1,sel)
        self.assertEqual(z["protected_level_ticks"],90)
        self.assertEqual(z["observed_at"],stamp(210))
        def event(i,kind,**extra):return dict(id=str(i),kind=kind,at=stamp(i),known_at=stamp(i),evidence_ref="fixture",**extra)
        q["management"]["events"] += [event(226,"confirmation",basis="protected_reference",reference_id=z["reference_id"]),
            event(227,"stop",stop_ticks=89,protected_reference=z["reference_id"],confirmation_id="226")]
        q["confirmations"]["226"]=sel;q["stops"]["227"]=sel
        r=review(q)
        self.assertEqual(r["bindings"]["227"]["protected_level_ticks"],90)
        self.assertEqual(r["accounting"]["timeline"][-1]["stop_ticks"],89)
        q["management"]["events"][-1]["stop_ticks"]=90
        with self.assertRaisesRegex(ValueError,"not adverse"):review(q)
    def test_support_reaction_and_breach(self):
        t=tape();data=[(95,100,94,99),(100,110,99,109),(108,112,105,110),(110,112,103,108),(108,114,106,113),(113,115,99,101)]
        t["bars"]=[dict(timestamp=stamp(i*15),open_ticks=o,high_ticks=h,low_ticks=l,close_ticks=c) for i,(o,h,l,c) in enumerate(data)]
        t["cut"]=stamp(90);sel=dict(kind="support_fvg",cadence_seconds=15,formation_bar=stamp(30))
        r=geometry(t,START+timedelta(seconds=60),1,sel)
        self.assertTrue(r["same_bar_contact_reaction"])
        self.assertEqual(r["observed_at"],stamp(60))
        later=geometry(t,START+timedelta(seconds=75),1,sel)
        self.assertEqual(r["reference_id"],later["reference_id"])
        with self.assertRaisesRegex(ValueError,"crossed"):geometry(t,START+timedelta(seconds=90),1,sel)
    def test_reference_changes_with_prefix(self):
        q=packet();q["tape"]["bars"][0]["open_ticks"]=124
        with self.assertRaisesRegex(ValueError,"identity"):review(q)
