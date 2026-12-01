import unittest
import pandas as pd
from fede_b2026_expanded_economic_sensitivity import select_first
class ExpandedSelectionTest(unittest.TestCase):
    def test_first_without_outcome_selection_and_ties(self):
        d=pd.DataFrame([("a","d","w","1","eligible"),("b","d","w","2","eligible"),("c","d","x","1","eligible"),("e","d","x","1","eligible"),("f","d","y","0","cross_or_outside_window"),("g","d","y","1","eligible")],columns=["event_id","trading_date","window","available_at","status"])
        self.assertEqual(set(select_first(d)),{"a","g"})

