import csv
import tempfile
import unittest
from pathlib import Path
from datetime import timedelta
from fede_kibot_tick_intake601 import audit, utc_second
from fede_2026_m3_subminute_intake import START, END, hash_file
from zoneinfo import ZoneInfo


class KibotIntakeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name) / "NQU26.txt"
        self.b = Path(tmp.name) / "baseline.csv"

    def fixture(self, fmt="trade", zone="America/New_York"):
        rows = []
        def append(t, price, size):
            local = t.to_pydatetime().astimezone(ZoneInfo(zone))
            row = [local.strftime("%m/%d/%Y"), local.strftime("%H:%M:%S"), str(price)]
            if fmt == "trade_bid_ask":
                row.extend(["99.75", "100.50"])
            rows.append(row + [str(size)])
        append(START - timedelta(seconds=1), 101, 7)
        with self.b.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["timestamp", "open", "high", "low", "close", "volume"])
            for i in range(180):
                t = START + timedelta(minutes=i)
                append(t, 100.25, 1)
                append(t, 100.50, 2)
                append(t + timedelta(seconds=30), 99.75, 3)
                append(t + timedelta(seconds=30), 100, 4)
                w.writerow([t.isoformat(), 100.25, 100.50, 99.75, 100, 10])
        append(END, 102, 8)
        self.write(rows)
        m = dict(symbol="NQU26", provider="Kibot", permission_ref="synthetic",
                 delivery_ref="synthetic", timezone=zone, format=fmt,
                 input_sha256=hash_file(self.p), start=START.isoformat(),
                 end=END.isoformat(), declared_rows=len(rows), unadjusted=True)
        return rows, m

    def write(self, rows):
        with self.p.open("w", newline="") as f:
            csv.writer(f).writerows(rows)

    def test_both_documented_layouts_and_zones(self):
        for fmt in ("trade", "trade_bid_ask"):
            for zone in ("America/New_York", "UTC"):
                with self.subTest(fmt=fmt, zone=zone):
                    _, m = self.fixture(fmt, zone)
                    r = audit(self.p, m, self.b)
                    self.assertEqual((r["total_records"], r["window_records"], r["equal_timestamp_records"]), (722, 720, 360))
                    self.assertEqual(r["minute_reconciliation"]["exact_ohlcv_minutes"], 180)
                    self.assertEqual(r["coverage"]["30"]["window_observed"], 360)
                    self.assertTrue(r["geometry_prefix_available"])
                    for key in ("execution_authorized", "source_trigger_adjudicated",
                                "exchange_order_authenticated", "source_contract_authenticated",
                                "quote_columns_used", "normalized_file_retained"):
                        self.assertFalse(r[key])
                    self.assertEqual(r["original_input_sha256"], m["input_sha256"])
                    self.assertEqual(r["input_sha256"], r["normalized_input_sha256"])

    def test_same_second_order_matters(self):
        rows, m = self.fixture()
        rows[1], rows[2] = rows[2], rows[1]
        self.write(rows)
        m["input_sha256"] = hash_file(self.p)
        r = audit(self.p, m, self.b)
        self.assertEqual(r["minute_reconciliation"]["exact_ohlcv_minutes"], 179)
        self.assertFalse(r["geometry_prefix_available"])

    def test_manifest_rejects_unverified_shape_and_basis(self):
        _, m = self.fixture()
        for key, value in (("symbol", "NQ"), ("unadjusted", False), ("timezone", "EST"),
                           ("format", "milliseconds"), ("declared_rows", 1),
                           ("permission_ref", ""), ("input_sha256", "0" * 64)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                audit(self.p, {**m, key: value}, self.b)

    def test_bad_input_rows(self):
        for change in ("header", "off_tick", "zero_size", "out_of_order", "fractional_second"):
            with self.subTest(change=change):
                rows, m = self.fixture()
                if change == "header":
                    rows[0] = ["Date", "Time", "Price", "Size"]
                elif change == "off_tick":
                    rows[1][2] = "100.01"
                elif change == "zero_size":
                    rows[1][-1] = "0"
                elif change == "out_of_order":
                    rows[0], rows[3] = rows[3], rows[0]
                else:
                    rows[1][1] += ".001"
                self.write(rows)
                m["input_sha256"] = hash_file(self.p)
                with self.assertRaises(ValueError):
                    audit(self.p, m, self.b)

    def test_wrong_zone_does_not_create_prefix(self):
        _, m = self.fixture()
        with self.assertRaisesRegex(ValueError, "No rows"):
            audit(self.p, {**m, "timezone": "UTC"}, self.b)

    def test_dst_ambiguity_and_gap_rejected(self):
        for date, time in (("11/01/2026", "01:30:00"), ("03/08/2026", "02:30:00")):
            with self.subTest(date=date), self.assertRaises(ValueError):
                utc_second(date, time, ZoneInfo("America/New_York"))
