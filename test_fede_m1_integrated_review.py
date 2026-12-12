import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_m1_integrated_review import review,verify,export
from fede_2026_bound_context_review import digest
from test_fede_2026_m1_session_opening_context import ExpandedOpeningTests

class IntegratedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ExpandedOpeningTests.setUpClass()
        c=ExpandedOpeningTests
        cls.args=dict(output=c.output,prefix_rows=c.rows,record_id=c.rid)
        cls.history=c.history
        cls.local=review(**cls.args)
    def test_local_identity_and_abstention(self):
        r=self.local;s=r["sections"]
        self.assertEqual(r["identity"]["record_id"],self.args["record_id"])
        self.assertEqual(r["source_conditions"],s["core"]["source_conditions"])
        self.assertEqual(r["source_conditions"],s["abstention"]["source_condition_states"])
        self.assertIn("account_and_session_context_missing",s["abstention"]["missing_declarations"])
        self.assertEqual(r["status"],"abstain_or_review")
        self.assertFalse(r["execution_authorized"])
        self.assertEqual(r["section_sha256"],{k:digest(v) for k,v in s.items()})
    def test_expanded_context(self):
        r=review(**self.args,htf_history=self.history);s=r["sections"]
        self.assertEqual(r["identity"]["history_sha256"],self.history["payload_sha256"])
        self.assertEqual(len(s["bias_htf_smt"]["payload"]["htf_expanded"]),8)
        self.assertIn("period_trigger_context",s["core"])
        self.assertEqual(s["abstention"]["opening_diagnostic_scope"],"bound_current_session")
        self.assertEqual(r["source_conditions"],self.local["source_conditions"])
    def test_optional_geometry(self):
        p=self.local["sections"]["structure"]["payload"]
        l=p["liquidity"][0];z=p["poi"][0]
        r=review(**self.args,liquidity_poi=dict(liquidity_id=l["reference_id"],poi_id=z["reference_id"]),block_pivot_id=l["reference_id"])
        self.assertEqual(r["missing_optional_geometry"],["opposing_fvg_overlap"])
        self.assertEqual(r["sections"]["liquidity_poi"]["liquidity"],l)
        self.assertFalse(r["sections"]["block_geometry"]["execution_authorized"])
        self.assertEqual(r["source_conditions"],self.local["source_conditions"])
    def test_guards(self):
        for patch in (dict(record_id="bad"),dict(prefix_rows=self.args["prefix_rows"][:-1]),dict(block_pivot_id="bad"),dict(selection={})):
            with self.assertRaises(ValueError):review(**dict(self.args,**patch))
    def test_reproduce_and_export(self):
        import json
        self.assertTrue(verify(result=self.local,**self.args))
        bad=deepcopy(self.local);bad["status"]="changed"
        with self.assertRaises(ValueError):verify(result=bad,**self.args)
        with TemporaryDirectory() as t:
            p=Path(t)/"review.json"
            r=export(p,**self.args)
            self.assertEqual(json.loads(p.read_text(encoding="utf-8")),r)
            with self.assertRaises(FileExistsError):export(p,**self.args)



    def test_declared_objective_risk(self):
        from test_fede_2026_m1_objective_risk_binding import ObjectiveBindingTests
        f=ObjectiveBindingTests()
        try:
            f.setUp()
            r=review(**f.args)
            s=r["sections"]
            self.assertEqual(s["objective_risk"]["objective_declaration_sha256"],s["abstention"]["objective_declaration_sha256"])
            self.assertIsNotNone(s["abstention"]["declared_economics"])
            self.assertFalse(r["execution_authorized"])
            bad=deepcopy(f.args);bad["selection"]["final_level_id"]="foreign"
            with self.assertRaises(ValueError):review(**bad)
        finally:f.doCleanups()
