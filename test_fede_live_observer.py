import unittest
from datetime import date,timedelta
from copy import deepcopy
from fede_live_observer import Observer
from fede_historical_geometry import events
from fede_2026_frozen_synthetic_cohort import minute_bars
from fede_2026_bound_context_review import digest

def make(session="NY_AM"):
    return Observer(day=date(2026,10,1),session=session,feed_id="fixture",contract="MNQZ2026",input_kind="synthetic_test")
def row(o,i,ohlc=(400,404,396,400)):
    t=o.prefix_start+timedelta(seconds=30*i)
    return dict(start=t,received_at=t+timedelta(seconds=30),open_ticks=ohlc[0],high_ticks=ohlc[1],low_ticks=ohlc[2],close_ticks=ohlc[3],volume=3,feed_id="fixture",contract="MNQZ2026")
def warm(o):
    for i in range(239):o.ingest(row(o,i))
class ObserverTests(unittest.TestCase):
    def test_warmup_cadence_and_geometry(self):
        for session in ("NY_AM","ASIA_PM"):
            o=make(session);warm(o)
            for i,prices in enumerate([(400,404,396,400),(410,414,408,412),(420,424,418,422),(422,425,402,420),(420,422,398,400)],239):
                r=o.ingest(row(o,i,prices));p=r["payload"]
                self.assertEqual(r["payload_sha256"],digest(p))
                self.assertEqual(p["phase"],"observing")
                self.assertEqual([x["cadence"] for x in p["observations"]],[30,60] if i%2 else [30])
                for x in p["observations"]:
                    s=o.bars if x["cadence"]==30 else minute_bars(o.bars)
                    self.assertEqual(x["new_geometry"],[e for e in events(s,x["cadence"]) if e["index"]==len(s)-1])
                    for c in x["candidate_geometry"]:self.assertIsNone(c["selected_model"])
                self.assertFalse(p["execution_authorized"]);self.assertFalse(p["live_feed_connected"])
            self.assertTrue(any(x["candidate_geometry"] for x in p["observations"]))
    def test_gap_duplicate_and_fail_closed(self):
        for i in (0,2):
            o=make();o.ingest(row(o,0))
            with self.assertRaises(ValueError):o.ingest(row(o,i))
            self.assertEqual(len(o.rows),1);self.assertTrue(o.halted)
            with self.assertRaisesRegex(ValueError,"halted"):o.ingest(row(o,1))
    def test_bad_provenance_and_clock(self):
        for k,v in (("contract","MNQH2027"),("feed_id","other"),("volume",0),("low_ticks",500),("received_at",None)):
            o=make();q=row(o,0);q[k]=o.prefix_start if v is None else v
            with self.assertRaises(ValueError):o.ingest(q)
            self.assertEqual(o.rows,[])
    def test_determinism_and_no_future(self):
        a,b=make(),make()
        for i in range(241):
            q=row(a,i);self.assertEqual(a.ingest(q),b.ingest(deepcopy(q)))
        prior=deepcopy(a.rows);b.ingest(row(b,241,(500,510,490,505)))
        self.assertEqual(a.rows,prior);self.assertNotEqual(a.rows,b.rows)
    def test_session_end(self):
        o=make()
        # Test exact boundary using real contiguous ingestion.
        for i in range(420):r=o.ingest(row(o,i))
        self.assertEqual(r["payload"]["phase"],"session_end")
        self.assertEqual(r["payload"]["observations"],[])
        with self.assertRaises(ValueError):o.ingest(row(o,420))
