"""Historical block review: exact selected geometry, no inferred source labels."""
import csv,hashlib,io,json,unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile
from fede_historical_block_review import review,main
from fede_block_geometry_tool import block
from fede_local_journal_store import digest
from test_fede_block_geometry_tool import make,inv,ORIGIN,MIN

def fixture():
    b=make([(100,101,99,100),(101,105,100,104),(104,104,101,102),(102,104,100,101),
        (101,107,101,106),(106,107,99,99),(99,103,98,102),(105,107,105,106),(103,104,102,103)])
    p=inv(b);r=next(x for x in p["payload"]["liquidity"] if x["side"]==1 and x["bar_start"]==(ORIGIN+MIN).isoformat())
    z=block(output=p,bars=b,pivot_id=r["reference_id"])["zones"][0]
    return dict(bars=b,cut=ORIGIN+len(b)*MIN,timeframe=1,width=1,selection=dict(
        pivot_id=r["reference_id"],zone_id=z["reference_id"],selected_at=ORIGIN+5*MIN,
        evidence_ref="synthetic",liquidity_id=None,fvg_id=None,reject_wick="upper"))

class BlockSelectionTests(unittest.TestCase):
    def test_archived_sources(self):
        root=Path(__file__).parent
        with ZipFile(root/"Fede/Bootcamp_50_Lessons/BOOTCAMP_50_LECCIONES_TRANSCRIPCIONES_2026-12-07.zip") as z:
            row=next(r for r in csv.DictReader(io.StringIO(z.read("00_INDEX/INDICE_50_LECCIONES.csv").decode("utf-8-sig"))) if r["day"]=="18")
            self.assertEqual(row["video_id"],"cxOu2bcgDjo")
            for k,h in (("vtt_file","28231b6a342005fb89ee3848461927df1516cb32f02643138566d49113db97c5"),("txt_file","4e4b37ef142d777b3906c6f6b6fd48bd2f6b21e62b8b31d229d8cdecd4ee6fe6")):
                self.assertEqual(hashlib.sha256(z.read(row[k])).hexdigest(),h)
        folder=root/"Fede/Source_Library/IFVG_Playlist_2024"
        for vid,h in (("o--7Hb4dloA","1768db1e3ce87d873761c58fdbc967954836ec697a2ce3a11926879683576e8c"),("Fn3ag4ZCtv8","bde008dc3533c2265f5d9596eae67158dfdc7cf534dddd61aa56a41825bdeaba")):
            self.assertEqual(hashlib.sha256((folder/(vid+".es-orig.vtt")).read_bytes()).hexdigest(),h)
    def test_selection_and_lifecycle_without_source_promotion(self):
        q=fixture();before=deepcopy(q);r=review(**q);self.assertEqual(q,before)
        a,b=r["at_selection"],r["at_review"]
        self.assertEqual(a["block"],b["block"]);self.assertEqual(a["observed_contact_runs"],0)
        self.assertEqual(b["observed_contact_runs"],2)
        self.assertIsNone(b["source_mitigation_count"])
        self.assertEqual(b["observations"]["first_native_close_beyond_at"],(ORIGIN+6*MIN).isoformat())
        self.assertEqual(b["breaker_diagnostic"]["later_range_contact_at"],(ORIGIN+7*MIN).isoformat())
        self.assertFalse(b["breaker_diagnostic"]["opposite_side_retest_confirmed"])
        self.assertIsNone(b["breaker_diagnostic"]["source_breaker_selected"])
        self.assertEqual(b["reject_wick_comparison"]["lower_ticks"],408)
        self.assertEqual(b["reject_wick_comparison"]["upper_ticks"],416)
        self.assertTrue(b["reject_wick_comparison"]["descriptor_only"])
        self.assertFalse(r["source_mitigation_confirmed"]);self.assertIsNone(r["source_eligibility"])
        self.assertFalse(r["applies_to_2026"])
        self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))
    def test_prior_selection_cannot_use_future_zone_and_replay(self):
        q=fixture();r=review(**q)
        p=deepcopy(q);p.update(bars=q["bars"][:5],cut=ORIGIN+5*MIN)
        self.assertEqual(review(**p)["at_review"],r["at_selection"])
        q["selection"]["selected_at"]=ORIGIN+4*MIN
        with self.assertRaises(ValueError):review(**q)
    def test_variant_selection_and_gap_through_distinct_from_contact(self):
        q=fixture();q["bars"][5].update(open=98,high=99,low=97,close=98)
        r=review(**q)["at_review"];o=r["observations"]
        self.assertEqual(o["first_threshold_reach_at"],(ORIGIN+6*MIN).isoformat())
        self.assertEqual(o["first_range_contact_at"],(ORIGIN+7*MIN).isoformat())
        p=inv(q["bars"]);zones=block(output=p,bars=q["bars"],pivot_id=q["selection"]["pivot_id"])["zones"]
        for z in zones:
            q["selection"]["zone_id"]=z["reference_id"]
            self.assertEqual(review(**q)["at_review"]["block"]["variant"],z["variant"])
    def test_unavailable_or_wrong_reference_and_wick(self):
        q=fixture();p=inv(q["bars"])["payload"]
        for field,value in (("zone_id","foreign"),("liquidity_id","foreign"),("fvg_id","foreign"),("reject_wick","auto")):
            bad=deepcopy(q);bad["selection"][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):review(**bad)
        bad=deepcopy(q);bad["bars"][0]["high"]="101.00000001"
        with self.assertRaises(ValueError):review(**bad)
    def test_quality_references_bound_at_selection_not_inferred(self):
        q=fixture();q["bars"][4].update(open=105,low=105)
        p=inv(q["bars"]);z=block(output=p,bars=q["bars"],pivot_id=q["selection"]["pivot_id"])["zones"][0]
        l=next(x for x in p["payload"]["liquidity"] if x["side"]==-1 and x["bar_start"]==(ORIGIN+3*MIN).isoformat())
        f=next(x for x in p["payload"]["poi"] if x["side"]==1 and x["available_at"]==(ORIGIN+5*MIN).isoformat())
        q["selection"].update(zone_id=z["reference_id"],liquidity_id=l["reference_id"],fvg_id=f["reference_id"])
        r=review(**q);a,b=r["at_selection"],r["at_review"]
        self.assertIsNone(a["liquidity"]["penetration_at"])
        self.assertEqual(b["liquidity"]["penetration_at"],(ORIGIN+6*MIN).isoformat())
        self.assertEqual(b["liquidity"]["penetration_vs_block_availability"],"after")
        self.assertEqual(b["liquidity"]["penetration_vs_first_range_contact"],"same_completed_minute_order_unresolved")
        self.assertEqual(b["fvg"]["availability_vs_block_availability"],"same_completed_minute_order_unresolved")
        self.assertEqual(b["fvg"]["block_interval_relation"],"boundary_contact")
        self.assertFalse(b["fvg"]["source_inefficiency_association_confirmed"])
        self.assertFalse(r["source_quality_confirmed"])
        bad=deepcopy(q);bad["selection"]["liquidity_id"]=q["selection"]["pivot_id"]
        with self.assertRaisesRegex(ValueError,"opposing liquidity"):review(**bad)
        future=next(x for x in p["payload"]["liquidity"] if x["available_at"]>(ORIGIN+5*MIN).isoformat())
        bad=deepcopy(q);bad["selection"]["liquidity_id"]=future["reference_id"]
        with self.assertRaisesRegex(ValueError,"Reference absent"):review(**bad)

    def test_cli_exclusive_export(self):
        q=fixture()
        with TemporaryDirectory() as td:
            p=Path(td);req=p/"request.json";dest=p/"review.json"
            req.write_text(json.dumps(q,default=lambda x:x.isoformat()),encoding="utf-8")
            with patch("sys.argv",["review",str(req),"--output",str(dest)]):
                main();self.assertEqual(json.loads(dest.read_bytes()),review(**q))
                with self.assertRaises(FileExistsError):main()

if __name__=="__main__":unittest.main()
