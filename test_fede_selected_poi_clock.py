"""Section 541: reproducible liquidity/POI selection clock and chronology."""
import csv
import json
import subprocess
import sys
import unittest
from copy import deepcopy
from datetime import timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from fede_2026_bound_context_review import digest
from fede_structure_liquidity_poi_tool import inventory,compare,compare_at,MIN
from test_fede_structure_liquidity_poi_tool import ORIGIN,bars,run


class SelectedPOITests(unittest.TestCase):
    def setUp(self):
        self.b=bars()
        self.out=run(self.b)
        p=self.out["payload"]
        self.l=next(x for x in p["liquidity"] if x["side"]==1 and x["bar_start"]==(ORIGIN+MIN).isoformat())
        self.z=next(x for x in p["poi"] if x["side"]==1)
        self.ids=dict(liquidity_id=self.l["reference_id"],poi_id=self.z["reference_id"])

    def review(self,n,**kw):
        return compare_at(**dict(output=self.out,bars=self.b,
            selection_at=ORIGIN+n*MIN,**self.ids,**kw))

    def test_prior_and_current_geometry_reproduce_without_mutation(self):
        before=deepcopy((self.out,self.b))
        r=self.review(3)
        self.assertEqual((self.out,self.b),before)
        prior=run(self.b[:3])
        self.assertEqual(r["at_selection"],compare(output=prior,**self.ids))
        self.assertEqual(r["at_review"],compare(output=self.out,**self.ids))
        self.assertEqual(r["selection_prefix_sha256"],prior["payload"]["prefix_sha256"])
        self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))
        self.assertFalse(r["declared_selection_clock_authenticated"])
        self.assertIsNone(r["source_eligibility"])
        self.assertFalse(r["execution_authorized"])

    def test_before_equal_and_after_selection_distinguished(self):
        for n,relation in ((3,"after_selection"),(4,"at_selection"),(5,"before_selection")):
            with self.subTest(n=n):
                r=self.review(n)
                for kind,key in (("liquidity","penetration_at"),("liquidity","reclaim_at"),("poi","first_overlap_at")):
                    e=r["first_observation_chronology"][kind][key]
                    self.assertEqual(e["first_available_at"],(ORIGIN+4*MIN).isoformat())
                    self.assertEqual(e["relation"],relation)
                    self.assertEqual(e["observed_by_selection"],n>=4)
                    self.assertEqual(e["first_observed_after_selection"],n<4)
                self.assertFalse(r["intrabar_order_resolved"])
        self.assertEqual(self.review(3)["first_observation_chronology"]["liquidity"]["first_minute_close_breach_at"]["relation"],"unobserved")

    def test_unavailable_reference_and_bad_selection_clock(self):
        for n in (0,1,2,len(self.b)+1):
            with self.subTest(n=n),self.assertRaises(ValueError):
                self.review(n)
        for t in (ORIGIN.replace(tzinfo=None),ORIGIN+3*MIN+timedelta(seconds=1)):
            with self.assertRaises(ValueError):
                compare_at(output=self.out,bars=self.b,selection_at=t,**self.ids)

    def test_rehashed_forged_observation_rejected(self):
        bad=deepcopy(self.out)
        p=bad["payload"]
        next(x for x in p["poi"] if x["reference_id"]==self.z["reference_id"])["first_overlap_at"]=None
        bad["payload_sha256"]=digest(p)
        with self.assertRaisesRegex(ValueError,"geometry mismatch"):
            compare_at(output=bad,bars=self.b,selection_at=ORIGIN+3*MIN,**self.ids)

    def test_review_prefix_never_changes_selection_snapshot(self):
        a=self.review(3)
        prefix=self.b[:4]
        b=compare_at(output=run(prefix),bars=prefix,selection_at=ORIGIN+3*MIN,**self.ids)
        self.assertEqual(a["at_selection"],b["at_selection"])
        self.assertEqual(a["selection_prefix_sha256"],b["selection_prefix_sha256"])
        self.assertNotEqual(a["current_prefix_sha256"],b["current_prefix_sha256"])
        c=compare_at(output=self.out,bars=self.b,selection_at=(ORIGIN+3*MIN).astimezone(timezone(timedelta(hours=-4))),**self.ids)
        self.assertEqual(a,c)

    def test_cli_roundtrip_and_exclusive_export(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"bars.csv";dest=root/"review.json"
            with source.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=list(self.b[0]));w.writeheader();w.writerows(self.b)
            out=inventory(bars=self.b,cut=ORIGIN+len(self.b)*MIN)
            cmd=[sys.executable,"fede_structure_liquidity_poi_tool.py","--csv",str(source),
                "--start",ORIGIN.isoformat(),"--cut",(ORIGIN+len(self.b)*MIN).isoformat(),
                "--liquidity-id",self.ids["liquidity_id"],"--poi-id",self.ids["poi_id"],
                "--selection-at",(ORIGIN+3*MIN).isoformat(),"--output",str(dest)]
            subprocess.run(cmd,check=True,capture_output=True)
            expected=compare_at(output=out,bars=self.b,selection_at=ORIGIN+3*MIN,**self.ids)
            self.assertEqual(json.loads(dest.read_text(encoding="utf-8")),expected)
            saved=dest.read_bytes()
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(dest.read_bytes(),saved)


if __name__=="__main__":
    unittest.main()
