import unittest
from fede_m1_offline_sequence_audit import audit_candidate

def row(refs=(),zones=(),pairs=()):
    return dict(record_id="r",expanded_opening_context=dict(
        opening_liquidity=dict(references=list(refs)),opening_poi=dict(zones=list(zones)),opening_sequence=dict(pairs=list(pairs))))
def decision(exclusions):
    return dict(record_id="r",exclusions=exclusions)
class AuditTests(unittest.TestCase):
    def test_absent_opening_geometry(self):
        r=audit_candidate(row(),decision(["opening_sequence_missing"]))
        self.assertTrue(r["sequence_only"])
        self.assertEqual(r["diagnostic"]["category"],"no_opening_penetration_or_poi_contact")
        r=audit_candidate(row(refs=[dict(penetration_phase="at_or_after_open")]),decision(["opening_sequence_missing","htf_context_insufficient"]))
        self.assertFalse(r["sequence_only"])
        self.assertEqual(r["diagnostic"]["category"],"no_opening_poi_contact")
    def test_weak_pair_cannot_be_excluded(self):
        r=row([dict(penetration_phase="at_or_after_open")],[dict(opening_contact_bar="t")],
              [dict(triggers=dict(first_strict_close=dict(weak_bar_order=True)))])
        with self.assertRaises(ValueError):audit_candidate(r,decision(["opening_sequence_missing"]))
        self.assertFalse(audit_candidate(r,decision([]))["sequence_excluded"])
