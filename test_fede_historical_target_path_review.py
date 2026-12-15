"""Synthetic acceptance for historical target path and manual cutoff."""
import json,unittest
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_historical_target_path_review import references,review,main
from fede_local_journal_store import digest

ORIGIN=datetime(2026,10,1,13,0,tzinfo=timezone.utc)
MIN=timedelta(minutes=1)

def make(values):
    return [dict(timestamp=ORIGIN+i*MIN,**dict(zip(("open","high","low","close"),row)))
            for i,row in enumerate(values)]

def fixture():
    bars=make([(100,101,99,100),(100,101,99,100),(100,101,99,100),
               (102,104,102,104),(104,105,103,104),(104,106,103,105),
               (105,106,104,105),(105,106,104,105),(105,106,104,105),
               (99,100,98,99),(100,102,99,101)])
    selection_at=ORIGIN+9*MIN
    cat=references(bars=bars[:9],cut=selection_at)
    gap=next(r for r in cat["fvgs"] if r["timeframe"]==3)
    return dict(bars=bars,cut=ORIGIN+len(bars)*MIN,direction=-1,
                selection=dict(reference_id=gap["reference_id"],kind="fvg",edge="lower",
                               selected_at=selection_at,evidence_ref="synthetic review"))

class HistoricalTargetPathTests(unittest.TestCase):
    def test_exact_destination_and_path_counts(self):
        q=fixture();before=deepcopy(q);r=review(**q);self.assertEqual(q,before)
        self.assertEqual((r["selection_close_ticks"],r["target_price_ticks"],r["distance_ticks"]),(420,404,16))
        a=r["at_selection"]["3"]
        self.assertEqual(a["counts"]["geometric"],1)
        self.assertEqual(a["counts"]["untouched"],1)
        self.assertEqual(a["non_destination_counts"]["geometric"],0)
        self.assertTrue(a["zones"][0]["is_selected_destination"])
        self.assertEqual(a["zones"][0]["direction_relation"],"opposing")
        self.assertEqual(a["zones"][0]["path_overlap_ticks"],12)
        self.assertFalse(r["at_selection"]["5"]["inventory_available"])
        self.assertIsNone(r["at_selection"]["5"]["counts"])
        self.assertFalse(r["applies_to_2026"]);self.assertFalse(r["execution_authorized"])
        self.assertIsNone(r["source_eligibility"])
        self.assertFalse(r["source_single_gap_rule_confirmed"])
        self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))

    def test_gap_through_is_not_contact_and_new_zone_is_separate(self):
        r=review(**fixture())
        self.assertIsNone(r["target_observed_by_selection"]["first_target_threshold_at"])
        self.assertEqual(r["target_after_selection"]["first_target_threshold_at"],(ORIGIN+10*MIN).isoformat())
        self.assertEqual(r["target_after_selection"]["first_target_price_contact_at"],(ORIGIN+11*MIN).isoformat())
        self.assertEqual(r["target_after_selection"]["first_strict_close_beyond_at"],(ORIGIN+10*MIN).isoformat())
        self.assertTrue(r["at_review"]["1"]["new_zone_ids"])
        self.assertFalse(r["at_selection"]["1"]["new_zone_ids"])
        self.assertEqual(r["at_review"]["3"]["counts"]["far_edge_not_reached"],0)
        self.assertEqual(r["at_review"]["3"]["counts"]["untouched"],0)
        self.assertEqual(r["at_review"]["3"]["zones"][0]["first_range_contact_at"],(ORIGIN+11*MIN).isoformat())

    def test_causal_prefix_and_future_mutation(self):
        q=fixture();r=review(**q)
        p=deepcopy(q);p.update(bars=q["bars"][:9],cut=ORIGIN+9*MIN)
        initial=review(**p)
        self.assertEqual(initial["at_selection"],initial["at_review"])
        self.assertEqual(initial["at_selection"],r["at_selection"])
        p=deepcopy(q);p["bars"][-1].update(open=99,high=100,low=98,close=99)
        self.assertEqual(review(**p)["at_selection"],r["at_selection"])

    def test_boundary_touch_excluded_from_positive_path(self):
        q=fixture();q["selection"]["edge"]="upper";r=review(**q)
        self.assertEqual(r["target_price_ticks"],416)
        self.assertEqual(r["at_selection"]["3"]["counts"]["geometric"],0)
        self.assertEqual(r["at_selection"]["3"]["zones"],[])

    def test_future_foreign_invalid_and_exact_ticks_rejected(self):
        q=fixture()
        cat=references(bars=q["bars"],cut=q["cut"])
        future=next(r for r in cat["fvgs"] if r["available_at"]>q["selection"]["selected_at"].isoformat())
        for k,v in (("reference_id","foreign"),("reference_id",future["reference_id"]),
                    ("edge",None),("evidence_ref",""),("selected_at",ORIGIN+12*MIN)):
            p=deepcopy(q);p["selection"][k]=v
            with self.subTest(k=k,v=v),self.assertRaises(ValueError):review(**p)
        for k,v in (("direction",True),("direction",1),("cut",ORIGIN+10*MIN)):
            p=deepcopy(q);p[k]=v
            with self.subTest(k=k),self.assertRaises(ValueError):review(**p)
        p=deepcopy(q);p["bars"][0]["high"]="101.00000001"
        with self.assertRaises(ValueError):review(**p)
        p=deepcopy(q);p["bars"][2]["timestamp"]+=MIN
        with self.assertRaises(ValueError):review(**p)

    def test_pivot_target_and_direction(self):
        bars=make([(100,101,99,100),(101,110,100,105),(105,106,103,104),
                   (104,105,102,103),(103,104,101,103),(103,111,102,109)])
        cut=ORIGIN+5*MIN;cat=references(bars=bars[:5],cut=cut)
        ref=next(r for r in cat["pivots"] if r["side"]==1 and r["price_ticks"]==440)
        q=dict(bars=bars,cut=ORIGIN+6*MIN,direction=1,selection=dict(reference_id=ref["reference_id"],
               kind="pivot",edge=None,selected_at=cut,evidence_ref="synthetic pivot"))
        r=review(**q);self.assertEqual(r["target_price_ticks"],440)
        self.assertEqual(r["target_after_selection"]["first_target_price_contact_at"],(ORIGIN+6*MIN).isoformat())
        self.assertIsNone(r["target_after_selection"]["first_strict_close_beyond_at"])
        q["direction"]=-1
        with self.assertRaises(ValueError):review(**q)

    def test_threshold_without_traded_contact_remains_distinct(self):
        q=fixture();q.update(bars=q["bars"][:10],cut=ORIGIN+10*MIN)
        r=review(**q);a=r["at_review"]["3"]
        self.assertEqual(a["counts"]["far_edge_not_reached"],0)
        self.assertEqual(a["counts"]["untouched"],1)
        self.assertIsNotNone(r["target_after_selection"]["first_target_threshold_at"])
        self.assertIsNone(r["target_after_selection"]["first_target_price_contact_at"])

    def test_original_archived_source_tracks(self):
        from hashlib import sha256
        root=Path(__file__).parent/"Fede/Source_Library/IFVG_Playlist_2024"
        hashes={
            "tbkXsppmGcU":"923c89826d7fcf6fb9175464897e21dc54e4c0078266a375a10b70e14b2ac30e",
            "b3J2WrpJVa8":"223ef9ab5e165dc8ea017a3d738c8581b3a4c5f08c30108fd6d05731525993eb",
            "VKhWcTvovCc":"0c512affa9d0cd7bfa3dc538099af18bcf9077631dcd740ce7a3d44137660491",
            "4pTAGalGa9U":"6985bc7ad266c284e30a37597c509a8829aab426ff5bed096b57c47dcb38d3dc"}
        from fede_historical_target_path_review import SOURCE_IDS
        self.assertEqual(set(SOURCE_IDS),set(hashes))
        for vid,h in hashes.items():
            with self.subTest(vid=vid):
                self.assertEqual(sha256((root/(vid+".es-orig.vtt")).read_bytes()).hexdigest(),h)

    def test_catalog_and_exclusive_cli_export(self):
        q=fixture()
        with TemporaryDirectory() as td:
            p=Path(td);req=p/"request.json";out=p/"review.json"
            req.write_text(json.dumps(q,default=lambda x:x.isoformat()),encoding="utf-8")
            with patch("sys.argv",["review",str(req),"--output",str(out)]):
                main();self.assertEqual(json.loads(out.read_bytes()),review(**q))
                with self.assertRaises(FileExistsError):main()
            cat=references(bars=q["bars"],cut=q["cut"])
            self.assertEqual(cat["catalog_sha256"],digest({k:v for k,v in cat.items() if k!="catalog_sha256"}))
            req.write_text(json.dumps({k:q[k] for k in ("bars","cut")},default=lambda x:x.isoformat()),encoding="utf-8")
            with patch("sys.argv",["review",str(req),"--catalog","--output",str(p/"catalog.json")]):
                main();self.assertEqual(json.loads((p/"catalog.json").read_bytes()),cat)

if __name__=="__main__":unittest.main()
