import unittest,tempfile
from pathlib import Path
from datetime import datetime,timedelta
from copy import deepcopy
from fede_live_observer_store import ObserverStore
from fede_m1_evidence_store import M1EvidenceStore
from fede_2026_bound_context_review import context_identity
from fede_2026_model_review_contract import observer_m1_review
from test_fede_live_observer_store import CFG
from test_fede_live_observer import row

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.parent=Path(self.tmp.name)/"observer.db";self.path=self.parent.with_name("review.db")
        with ObserverStore(self.parent,**CFG) as s:
            for i in range(239):s.ingest(row(s.observer,i))
            for i,prices in enumerate([(400,404,396,400),(410,414,408,412),(420,424,418,422),
                    (422,425,402,420),(420,422,398,400),(400,404,396,400)],239):
                output=s.ingest(row(s.observer,i,prices))["output"]
                records=observer_m1_review(output,prefix_rows=s.observer.rows)
                if records:break
            self.assertTrue(records);r=records[0];oid=r["record_id"]
            self.anchor=dict(observer_seq=s.count,observer_row_hash=s.head)
            c=next(c for o in output["payload"]["observations"] for c in o["candidate_geometry"] if c["record_id"]==oid)
            side=c["identity"]["side"];cut=datetime.fromisoformat(r["decision_cut"])
            context=dict(account_scope="synthetic",instrument="MNQ",feed_id="fixture",day=CFG["day"],
                session=CFG["session"],as_of=cut,model="M1",opportunity_id=oid,trigger_seconds=60)
            _,h=context_identity(context)
            packet=dict(context=context,ledger_inputs=dict(day=CFG["day"],session=CFG["session"],
                as_of=cut,events=[],coverage=[]))
            plan=dict(context_sha256=h,known_at=cut,equity_usd="10000",risk_percent="0.5",side=side,
                entry_reference=100,initial_stop=100-side*5,contracts=4,entry_fee_per_contract="0.75",
                exit_fee_per_contract="0.75",entry_slippage_ticks=1,exit_slippage_ticks=1,evidence_ref="synthetic")
            self.risk=dict(**self.anchor,record_id=oid,context_packet=packet,plan=plan)
            self.receipt=datetime.fromisoformat(output["payload"]["received_at"])
            self.output=output
    def position(self,r):
        q=deepcopy(self.risk);ctx=q["context_packet"]["context"];side=q["plan"]["side"];oid=q["record_id"]
        rr=r["result"]["declared_risk_review"];entry=self.receipt+timedelta(seconds=2)
        asof=entry+timedelta(seconds=60)
        pos=dict(as_of=asof,side=side,order=dict(type="market",requested_at=self.receipt+timedelta(seconds=1),
            limit_price=None,contracts=4,evidence_ref="synthetic"),
            entry_fill=dict(at=entry,known_at=entry,price=100,contracts=4,commission_usd="3",evidence_ref="synthetic"),
            exit_fills=[],plan=dict(initial_stop=100-side*5,final_target=100+side*10,
            intermediate=100+side*4,known_at=self.receipt,evidence_ref="synthetic"),events={})
        binding=dict(risk_plan_sha256=rr["risk_plan_sha256"],budget_snapshot_sha256=rr["budget_snapshot_sha256"],
            trade_id="synthetic-trade",known_at=entry,evidence_ref="synthetic")
        scope=dict(account_scope="synthetic",contract=CFG["contract"],feed_id="fixture",record_id=oid,
            observer_payload_sha256=self.output["payload_sha256"],trade_id="synthetic-trade",known_at=entry,evidence_ref="synthetic")
        report=dict(trade_id="synthetic-trade",opportunity_id=oid,event_at=entry,known_at=entry,evidence_ref="synthetic")
        events=[dict(opportunity_id=oid,model="M1",state=state,event_at=t,known_at=t,evidence_ref="synthetic")
            for state,t in (("observed",ctx["as_of"]-timedelta(seconds=1)),("available",ctx["as_of"]),("taken",entry))]
        post=dict(day=CFG["day"],session=CFG["session"],as_of=asof,events=events,coverage=[],execution_reports=[report])
        return dict(q,position=pos,position_binding=binding,position_scope=scope,post_ledger_inputs=post)
    def test_reopen_duplicate_and_position_progress(self):
        with ObserverStore(self.parent,**CFG) as s,M1EvidenceStore(self.path,s) as e:
            before=s.status()
            a=e.save(kind="risk",expected_head=None,**self.risk)
            self.assertEqual(a,e.save(kind="risk",expected_head=a["row_hash"],**self.risk))
            with self.assertRaisesRegex(ValueError,"Stale"):e.save(kind="risk",expected_head=None,**self.risk)
            p=self.position(a)
            b=e.save(kind="position",expected_head=a["row_hash"],**p)
            closed=deepcopy(p);pos=closed["position"];side=pos["side"]
            t=pos["as_of"]+timedelta(seconds=1)
            pos["as_of"]=t;closed["post_ledger_inputs"]["as_of"]=t
            pos["exit_fills"]=[dict(at=t,known_at=t,price=100+side*10,contracts=4,commission_usd="3",evidence_ref="synthetic")]
            c=e.save(kind="position",expected_head=b["row_hash"],**closed)
            self.assertTrue(c["result"]["reported_budget_consumed"])
            self.assertEqual(c["result"]["position_reconciliation"]["position_review"]["reported_remaining_contracts"],0)
            bad=deepcopy(p);bad["position"]["as_of"]=t+timedelta(seconds=1)
            bad["post_ledger_inputs"]["as_of"]=bad["position"]["as_of"]
            with self.assertRaisesRegex(ValueError,"Prior exit"):e.save(kind="position",expected_head=c["row_hash"],**bad)
            self.assertEqual(s.status(),before)
            history=e.history()
        with ObserverStore(self.parent,**CFG) as s,M1EvidenceStore(self.path,s) as e:
            self.assertEqual(history,e.history())
            self.assertEqual(len(history),3)
    def test_tamper_and_anchor(self):
        with ObserverStore(self.parent,**CFG) as s,M1EvidenceStore(self.path,s) as e:
            with self.assertRaisesRegex(ValueError,"anchor mismatch"):
                e.save(kind="risk",expected_head=None,**dict(self.risk,observer_row_hash="wrong"))
            a=e.save(kind="risk",expected_head=None,**self.risk)
            e.db.execute("UPDATE evidence SET result='{}' WHERE seq=1")
            with self.assertRaisesRegex(ValueError,"chain mismatch"):e.history()
        with ObserverStore(self.parent,**CFG) as s:
            with self.assertRaisesRegex(ValueError,"chain mismatch"):M1EvidenceStore(self.path,s)
    def test_position_requires_prior_risk(self):
        with ObserverStore(self.parent,**CFG) as s,M1EvidenceStore(self.path,s) as e:
            a=e.save(kind="risk",expected_head=None,**self.risk)
            p=self.position(a)
            with M1EvidenceStore(self.path.with_name("other.db"),s) as empty:
                with self.assertRaisesRegex(ValueError,"Persist exact risk"):empty.save(kind="position",expected_head=None,**p)
                self.assertEqual(empty.history(),[])

    def test_observer_advances_and_stale_reader(self):
        with ObserverStore(self.parent,**CFG) as s,M1EvidenceStore(self.path,s) as e:
            a=e.save(kind="risk",expected_head=None,**self.risk)
            with ObserverStore(self.parent,**CFG) as other:
                other.ingest(row(other.observer,other.count))
            with self.assertRaisesRegex(ValueError,"Observer changed"):
                e.history()
        with ObserverStore(self.parent,**CFG) as s,M1EvidenceStore(self.path,s) as e:
            self.assertEqual(e.history(),[a])
            self.assertEqual(s.count,self.anchor["observer_seq"]+1)
            s.db.execute("UPDATE observer_events SET output='{}' WHERE seq=1")
            with self.assertRaisesRegex(ValueError,"anchor chain changed"):e.history()

    def test_missing_tail_detected(self):
        with ObserverStore(self.parent,**CFG) as s,M1EvidenceStore(self.path,s) as e:
            a=e.save(kind="risk",expected_head=None,**self.risk)
            e.save(kind="position",expected_head=a["row_hash"],**self.position(a))
            e.db.execute("DELETE FROM evidence WHERE seq=2")
            with self.assertRaisesRegex(ValueError,"checkpoint mismatch"):e.history()
