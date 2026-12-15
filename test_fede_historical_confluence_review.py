"""Section 553: same received prefix, distinct historical opening references."""
import csv,hashlib,io,json,unittest
from copy import deepcopy
from datetime import date,datetime,time,timedelta,timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile
from fede_historical_confluence_review import review,main,MIN
from fede_killzone_context426 import illustrative_windows
from fede_2026_source_schedule import NY
from fede_local_journal_store import digest,canonical
from fede_structure_liquidity_poi_tool import inventory
from test_fede_structure_liquidity_poi_tool import bars as geometry

def at(d,h,m=0):return datetime.combine(d,time(h,m),NY).astimezone(timezone.utc)
def fixture(d=date(2025,7,3)):
    cut=at(d,9,31);a=at(d,0)
    b=[dict(timestamp=a+i*MIN,known_at=a+(i+1)*MIN,open=100,high=101,low=99,close=100) for i in range((cut-a)//MIN)]
    q2=next(x for x in b if x["timestamp"]==at(d,7,30));q2.update(open=102,high=103)
    b[-1].update(open=101,high=102,close=101)
    return dict(day=d,cut=cut,market=dict(instrument="MNQ",contract="MNQU2025",feed_id="synthetic"),bars=b,windows=illustrative_windows(d))

class ConfluenceTests(unittest.TestCase):
    def test_archived_day20_day30_and_tfo_caption_excerpt(self):
        p=Path(__file__).parent/"Fede/Bootcamp_50_Lessons/BOOTCAMP_50_LECCIONES_TRANSCRIPCIONES_2026-12-07.zip"
        with ZipFile(p) as z:
            idx=list(csv.DictReader(io.StringIO(z.read("00_INDEX/INDICE_50_LECCIONES.csv").decode("utf-8-sig"))))
            for day,vid,vtt,txt in [("20","r9pRDYLd-rY","659754664472d3b84976764a10d6c563608a44874357e4b160348dfe93da8582","dba15a5b0a15c4710bfee7c50db047a4f5c65b186d89dfb81824ba53a5cc7900"),("30","LKD0vQlI1yQ","7b1d3f7c43eab4b18967a6e3ce8d314721bbd5845d22960f21b87e09c68b261c","985b6283ebb3538b7694bdbc9cae4211cbb287cc96b5eff04533d3e778251790")]:
                r=next(x for x in idx if x["day"]==day);self.assertEqual(r["video_id"],vid)
                for k,h in (("vtt_file",vtt),("txt_file",txt)):self.assertEqual(hashlib.sha256(z.read(r[k])).hexdigest(),h)
        p=Path(__file__).parent/"reports/fede_killzone_pivots_primary_caption_review_2026-12-03.json"
        j=json.loads(p.read_text(encoding="utf-8"))
        self.assertEqual(j["source"]["caption_file_sha256"],"95d2690118fe0ac12c1124fb1c426339734ce37cfdeb04c113eff73e257e0c07")
        s=" ".join(x[1] for x in j["segments"]["personal_configuration"] if "00:06:00"<=x[0]<"00:06:36")
        for term in ("desde las 00","New York Midnight Open","ventas","compras","nuestra dirección del día"):self.assertIn(term,s)

    def test_distinct_openings_conflicting_context_no_vote(self):
        q=fixture();before=deepcopy(q);r=review(**q);self.assertEqual(q,before)
        a=r["opening_references"]
        self.assertEqual(a["midnight_open"]["relation"],"above")
        self.assertEqual(a["NY_AM_q2_open"]["relation"],"below")
        self.assertEqual(a["midnight_open"]["anchor_at"],at(q["day"],0).isoformat())
        self.assertEqual(a["NY_AM_q2_open"]["anchor_at"],at(q["day"],7,30).isoformat())
        self.assertIsNone(r["daily_bias_selected"]);self.assertIsNone(r["combined_confluence_score"])
        self.assertFalse(r["applies_to_2026"]);self.assertFalse(r["execution_authorized"])
        self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))

    def test_late_or_missing_open_not_substituted_and_latest_close(self):
        q=fixture();d=q["day"];b=next(x for x in q["bars"] if x["timestamp"]==at(d,7,30))
        b["known_at"]=q["cut"]+MIN;r=review(**q)
        self.assertIsNone(r["opening_references"]["NY_AM_q2_open"]["anchor_bar_known_at"])
        self.assertEqual(r["opening_references"]["midnight_open"]["relation"],"above")
        self.assertEqual(r["quarter_context"]["sessions"]["NY_AM"]["quarters"][1]["state"],"incomplete_coverage")
        b["known_at"]=q["cut"];r=review(**q)
        self.assertEqual(r["opening_references"]["NY_AM_q2_open"]["comparison_known_at"],q["cut"].isoformat())
        q["bars"][-1]["known_at"]=q["cut"]+MIN
        r=review(**q);self.assertIsNone(r["opening_references"]["midnight_open"]["relation"])
        self.assertIsNone(r["opening_references"]["NY_AM_q2_open"]["relation"])

    def test_dst_transition_keeps_midnight_separate(self):
        for d,h in ((date(2025,3,9),5),(date(2025,11,2),4)):
            q=fixture(d);r=review(**q)
            self.assertEqual(r["quarter_status"],"dst_transition_unsupported")
            self.assertIsNone(r["quarter_context"])
            self.assertEqual(datetime.fromisoformat(r["opening_references"]["midnight_open"]["anchor_at"]).hour,h)
            self.assertEqual(r["killzone_status"],"reviewed")

    def test_selected_equilibrium_replayed_at_declared_clock(self):
        q=fixture();a=at(q["day"],9,30);b=geometry()
        b[5].update(low=99);b[7].update(high=107)
        for i,x in enumerate(b):x.update(timestamp=a+i*MIN,known_at=a+(i+1)*MIN)
        q.update(bars=b,cut=a+len(b)*MIN)
        p=inventory(bars=b,cut=q["cut"],timeframes=(1,),widths=(1,))["payload"]
        l,h=next((l,h) for l in p["liquidity"] for h in p["liquidity"] if l["side"]==-1 and h["side"]==1 and l["price"]<h["price"] and l["bar_start"]<h["bar_start"])
        z=next(x for x in p["poi"] if x["side"]==1)
        q["selection"]=dict(selected_at=q["cut"],evidence_ref="fixture",side=1,timeframe=1,width=1,low_id=l["reference_id"],high_id=h["reference_id"],poi_id=z["reference_id"])
        r=review(**q)["equilibrium_selection"]
        self.assertEqual(r["at_selection"],r["at_review"]);self.assertFalse(r["automatic_range_replacement"])
        q["selection"]["selected_at"]=q["cut"]-MIN
        later=review(**q)["equilibrium_selection"]
        earlier=review(**dict(q,cut=q["selection"]["selected_at"]))["equilibrium_selection"]
        self.assertEqual(later["at_selection"],earlier["at_selection"])
        self.assertEqual(later["selection_received_prefix_sha256"],earlier["review_received_prefix_sha256"])
        self.assertNotEqual(later["selection_received_prefix_sha256"],later["review_received_prefix_sha256"])
        q["bars"][-1]["known_at"]=q["cut"]+MIN
        delayed=review(**q)["equilibrium_selection"]
        self.assertEqual(delayed["at_selection"],earlier["at_selection"])
        self.assertIsNone(delayed["at_review"])
        q["bars"][4]["known_at"]=q["cut"]+MIN
        with self.assertRaisesRegex(ValueError,"reference|prefix|Range|chronology"):review(**q)

    def test_validation_and_exclusive_export(self):
        q=fixture()
        for kind in ("offgrid","tick","receipt","duplicate"):
            bad=deepcopy(q)
            if kind=="offgrid":bad["bars"][0]["timestamp"]+=timedelta(seconds=1)
            elif kind=="tick":bad["bars"][0]["high"]="101.00000001"
            elif kind=="receipt":bad["bars"][0]["known_at"]=bad["bars"][0]["timestamp"]
            else:bad["bars"].insert(1,bad["bars"][0])
            with self.subTest(kind=kind),self.assertRaises(ValueError):review(**bad)
        with TemporaryDirectory() as td:
            p=Path(td);req=p/"request.json";dest=p/"review.json"
            req.write_text(json.dumps(q,default=lambda x:x.isoformat()),encoding="utf-8")
            with patch("sys.argv",["review",str(req),"--output",str(dest)]):
                main();self.assertEqual(json.loads(dest.read_bytes()),review(**q))
                with self.assertRaises(FileExistsError):main()

if __name__=="__main__":unittest.main()
