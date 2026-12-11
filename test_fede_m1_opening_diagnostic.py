import unittest,json
from fede_m1_opening_diagnostic import sequence,select,MANIFEST,pair_failures

class DiagnosticTests(unittest.TestCase):
    def test_frozen_selection(self):
        rows=json.loads(MANIFEST.read_text(encoding="utf-8"))["rows"]
        a=[r for _,r in select(rows)]
        self.assertEqual(len(a),8)
        self.assertEqual(len({r["day"] for r in a}),4)
        self.assertTrue(all(r["day"]>"2026-09-17" for r in a))
        self.assertEqual(a,[r for _,r in select(list(reversed(rows)))])
    def test_empty_and_missing(self):
        self.assertEqual(sequence({})["category"],"missing_expanded_context")
        ctx=dict(opening_liquidity=dict(references=[]),opening_poi=dict(zones=[]),opening_sequence=dict(pairs=[]))
        self.assertEqual(sequence(dict(expanded_opening_context=ctx))["category"],"no_opening_penetration_or_poi_contact")
        ctx["opening_liquidity"]["references"]=[dict(penetration_phase="at_or_after_open")]
        self.assertEqual(sequence(dict(expanded_opening_context=ctx))["category"],"no_opening_poi_contact")
    def test_pair_attribution(self):
        p=dict(valid_at_contact=True,penetration_vs_contact="after",first_departure_bar=None,
            triggers=dict(first_strict_close=dict(weak_bar_order=False,poi_formed_by_trigger_bar_start=True,
                poi_not_invalidated_through_trigger=True,penetration_vs_trigger="before",contact_vs_trigger="before",departure_vs_trigger="unobserved")))
        self.assertEqual(pair_failures(p),["contact_precedes_penetration","departure_unobserved"])
        p["triggers"]["first_strict_close"]["weak_bar_order"]=True
        self.assertEqual(pair_failures(p),[])
