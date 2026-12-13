import unittest,json
import numpy as np
from fede_hfd_provenance473 import timestamp_audit,build,PUBLIC
class ProvenanceTests(unittest.TestCase):
    def test_grid_and_equal(self):
        r=timestamp_audit(np.array([0,1000000,1000000,1000001],dtype="int64"))
        self.assertEqual(r["equal_adjacent"],1)
        self.assertEqual(r["off_millisecond_grid"],1)
        self.assertEqual(r["positive_delta_gcd_ns"],1)
        with self.assertRaises(ValueError):timestamp_audit(np.array([1,0]))
    def test_report_and_boundaries(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["timestamp_audit"]["rows"],3254762)
        self.assertEqual(r["documented_provider_clock"],"vendor_receive")
        for key in ("local_file_provider_checksum_verified","local_file_clock_independently_authenticated","exchange_event_order_certified","exact_mnq_permission_record_verified","holdout_certified","execution_authorized"):self.assertFalse(r[key])
