import unittest
from datetime import timedelta
from copy import deepcopy
from fede_2026_m3_synthetic_bridge import prepare,run,geometry,STEP
from fede_2026_synthetic_pipeline import _prepare_for_cadence,path_digest
from fede_2026_bound_context_review import context_identity,budget_binding
from fede_2026_risk_position_review import review_plan
from fede_2026_opportunity_ledger_review import bounds
from fede_b2026_bracket_replay import Bar
from test_fede_2026_synthetic_pipeline import fixture

def case(side=1,session="NY_AM",comparator="strict_close"):
    a=fixture("M3",session,side);q=a["context_packet"];ctx=q["context"];l=q["ledger_inputs"]
    cut=ctx["as_of"]+STEP;ctx["as_of"]=l["as_of"]=cut
    for c in l["coverage"]:c["end"]=c["known_at"]=cut
    _,h=context_identity(ctx)
    q["budget_scope"]=budget_binding(context=ctx,ledger_inputs=l,known_at=cut,evidence_ref="synthetic",all_account_instruments=True)
    for v in list(q["conditions"].values())+[q["trigger_coverage"]]:v.update(context_sha256=h,available_at=cut)
    a["plan"].update(context_sha256=h,known_at=cut)
    r=review_plan(context_packet=q,plan=a["plan"])
    a["target"].update(context_sha256=h,risk_plan_sha256=r["risk_plan_sha256"],known_at=cut)
    start,end=bounds(ctx["day"],session)
    prefix=[Bar(start+i*STEP,100,101,99,100) for i in range((cut-start)//STEP)]
    # Opposing gap created on third of final four candles; inversion on last.
    values=[(104,105,103,104),(103,104,100,101),(100,101,99,100),(100,105,99,104 if comparator=="strict_close" else 102)]
    for i,(o,hi,lo,c) in enumerate(values):
        if side==-1:o,hi,lo,c=200-o,200-lo,200-hi,200-c
        j=len(prefix)-4+i;prefix[j]=Bar(prefix[j].start,o,hi,lo,c)
    base=_prepare_for_cadence(context_packet=q,plan=a["plan"],target=a["target"],seconds=30)
    management=dict(base_frozen_sha256=base["frozen_sha256"],known_at=cut,evidence_ref="synthetic",
       partials=[dict(price=100+side*3,contracts=1)],be_trigger=100+side*3)
    trigger=dict(context_sha256=h,prefix_sha256=path_digest(prefix),feed_id=ctx["feed_id"],instrument="MNQ",
       kind="synthetic_control",seconds=30,formation_index=len(prefix)-2,comparator=comparator,known_at=cut,evidence_ref="synthetic")
    args=dict(context_packet=q,plan=a["plan"],target=a["target"],prefix=prefix,trigger=trigger,management=management)
    p=prepare(**args)
    bars=[Bar(cut+i*STEP,100,101,99,100) for i in range((end-cut)//STEP)]
    bars[1]=Bar(bars[1].start,100,104 if side==1 else 101,96 if side==-1 else 99,100)
    bars[2]=Bar(bars[2].start,100+side*3,104 if side==1 else 100,100 if side==1 else 96,100)
    args.update(native_sha256=p["native_sha256"],bars=bars,path_binding=dict(native_sha256=p["native_sha256"],feed_id=ctx["feed_id"],
      instrument="MNQ",path_sha256=path_digest(bars),kind="synthetic_control",seconds=30,known_at=end,evidence_ref="synthetic"))
    return args

def refreeze(a):
    p=prepare(**{k:a[k] for k in ("context_packet","plan","target","prefix","trigger","management")})
    a["native_sha256"]=a["path_binding"]["native_sha256"]=p["native_sha256"]
    return p

class NativeTests(unittest.TestCase):
    def test_both_sessions_directions_and_half_minute_be(self):
        for s in ("NY_AM","ASIA_PM"):
            for d in (-1,1):
                a=case(d,s);r=run(**a);self.assertEqual(r["status"],"synthetic_scenario_complete")
                n=r["numerical_result"];self.assertEqual(n["bar_seconds"],30)
                self.assertEqual([x["reason"] for x in n["fills"]],["partial","break_even_stop"])
                self.assertEqual(n["be_activation_at"],a["bars"][2].start.isoformat())
                self.assertEqual(n["net_usd_exact"],"-5/2")
                self.assertFalse(r["source_trigger_adjudicated"])
    def test_wick_vs_close(self):
        a=case(comparator="wick");p=refreeze(a)
        self.assertIsNone(p["frozen"]["selected_geometry"]["strict_close_observed"])
        self.assertTrue(run(**a)["synthetic_slot_consumed"])
        a["trigger"]["comparator"]="strict_close";refreeze(a)
        self.assertIn("selected_comparator_not_observed_at_cut",run(**a)["blockers"])
    def test_missing_prefix_and_missing_path(self):
        a=case();a["prefix"].pop(1);a["trigger"]["prefix_sha256"]=path_digest(a["prefix"])
        with self.assertRaisesRegex(ValueError,"coverage"):refreeze(a)
        a=case();a["bars"].pop();a["path_binding"]["path_sha256"]=path_digest(a["bars"])
        with self.assertRaisesRegex(ValueError,"coverage"):run(**a)
    def test_wrong_cadence_or_feed(self):
        a=case();a["path_binding"]["seconds"]=60
        with self.assertRaisesRegex(ValueError,"cadence"):run(**a)
        a=case();a["trigger"]["feed_id"]="other"
        with self.assertRaisesRegex(ValueError,"identity"):refreeze(a)
    def test_future_prefix_and_changed_geometry(self):
        a=case();a["trigger"]["known_at"]+=STEP
        with self.assertRaisesRegex(ValueError,"cutoff"):refreeze(a)
        a=case();a["trigger"]["comparator"]="wick"
        with self.assertRaisesRegex(ValueError,"Frozen"):run(**a)
    def test_historical_never_replayed(self):
        a=case();a["path_binding"]["kind"]="historical";self.assertIsNone(run(**a)["numerical_result"])
        a=case();a["trigger"]["kind"]="historical"
        with self.assertRaisesRegex(ValueError,"provenance"):refreeze(a)
    def test_immutability_and_old_route_stays_blocked(self):
        a=case();b=deepcopy(a);r=run(**a);self.assertEqual(a,b);self.assertFalse(r["execution_authorized"])
        from fede_2026_synthetic_pipeline import prepare as legacy_prepare
        self.assertIn("native_trigger_execution_bridge_unavailable",legacy_prepare(**{k:a[k] for k in ("context_packet","plan","target")})["frozen"]["blockers"])
    def test_no_fill_and_stop_first(self):
        a=case();b=a["bars"][0];a["bars"][0]=Bar(b.start,100.25,101,99,100)
        a["path_binding"]["path_sha256"]=path_digest(a["bars"])
        self.assertEqual(run(**a)["status"],"synthetic_no_fill")
        a=case();b=a["bars"][1];a["bars"][1]=Bar(b.start,100,111,94,100)
        a["path_binding"]["path_sha256"]=path_digest(a["bars"])
        r=run(**a)["numerical_result"]
        self.assertEqual([x["reason"] for x in r["fills"]],["stop"])
        self.assertEqual(len(r["ambiguous_stop_favorable_bars"]),1)
    def test_unavailable_coverage_and_wrong_direction(self):
        a=case();a["context_packet"]["trigger_coverage"]["value"]="unavailable"
        base=_prepare_for_cadence(**{k:a[k] for k in ("context_packet","plan","target")},seconds=30)
        a["management"]["base_frozen_sha256"]=base["frozen_sha256"];refreeze(a)
        self.assertIsNone(run(**a)["numerical_result"])
        a=case();a["trigger"]["formation_index"]=0;refreeze(a)
        self.assertIn("selected_comparator_not_observed_at_cut",run(**a)["blockers"])
    def test_noncontiguous_equal_length_and_early_path(self):
        a=case();b=a["bars"][1];a["bars"][1]=Bar(b.start+STEP,b.open,b.high,b.low,b.close)
        a["path_binding"]["path_sha256"]=path_digest(a["bars"])
        with self.assertRaisesRegex(ValueError,"Noncontiguous"):run(**a)
        a=case();a["path_binding"]["known_at"]-=STEP
        with self.assertRaisesRegex(ValueError,"availability"):run(**a)
