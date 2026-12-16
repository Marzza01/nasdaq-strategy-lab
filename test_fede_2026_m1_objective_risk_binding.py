import unittest
from copy import deepcopy
from datetime import timedelta
from fede_2026_m1_objective_risk_binding import review_objective_risk,reconcile_objective_position
from fede_2026_model_review_contract import observer_m1_review,review_observer_m1_risk
from fede_live_observer_store import ObserverStore
from test_fede_live_observer_store import CFG
import test_fede_m1_evidence_store as fixtures

class ObjectiveBindingTests(unittest.TestCase):
    def setUp(self):
        from unittest.mock import patch
        original=fixtures.row
        def row_with_objectives(o,i,prices=None):
            # Isolated completed extrema on the warmup prefix, both directions.
            special={20:(400,404,340,400),40:(400,460,396,400),
                     60:(400,404,360,400),80:(400,440,396,400)}
            if i in special:return original(o,i,special[i])
            return original(o,i) if prices is None else original(o,i,prices)
        self.fixture=fixtures.EvidenceTests()
        with patch.object(fixtures,"row",side_effect=row_with_objectives):
            self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        f=self.fixture
        with ObserverStore(f.parent,**CFG) as s:self.rows=deepcopy(s.observer.rows)
        self.args={k:deepcopy(f.risk[k]) for k in ("record_id","context_packet","plan")}
        self.args.update(output=f.output,prefix_rows=self.rows)
        r=next(r for r in observer_m1_review(f.output,prefix_rows=self.rows) if r["record_id"]==f.risk["record_id"])
        self.cut=self.args["context_packet"]["context"]["as_of"]
        trigger=next(k for k,v in r["objective_ladders"].items() if v is not None and v["cut"]==self.cut.isoformat())
        levels=r["objective_ladders"][trigger]["levels"]
        self.assertTrue(levels)
        self.levels=levels
        plan=self.args["plan"];side=plan["side"];entry=self.rows[-1]["close_ticks"]/4
        plan.update(entry_reference=entry,initial_stop=entry-side*5)
        pre=review_observer_m1_risk(**self.args)
        selection=dict(record_id=self.args["record_id"],observer_payload_sha256=f.output["payload_sha256"],
            risk_plan_sha256=pre["declared_risk_review"]["risk_plan_sha256"],history_sha256=None,
            trigger=trigger,final_level_id=levels[-1]["level_id"],
            intermediate_level_id=levels[0]["level_id"] if len(levels)>1 else None,
            contextual_dol_level_id=levels[-1]["level_id"],known_at=self.cut,evidence_ref="synthetic")
        self.args["selection"]=selection

    def test_bound_risk_and_position(self):
        pre=review_objective_risk(**self.args)
        roles=pre["objective_declaration"]["roles"]
        self.assertGreater(roles["final"]["planned_entry_distance_ticks"],0)
        self.assertFalse(pre["execution_authorized"])
        self.assertFalse(pre["break_even_authorized"])
        f=self.fixture
        f.risk["plan"]=self.args["plan"]
        p=f.position({"result":pre})
        position=p["position"];position["entry_fill"]["price"]=self.args["plan"]["entry_reference"]
        position["plan"].update(initial_stop=self.args["plan"]["initial_stop"],
            final_target=roles["final"]["price_ticks"]/4,
            intermediate=roles["intermediate"]["price_ticks"]/4 if roles["intermediate"] else None)
        args=dict(self.args,objective_binding_sha256=pre["objective_declaration_sha256"],
            **{k:p[k] for k in ("position","position_binding","position_scope","post_ledger_inputs")})
        result=reconcile_objective_position(**args)
        self.assertTrue(result["reported_budget_consumed"])
        self.assertFalse(result["execution_authorized"])
        bad=deepcopy(args);bad["position"]["plan"]["final_target"]+=self.args["plan"]["side"]*.25
        with self.assertRaisesRegex(ValueError,"objectives differ"):reconcile_objective_position(**bad)
        bad=deepcopy(args);bad["objective_binding_sha256"]="different"
        with self.assertRaisesRegex(ValueError,"binding mismatch"):reconcile_objective_position(**bad)
        bad=deepcopy(args);bad["position"]["plan"]["known_at"]=bad["position"]["order"]["requested_at"]+timedelta(microseconds=1)
        with self.assertRaisesRegex(ValueError,"unavailable by order"):reconcile_objective_position(**bad)

    def test_reject_changed_declaration(self):
        for k,v in (("record_id","foreign"),("history_sha256","wrong"),("risk_plan_sha256","wrong"),
            ("final_level_id","foreign"),("known_at",self.cut+timedelta(seconds=1)),
            ("intermediate_level_id",self.args["selection"]["final_level_id"])):
            bad=deepcopy(self.args);bad["selection"][k]=v
            with self.subTest(k=k),self.assertRaises(ValueError):review_objective_risk(**bad)


    def test_durable_objective_position_and_backup(self):
        self.check_durable_objective_position_and_backup()

    def test_durable_offset_position_and_backup(self):
        self.args["selection"].update(final_target_offset_ticks=-1,intermediate_level_id=None)
        self.check_durable_objective_position_and_backup()

    def check_durable_objective_position_and_backup(self):
        from fede_m1_evidence_store import M1EvidenceStore
        from fede_m1_evidence_backup import backup,restore,NAMES
        f=self.fixture
        risk={**f.anchor,**{k:v for k,v in self.args.items() if k not in ("output","prefix_rows")}}
        plain={k:v for k,v in risk.items() if k!="selection"}
        with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as e:
            a=e.save(kind="risk",expected_head=None,**plain)
            b=e.save(kind="objective_risk",expected_head=a["row_hash"],**risk)
            self.assertEqual(b,e.save(kind="objective_risk",expected_head=b["row_hash"],**risk))
            pre=b["result"];roles=pre["objective_declaration"]["roles"]
            f.risk["plan"]=self.args["plan"]
            p=f.position({"result":pre});pos=p["position"]
            pos["entry_fill"]["price"]=self.args["plan"]["entry_reference"]
            pos["plan"].update(initial_stop=self.args["plan"]["initial_stop"],
                final_target=pre["objective_declaration"].get("final_tp",roles["final"])["price_ticks"]/4,
                intermediate=roles["intermediate"]["price_ticks"]/4 if roles["intermediate"] else None)
            args=dict(risk,objective_binding_sha256=pre["objective_declaration_sha256"],
                **{k:p[k] for k in ("position","position_binding","position_scope","post_ledger_inputs")})
            legacy={k:v for k,v in args.items() if k not in ("selection","objective_binding_sha256")}
            with self.assertRaisesRegex(ValueError,"Objective-bound position required"):
                e.save(kind="position",expected_head=b["row_hash"],**legacy)
            bad=deepcopy(args);bad["objective_binding_sha256"]="wrong"
            with self.assertRaisesRegex(ValueError,"Persisted objective binding"):
                e.save(kind="objective_position",expected_head=b["row_hash"],**bad)
            if "final_tp" in pre["objective_declaration"]:
                bad=deepcopy(args);bad["position"]["plan"]["final_target"]=roles["final"]["price_ticks"]/4
                with self.assertRaisesRegex(ValueError,"objectives differ"):
                    e.save(kind="objective_position",expected_head=b["row_hash"],**bad)
            c=e.save(kind="objective_position",expected_head=b["row_hash"],**args)
            if "final_tp" in pre["objective_declaration"]:
                changed=deepcopy(args);changed["selection"]["final_target_offset_ticks"]=-2
                with self.assertRaisesRegex(ValueError,"Persist exact objective risk"):
                    e.save(kind="objective_position",expected_head=c["row_hash"],**changed)
            closed=deepcopy(args);pos=closed["position"]
            t=pos["as_of"]+timedelta(seconds=1)
            pos["as_of"]=t;closed["post_ledger_inputs"]["as_of"]=t
            pos["exit_fills"]=[dict(at=t,known_at=t,price=pos["plan"]["final_target"],
                contracts=4,commission_usd="3",evidence_ref="synthetic")]
            d=e.save(kind="objective_position",expected_head=c["row_hash"],**closed)
            self.assertEqual(d["result"]["position_reconciliation"]["position_review"]["reported_remaining_contracts"],0)
            self.assertTrue(d["result"]["reported_budget_consumed"])
            history=e.history()
            archive=f.parent.with_name("objectives.zip")
            m=backup(store=e,destination=archive)
            self.assertEqual(m["checkpoint"]["evidence_count"],4)
        dest=f.parent.with_name("restored_objectives")
        self.assertEqual(restore(archive=archive,destination=dest),m)
        with ObserverStore(dest/NAMES[0],**CFG) as o,M1EvidenceStore(dest/NAMES[1],o) as e:
            self.assertEqual(history,e.history())
            self.assertEqual(e.history()[-1]["result"]["objective_declaration_sha256"],pre["objective_declaration_sha256"])
            self.assertFalse(e.history()[-1]["result"]["execution_authorized"])

    def test_declared_offset_geometry(self):
        from fractions import Fraction
        args=deepcopy(self.args);args["selection"]["intermediate_level_id"]=None
        old=review_objective_risk(**args)
        ref=old["objective_declaration"]["roles"]["final"]
        reward=ref["planned_entry_distance_ticks"];side=args["plan"]["side"]
        self.assertNotIn("final_tp",old["objective_declaration"])
        for n,label in ((-1,"before"),(0,"at"),(3,"beyond")):
            args["selection"]["final_target_offset_ticks"]=n
            result=review_objective_risk(**args)
            tp=result["objective_declaration"]["final_tp"]
            self.assertEqual(tp["price_ticks"],ref["price_ticks"]+side*n)
            self.assertEqual(tp["planned_entry_distance_ticks"],reward+n)
            self.assertEqual(tp["relative_to_reference"],label)
            self.assertEqual(result["objective_declaration"]["roles"]["final"],ref)
            self.assertNotEqual(result["objective_declaration_sha256"],old["objective_declaration_sha256"])
            self.assertEqual(Fraction(result["planned_gross_reward_risk_exact"]),Fraction(reward+n,20))
            self.assertEqual(ref["level_id"] in result["objective_geometry"]["inventoried_levels_between_planned_entry_and_tp"],n>0)
            self.assertFalse(result["execution_authorized"])
        for bad in (True,1.5,None,-reward,-reward-1):
            args["selection"]["final_target_offset_ticks"]=bad
            with self.subTest(bad=bad),self.assertRaises(ValueError):review_objective_risk(**args)
        if len(self.levels)>1:
            args["selection"]["intermediate_level_id"]=self.levels[0]["level_id"]
            args["selection"]["final_target_offset_ticks"]=self.levels[0]["distance_ticks"]-self.levels[-1]["distance_ticks"]
            with self.assertRaisesRegex(ValueError,"Intermediate not between"):review_objective_risk(**args)

    def test_structural_stop_binding(self):
        from fede_2026_m1_stop_geometry import from_observer
        args=deepcopy(self.args)
        inv=from_observer(output=args["output"],prefix_rows=args["prefix_rows"],record_id=args["record_id"])
        r=next(r for r in inv["references"] if r["kind"]=="first_wick_observed_at_bar_extreme")
        side=args["plan"]["side"];entry=round(args["plan"]["entry_reference"]*4)
        buffer=max(1,20-side*(entry-r["price_ticks"]))
        args["plan"]["initial_stop"]=(r["price_ticks"]-side*buffer)/4
        pre=review_observer_m1_risk(**{k:v for k,v in args.items() if k!="selection"})
        args["selection"]["risk_plan_sha256"]=pre["declared_risk_review"]["risk_plan_sha256"]
        args["selection"]["stop_reference"]=dict(reference_id=r["reference_id"],buffer_ticks=buffer)
        args["selection"]["final_target_offset_ticks"]=0
        result=review_objective_risk(**args)
        stop=result["objective_declaration"]["structural_stop"]
        self.assertEqual(stop["price_ticks"],round(args["plan"]["initial_stop"]*4))
        self.assertFalse(stop["source_stop_rule_confirmed"])
        self.assertFalse(result["execution_authorized"])
        bad=deepcopy(args);bad["selection"]["stop_reference"]["buffer_ticks"]+=1
        with self.assertRaisesRegex(ValueError,"does not match"):review_objective_risk(**bad)
        bad=deepcopy(args);bad["selection"]["stop_reference"]["reference_id"]="foreign"
        with self.assertRaisesRegex(ValueError,"absent from candidate"):review_objective_risk(**bad)
        # Exercise the existing durable workflow with both declarations bound.
        args["selection"]["final_target_offset_ticks"]=-1
        args["selection"]["intermediate_level_id"]=None
        self.args=args
        self.check_durable_objective_position_and_backup()

    def test_abstention_review_separates_evidence(self):
        from fede_2026_m1_abstention_review import review
        keys=("output","prefix_rows","record_id")
        bare={k:self.args[k] for k in keys}
        x=review(**bare)
        self.assertEqual(len(x["source_condition_states"]),7)
        self.assertEqual(set(x["source_condition_states"].values()),{"unresolved"})
        self.assertIn("risk_plan_missing",x["missing_declarations"])
        self.assertIn("bound_htf_history_missing",x["missing_declarations"])
        self.assertIsNone(x["reported_budget_status"])
        self.assertIsNone(x["declared_economics"])
        full=review(**self.args)
        self.assertEqual(full["status"],"abstain_or_review")
        self.assertIsNotNone(full["objective_declaration_sha256"])
        self.assertNotIn("risk_plan_missing",full["missing_declarations"])
        self.assertIn("structural_stop_declaration_missing",full["missing_declarations"])
        self.assertEqual(full["source_condition_states"],x["source_condition_states"])
        self.assertFalse(full["execution_authorized"])
        self.assertIsNone(full["minimum_source_rr"])
        from fractions import Fraction
        econ=full["declared_economics"]
        self.assertEqual(Fraction(econ["declared_friction_usd_per_contract_exact"]),Fraction(5,2))
        self.assertEqual(Fraction(econ["net_reward_usd_per_contract_exact"]),
            Fraction(econ["gross_reward_usd_per_contract_exact"])-Fraction(5,2))
        bad=deepcopy(self.args);bad["context_packet"]["context"]["opportunity_id"]="foreign"
        with self.assertRaises(ValueError):review(**bad)
        with self.assertRaises(ValueError):review(**bare,selection=self.args["selection"])

    def test_abstention_nonpositive_reward_and_budget(self):
        from fede_2026_m1_abstention_review import review
        args=deepcopy(self.args)
        args["plan"]["contracts"]=100
        args["plan"]["exit_fee_per_contract"]="1000"
        pre=review_observer_m1_risk(**{k:v for k,v in args.items() if k!="selection"})
        args["selection"]["risk_plan_sha256"]=pre["declared_risk_review"]["risk_plan_sha256"]
        x=review(**args)
        self.assertIn("planned_quantity_exceeds_budget",x["reported_review_blockers"])
        self.assertIn("nonpositive_net_reward_under_declared_costs",x["reported_review_blockers"])
        self.assertFalse(x["declared_economics"]["positive_net_reward"])
        self.assertTrue(x["geometry_absence_not_source_rejection"])
        self.assertIsNone(x["minimum_source_rr"])
        self.assertFalse(x["execution_authorized"])

    def test_abstention_reported_consumption_not_source_confirmation(self):
        from fede_2026_m1_abstention_review import review
        args=deepcopy(self.args);ctx=args["context_packet"]
        t=self.cut-timedelta(microseconds=1)
        ctx["conditions"]={"path_clarity":dict(context_sha256=args["plan"]["context_sha256"],
            value="confirmed",available_at=self.cut,evidence_ref="synthetic")}
        ctx["ledger_inputs"]["execution_reports"]=[dict(trade_id="prior-synthetic",
            opportunity_id="other-opportunity",event_at=t,known_at=t,evidence_ref="synthetic")]
        x=review(**args)
        self.assertEqual(x["reported_budget_status"],"consumed_reported")
        self.assertIn("applicable_budget_consumed_reported",x["reported_review_blockers"])
        self.assertEqual(x["manual_condition_evidence"]["path_clarity"]["value"],"confirmed")
        self.assertEqual(x["source_condition_states"]["path_clarity"],"unresolved")
        self.assertFalse(x["source_path_certified"])
        self.assertFalse(x["execution_authorized"])

    def test_expanded_stop_history_persist_and_restore(self):
        from datetime import datetime
        from fede_2026_bound_context_review import digest
        from fede_2026_model_review_contract import htf_history_ranges
        from fede_2026_m1_stop_geometry import from_observer
        from fede_m1_evidence_store import M1EvidenceStore
        from fede_m1_evidence_backup import backup,restore,NAMES
        args=deepcopy(self.args);origin=datetime.fromisoformat(self.rows[0]["start"])
        hp=dict(config_sha256=self.fixture.output["payload"]["config_sha256"],input_kind="synthetic_test",
            feed_id=CFG["feed_id"],contract=CFG["contract"],provenance="synthetic_test",
            available_at=origin.isoformat(),prefix_start=origin.isoformat(),minutes=[])
        for start,end in htf_history_ranges(origin,5):
            for i in range(int((end-start)/timedelta(minutes=1))):
                # Isolated synthetic 15m pivot high and low, both directions.
                hi=500 if i==45 else 404
                lo=300 if i==90 else 396
                hp["minutes"].append([(start+timedelta(minutes=i)).isoformat(),400,hi,lo,400])
        history=dict(payload=hp,payload_sha256=digest(hp))
        base={k:args[k] for k in ("output","prefix_rows","record_id")}
        inv=from_observer(**base,htf_history=history)
        r=next(r for r in inv["references"] if r["kind"]=="first_wick_observed_at_bar_extreme")
        side=args["plan"]["side"];entry=round(args["plan"]["entry_reference"]*4)
        buffer=max(1,20-side*(entry-r["price_ticks"]))
        args["plan"]["initial_stop"]=(r["price_ticks"]-side*buffer)/4
        pre=review_observer_m1_risk(**{k:v for k,v in args.items() if k!="selection"})
        row=next(r for r in observer_m1_review(args["output"],prefix_rows=args["prefix_rows"],htf_history=history) if r["record_id"]==args["record_id"])
        levels=row["objective_ladders"][args["selection"]["trigger"]]["levels"]
        args["selection"].update(history_sha256=history["payload_sha256"],risk_plan_sha256=pre["declared_risk_review"]["risk_plan_sha256"],
            final_level_id=levels[-1]["level_id"],intermediate_level_id=None,contextual_dol_level_id=None,
            stop_reference=dict(scope="bound_current_session",reference_id=r["reference_id"],buffer_ticks=buffer))
        f=self.fixture
        from fede_2026_m1_contextual_dol import from_observer as dol_inventory
        dol=dol_inventory(**base,htf_history=history,trigger=args["selection"]["trigger"])
        ref=next(r for r in dol["references"] if r["kind"]=="swing" and r["direction"]==-side)
        args["selection"]["contextual_dol_reference_id"]=ref["reference_id"]
        saved=dict(f.anchor,**{k:v for k,v in args.items() if k not in ("output","prefix_rows")},htf_history=history)
        archive=f.parent.with_name("expanded_stop.zip")
        with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as e:
            row=e.save(kind="objective_risk",expected_head=None,**saved)
            stop=row["result"]["objective_declaration"]["structural_stop"]
            self.assertEqual(stop["history_sha256"],history["payload_sha256"])
            self.assertEqual(stop["reference"],r)
            self.assertEqual(row["result"]["objective_declaration"]["independent_contextual_dol"]["reference"],ref)
            from fede_m1_stop_attachment import from_store as stop_review, export as stop_export
            import json
            stop_path=f.parent.with_name("expanded_stop_review.json")
            attachment=stop_export(store=e,row_hash=row["row_hash"],destination=stop_path)
            self.assertEqual(json.loads(stop_path.read_bytes()),attachment)
            self.assertEqual(attachment["analysis"]["scope"],"bound_current_session")
            self.assertEqual(attachment["stop_reference"],stop)
            self.assertEqual(attachment["history_sha256"],history["payload_sha256"])
            self.assertTrue(attachment["persisted_record_verified"])
            self.assertFalse(attachment["stop_fill_confirmed"])
            with self.assertRaises(FileExistsError):
                stop_export(store=e,row_hash=row["row_hash"],destination=stop_path)
            self.assertEqual(e.history(),[row])
            m=backup(store=e,destination=archive)
        dest=f.parent.with_name("expanded_stop_restored")
        self.assertEqual(restore(archive=archive,destination=dest),m)
        with ObserverStore(dest/NAMES[0],**CFG) as o,M1EvidenceStore(dest/NAMES[1],o) as e:
            self.assertEqual(e.history(),[row])
            self.assertFalse(e.history()[0]["result"]["execution_authorized"])
            self.assertEqual(stop_review(store=e,row_hash=row["row_hash"]),attachment)

    def test_weekly_dol_position_and_restore(self):
        self.check_period_dol_position_and_restore(daily=False)

    def test_daily_fvg_dol_position_and_restore(self):
        self.check_period_dol_position_and_restore(daily=True)

    def check_period_dol_position_and_restore(self,*,daily):
        from datetime import datetime
        from fede_2026_bound_context_review import digest
        from fede_2026_model_review_contract import htf_history_ranges
        from fede_2026_m1_period_liquidity import from_observer
        from fede_m1_evidence_store import M1EvidenceStore
        from fede_m1_evidence_backup import backup,restore,NAMES
        args=deepcopy(self.args);f=self.fixture;origin=datetime.fromisoformat(self.rows[0]["start"])
        hp=dict(config_sha256=f.output["payload"]["config_sha256"],input_kind="synthetic_test",
            feed_id=CFG["feed_id"],contract=CFG["contract"],provenance="synthetic_test",
            available_at=origin.isoformat(),prefix_start=origin.isoformat(),nominal_prior_weekdays=5 if daily else 10,minutes=[])
        ranges=htf_history_ranges(origin,hp["nominal_prior_weekdays"])
        for j,(start,end) in enumerate(ranges):
            for i in range((end-start)//timedelta(minutes=1)):
                if daily:
                    # Last three completed nominal days create a bullish daily gap.
                    # Current-session data remain independent of that prior-period fixture.
                    offset=40*max(0,min(2,j-(len(ranges)-4))) if j<len(ranges)-1 else 0
                    prices=[400+offset,404+offset,396+offset,400+offset]
                else:prices=[400,500 if i==45 else 404,300 if i==90 else 396,400]
                hp["minutes"].append([(start+timedelta(minutes=i)).isoformat(),*prices])
        history=dict(payload=hp,payload_sha256=digest(hp))
        base={k:args[k] for k in ("output","prefix_rows","record_id")}
        inv=from_observer(**base,htf_history=history,include_reach=True)
        side=args["plan"]["side"]
        if daily:
            ref=next(r for r in inv["references"] if r["kind"]=="daily_fvg" and r["period_dates"]==["2026-09-28","2026-09-29","2026-09-30"])
            self.assertEqual((ref["lower_ticks"],ref["upper_ticks"]),(404,476))
            self.assertEqual(ref["geometry_direction"],1)
            self.assertEqual(ref["reach"]["gap_fill_comparators"]["maximum_threshold_depth_fraction"],"1")
            self.assertFalse(ref["reach"]["source_mitigation_confirmed"])
        else:
            ref=next(r for r in inv["references"] if r["kind"]==("PWH" if side==-1 else "PWL"))
            self.assertEqual(ref["period_dates"],["2026-09-21","2026-09-22","2026-09-23","2026-09-24","2026-09-25"])
        rr=next(r for r in observer_m1_review(**dict(output=args["output"],prefix_rows=args["prefix_rows"],htf_history=history))
            if r["record_id"]==args["record_id"])
        levels=rr["objective_ladders"][args["selection"]["trigger"]]["levels"]
        args["selection"].update(history_sha256=history["payload_sha256"],final_level_id=levels[-1]["level_id"],
            intermediate_level_id=None,contextual_dol_level_id=None,period_dol=dict(reference_id=ref["reference_id"],direction=-side))
        risk=dict(f.anchor,**{k:v for k,v in args.items() if k not in ("output","prefix_rows")},htf_history=history)
        with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as e:
            a=e.save(kind="objective_risk",expected_head=None,**risk)
            pre=a["result"];roles=pre["objective_declaration"]["roles"]
            self.assertEqual(pre["objective_declaration"]["period_contextual_dol"]["reference"],ref)
            f.risk["plan"]=args["plan"];p=f.position(a);pos=p["position"]
            pos["entry_fill"]["price"]=args["plan"]["entry_reference"]
            pos["plan"].update(initial_stop=args["plan"]["initial_stop"],
                final_target=roles["final"]["price_ticks"]/4,intermediate=None)
            q=dict(risk,objective_binding_sha256=pre["objective_declaration_sha256"],
                **{k:p[k] for k in ("position","position_binding","position_scope","post_ledger_inputs")})
            b=e.save(kind="objective_position",expected_head=a["row_hash"],**q)
            saved_rows=[a,b]
            closed=deepcopy(q);pos=closed["position"];t=pos["as_of"]+timedelta(seconds=1)
            if daily:
                partial=deepcopy(q);pp=partial["position"]
                pp["as_of"]=t;partial["post_ledger_inputs"]["as_of"]=t
                pp["exit_fills"]=[dict(at=t,known_at=t,price=pp["plan"]["final_target"],
                    contracts=2,commission_usd="1.5",evidence_ref="synthetic")]
                part=e.save(kind="objective_position",expected_head=b["row_hash"],**partial)
                saved_rows.append(part)
                self.assertEqual(part["result"]["position_reconciliation"]["position_review"]["reported_remaining_contracts"],2)
                self.assertTrue(part["result"]["reported_budget_consumed"])
                closed=deepcopy(partial);pos=closed["position"];t+=timedelta(seconds=1)
            pos["as_of"]=t;closed["post_ledger_inputs"]["as_of"]=t
            pos["exit_fills"].append(dict(at=t,known_at=t,price=pos["plan"]["final_target"],
                contracts=2 if daily else 4,commission_usd="1.5" if daily else "3",evidence_ref="synthetic"))
            c=e.save(kind="objective_position",expected_head=saved_rows[-1]["row_hash"],**closed)
            saved_rows.append(c)
            self.assertTrue(c["result"]["reported_budget_consumed"])
            self.assertEqual(c["result"]["position_reconciliation"]["position_review"]["reported_remaining_contracts"],0)
            archive=f.parent.with_name("daily_dol.zip" if daily else "weekly_dol.zip")
            m=backup(store=e,destination=archive)
            self.assertEqual(m["checkpoint"]["evidence_count"],4 if daily else 3)
        dest=f.parent.with_name("daily_dol_restored" if daily else "weekly_dol_restored")
        self.assertEqual(restore(archive=archive,destination=dest),m)
        with ObserverStore(dest/NAMES[0],**CFG) as o,M1EvidenceStore(dest/NAMES[1],o) as e:
            from fede_live_observer_store import canonical
            recovered=e.history()
            self.assertEqual([x["row_hash"] for x in recovered],[x["row_hash"] for x in saved_rows])
            # save returns native Python results; persisted rows are normalized JSON.
            for saved,restored in zip(saved_rows,recovered):
                self.assertEqual(digest(saved),digest(restored))
                self.assertEqual(canonical(saved),canonical(restored))
            self.assertEqual(recovered[-1]["result"]["objective_risk_review"]["objective_declaration"]["period_contextual_dol"]["reference"],ref)
            self.assertFalse(recovered[-1]["result"]["execution_authorized"])
