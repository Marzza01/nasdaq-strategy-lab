import copy,json,unittest
from fede_m1_offline_lookback_batch330 import SPEC,MANIFEST,FRAMEWORK,VISUAL,select,source_boundary

class Batch330Tests(unittest.TestCase):
    def test_next_sessions(self):
        rows=json.loads(MANIFEST.read_text(encoding="utf-8"))["rows"]
        a=[r for _,r in select(rows,spec=SPEC)]
        self.assertEqual([(r["day"],r["session"]) for r in a],[("2026-10-14","NY_AM"),("2026-10-14","ASIA_PM")])
        self.assertEqual(a,[r for _,r in select(list(reversed(rows)),spec=SPEC)])

    def test_source_boundary(self):
        fw=json.loads(FRAMEWORK.read_text(encoding="utf-8-sig"));vis=json.loads(VISUAL.read_text(encoding="utf-8-sig"))
        r=source_boundary(fw,vis)
        self.assertFalse(r["source_rule_confirmed"])
        self.assertFalse(r["fresh_primary_audio_or_frames_reviewed"])
        self.assertEqual(r["ranking_status"],"not_provided")
        changed=copy.deepcopy(vis);changed["rule_confirmed_for_definitive_2026"]=True
        with self.assertRaises(ValueError):source_boundary(fw,changed)
        changed=copy.deepcopy(vis);changed["source_video_id"]="wrong"
        with self.assertRaises(ValueError):source_boundary(fw,changed)
