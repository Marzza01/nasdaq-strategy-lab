import json
import unittest
from datetime import datetime,timedelta,timezone
from fede_2026_asia_pm_poi_30m import build,PUBLIC,PRIVATE,inspect
from fede_2026_asia_pm_prior_htf import session_zones,ObservedHistory

ORIGIN=datetime(2026,8,2,22,tzinfo=timezone.utc)

def bar(i,h,l,c):
    return {"timestamp":ORIGIN+timedelta(minutes=i),"open":c,"high":h,"low":l,"close":c}

class POI30mTests(unittest.TestCase):
    def test_no_partial_thirty_minute_bucket(self):
        bars=[bar(i,101,99,100) if i<60 else bar(i,104,103,104) for i in range(90)]
        self.assertEqual(session_zones(bars[:89],30),[])
        z=session_zones(bars,30)
        self.assertEqual(len(z),1)
        self.assertEqual((z[0]["formed"],z[0]["lower"],z[0]["upper"]),(ORIGIN+timedelta(minutes=90),101,103))

    def test_contact_availability_and_late_zone(self):
        bars=[bar(i,104,103,104) for i in range(8)]
        bars[2]=bar(2,104,101,104)
        bars[4]=bar(4,104,101,104)
        bars[5]=bar(5,104,101,104)
        history=ObservedHistory({b["timestamp"]:b for b in bars})
        z={"tf":30,"direction":1,"formed":ORIGIN+timedelta(minutes=3),"lower":100,"upper":102}
        late=dict(z,formed=ORIGIN+timedelta(minutes=5))
        future=dict(z,formed=ORIGIN+timedelta(minutes=7))
        contacts,post,after=inspect(bars,[z,late,future],history,1,4,6,1)
        self.assertEqual(len(contacts),1)
        self.assertEqual(contacts[0]["first_contact"],5)
        self.assertEqual(contacts[0]["first_contact_after_formation"],5)
        self.assertTrue(contacts[0]["decision_close_beyond_near_edge"])
        self.assertFalse(contacts[0]["far_edge_by_decision"])
        self.assertEqual(len(post),1)
        self.assertEqual(len(after),1)
        self.assertEqual(after[0]["first_contact"],6)
        self.assertEqual(inspect(bars[:6],[z,late,future],history,1,4,6,1),(contacts,post,after))

    def test_reproduce_and_preserve_archive(self):
        r,days=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(days,json.loads(PRIVATE.read_text(encoding="utf-8")))
        c=r["counts"]
        self.assertEqual((c["dates"],c["inversions"],c["prior_full_dates"]),(132,2573,128))
        self.assertEqual((c["with_30m_run_contact"],c["with_30m_postformation_contact"],c["new_run_contact"],c["new_postformation_contact"]),(1191,1104,6,10))
        for k,v in r["by_archived_link"]["linked"].items():
            self.assertEqual(c[k],v+r["by_archived_link"]["unlinked"][k])
        for day in days:
            for row in day["records"]:
                self.assertIsNone(row["selected_poi"])
                self.assertIsNone(row["selected_model"])
                self.assertFalse(row["execution_authorized"])
                for z in row["run_contacts_30m"]:
                    self.assertLessEqual(z["first_contact"],row["decision"])
                for z in row["late_formed_contacts_separate"]:
                    self.assertLess(row["created"],z["first_contact"])
                    self.assertLessEqual(z["first_contact"],row["decision"])
        self.assertFalse(r["reaction_rule_confirmed"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
