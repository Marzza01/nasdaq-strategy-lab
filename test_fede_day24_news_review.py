"""Day24 archival integrity and local causal review acceptance."""
import unittest,json,hashlib,csv,io
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile
from fede_day24_news_review import review,main
from fede_local_journal_store import digest,canonical,encode

T=datetime(2025,3,12,12,30,tzinfo=timezone.utc)
def at(n):return T+timedelta(minutes=n)
def bar(n,o,h,l,c,known=None):
    return dict(timestamp=at(n),open=o,high=h,low=l,close=c,known_at=at(n+1 if known is None else known))
def fixture():
    return dict(market=dict(instrument="MNQ",contract="MNQH2025",feed_id="synthetic"),as_of=at(4),
        event=dict(event_id="synthetic-red",currency="USD",impact="red",scheduled_at=T,schedule_known_at=at(-60),
            schedule_evidence_ref="fixture calendar",release=dict(at=T,known_at=T,evidence_ref="fixture release")),
        cadence_seconds=60,bars=[bar(0,100,110,90,101),bar(1,101,108,95,106),bar(2,111,113,111,112),bar(3,99,110,90,91)],
        selection=dict(bar_start=T,selected_at=at(1),evidence_ref="fixture candle"),
        context=dict(direction=1,clean_setup=True,before_regular_open=True,perfect_setup=True,known_at=at(1),evidence_ref="fixture context"))

class Day24Tests(unittest.TestCase):
    def test_original_archived_caption_integrity(self):
        p=Path(__file__).parent/"Fede/Bootcamp_50_Lessons/BOOTCAMP_50_LECCIONES_TRANSCRIPCIONES_2026-12-07.zip"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"808cfff647c39ede9544d13ee7a849106a4cc274236f272242e8100f6789d1ea")
        with ZipFile(p) as z:
            self.assertIsNone(z.testzip())
            index=list(csv.DictReader(io.StringIO(z.read("00_INDEX/INDICE_50_LECCIONES.csv").decode("utf-8-sig"))))
            row=next(r for r in index if r["day"]=="24")
            self.assertEqual(row["video_id"],"LjgljoWDcWc")
            self.assertEqual(row["cue_count"],"876")
            for k,expected in (("source_sha256","4590bd04db57cd30dd73c0a0f73fdaf2202c74d9d8c8c6d0620c68b56e1b86e2"),
                               ("txt_sha256","5c625e9e1b71706a1b16d80db743edf62b4feb53920bdf2a5ed1ef182ed838fd")):
                self.assertEqual(row[k],expected)
                self.assertEqual(hashlib.sha256(z.read(row["vtt_file" if k=="source_sha256" else "txt_file"])).hexdigest(),expected)

    def test_red_before_and_after_release_without_automatic_selection(self):
        q=fixture();q.update(as_of=at(-1),selection=None,context=None)
        r=review(**q);self.assertEqual(r["status"],"await_declared_release")
        self.assertIsNone(r["event"]["release"]);self.assertIsNone(r["levels"])
        self.assertEqual(r["visible_bar_count"],0)
        q["as_of"]=at(4);r=review(**q)
        self.assertIn("expansion_selection_unresolved",r["blockers"])
        self.assertIsNone(r["levels"]);self.assertFalse(r["automatic_entry"])

    def test_exact_high_low_gap_through_and_contact(self):
        q=fixture();before=deepcopy(q);r=review(**q);self.assertEqual(q,before)
        self.assertEqual(r["levels"]["data_high"]["price_ticks"],440)
        self.assertEqual(r["levels"]["data_low"]["price_ticks"],360)
        h=r["levels"]["data_high"]
        self.assertEqual(h["first_reach_or_gap_through"]["bar_start"],at(2).isoformat())
        self.assertEqual(h["first_range_contact"]["bar_start"],at(3).isoformat())
        self.assertEqual(r["levels"]["data_low"]["first_range_contact"]["bar_start"],at(3).isoformat())
        self.assertIsNone(r["levels"]["data_low"]["first_strict_penetration"])
        self.assertFalse(r["threshold_contact_is_fill"])
        self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))
        for k in ("applies_to_2026","execution_authorized","trade_signal","backtest_trade","source_cadence_confirmed"):
            self.assertFalse(r[k])

    def test_late_selection_and_receipts_never_backdate(self):
        q=fixture();q["selection"]["selected_at"]=at(4)
        r=review(**q)
        x=r["levels"]["data_high"]["first_reach_or_gap_through"]
        self.assertTrue(x["known_before_selection"]);self.assertEqual(x["available_after_selection"],at(4).isoformat())
        q["as_of"]=at(3);self.assertIsNone(review(**q)["levels"])
        q=fixture();q["bars"][0]["known_at"]=at(2)
        with self.assertRaisesRegex(ValueError,"precedes observable"):review(**q)
        q=fixture();q["event"]["release"]["known_at"]=at(2)
        with self.assertRaisesRegex(ValueError,"precedes observable"):review(**q)

    def test_other_impact_or_currency_is_not_permission(self):
        for field,value in (("impact","orange"),("impact","unknown"),("currency","EUR")):
            q=fixture();q["event"][field]=value;q["selection"]=None
            r=review(**q);self.assertEqual(r["status"],"outside_day24_red_usd_scope")
            self.assertFalse(r["execution_authorized"]);self.assertIsNone(r["levels"])
            q["selection"]=fixture()["selection"]
            with self.assertRaises(ValueError):review(**q)

    def test_premarket_exception_remains_manual(self):
        q=fixture();r=review(**q)
        self.assertEqual(r["premarket_context"],"exception_declared_not_certified")
        self.assertEqual(r["directional_reference_comparison"]["reference"],"data_high")
        self.assertFalse(r["directional_reference_comparison"]["selection_authorized"])
        q["context"].update(direction=-1,perfect_setup=None)
        r=review(**q);self.assertEqual(r["premarket_context"],"usual_wait_or_exception_unresolved")
        self.assertEqual(r["directional_reference_comparison"]["reference"],"data_low")
        q["context"]["known_at"]=at(5);r=review(**q)
        self.assertIsNone(r["manual_context"]);self.assertIsNone(r["directional_reference_comparison"])

    def test_exact_input_rejects_wrong_candle_gap_bad_tick_and_future_receipt(self):
        for change in ("wrong_candle","gap","tick","early_receipt","early_release"):
            q=fixture()
            if change=="wrong_candle":q["selection"].update(bar_start=at(1),selected_at=at(2))
            elif change=="gap":q["bars"].pop(1)
            elif change=="tick":q["bars"][0]["high"]="110.00000000001"
            elif change=="early_receipt":q["bars"][0]["known_at"]=T
            else:q["event"]["release"]["known_at"]=at(-1)
            with self.subTest(change=change),self.assertRaises(ValueError):review(**q)
        q=fixture();q["bars"][-1]["known_at"]=at(5);r=review(**q)
        self.assertEqual(r["visible_bar_count"],3)
        self.assertIsNone(r["levels"]["data_low"]["first_range_contact"])

    def test_cli_export_is_reproducible_and_exclusive(self):
        with TemporaryDirectory() as td:
            p=Path(td);request=p/"request.json";dest=p/"review.json"
            q=fixture();request.write_text(canonical(encode(q)),encoding="utf-8")
            with patch("sys.argv",["fede_day24_news_review",str(request),"--output",str(dest)]):
                main();before=dest.read_bytes()
                self.assertEqual(json.loads(before),review(**q))
                with self.assertRaises(FileExistsError):main()
                self.assertEqual(dest.read_bytes(),before)

if __name__=="__main__":unittest.main()
