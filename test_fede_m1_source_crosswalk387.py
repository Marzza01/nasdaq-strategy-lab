import unittest
from copy import deepcopy
from fede_m1_source_crosswalk387 import build,bind_rules,GROUPS,matrix_rows,MATRIX,anchor_index,TRANSCRIPT,PUBLIC,digest,json
class Crosswalk387Tests(unittest.TestCase):
    def test_frozen_crosswalk(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual((len(r["reviewed_rules"]),r["mapped_parameters"],len(r["matrix_rows"])),(18,39,28))
        self.assertEqual(r["matrix_status_changes"],0)
        self.assertFalse(r["source_fidelity_certified"])
        self.assertTrue(all(not x["source_rule_certified"] for x in r["reviewed_rules"]))
    def test_unmapped_spec_rejected(self):
        g=deepcopy(GROUPS);g["policy"]["new_rule"]=True
        with self.assertRaises(ValueError):bind_rules(g)
    def test_missing_anchor_and_matrix_row_rejected(self):
        with self.assertRaises(ValueError):anchor_index(TRANSCRIPT.read_text(encoding="utf-8").replace("[00:19:46]","[removed]"))
        s=MATRIX.read_text(encoding="utf-8")
        row=next(l for l in s.splitlines() if l.startswith("|") and "BLOCKED_SOURCE" in l)
        with self.assertRaises(ValueError):matrix_rows(s.replace(row,""))
