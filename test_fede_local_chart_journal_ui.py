import json,unittest
from fede_local_chart_journal_ui import append_ref,refs,local_refs,build,PUBLIC
from fede_local_chart_assets import SCOPES

class ChartFormTests(unittest.TestCase):
    def test_group_preserves_unknown_and_empty(self):
        x=append_ref('{"1m_3m":[],"5m":null}',"a","5m")
        self.assertEqual(json.loads(x),{"1m_3m":[],"5m":["a"]})
        self.assertEqual(refs(x,"5m"),["a"])
        self.assertEqual(append_ref(x,"a","5m"),x)
        self.assertEqual(append_ref('["a"]',"a"),'["a"]')
    def test_plain_list(self):
        self.assertEqual(json.loads(append_ref("","a")),["a"])
        self.assertEqual(json.loads(append_ref('["a"]',"b")),["a","b"])
        self.assertEqual(refs(""),[])
    def test_invalid_shapes(self):
        for x in ('{"5m":[],"5m":[]}','{"invalid":[]}','{"5m":4}','{"1d":[1]}'):
            with self.assertRaises(ValueError):append_ref(x,"a","5m")
        with self.assertRaises(ValueError):append_ref('{}',"a")
        with self.assertRaises(ValueError):append_ref('[]',"a","2m")
    def test_only_matching_canonical_scope(self):
        rows=["local-chart:"+o+":"+("a"*64) for o in SCOPES]
        text=json.dumps(rows+["https://example.test/a.png","local-chart:simulation:bad"])
        for o,r in zip(SCOPES,rows):self.assertEqual(local_refs(text,o),[r])
    def test_manifest(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertFalse(build()["actual_user_assets_accessed"])
