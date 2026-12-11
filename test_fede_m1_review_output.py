import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from fede_m1_review_output import publish,validate_directory,ROOT
from fede_2026_bound_context_review import digest

class ReviewOutputTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.root=Path(t.name);self.folder=self.root/"review";self.folder.mkdir()
        self.rows=[dict(record_id="fixture",status="abstain_or_review",nested={"a":[1,2,3]},execution_authorized=False)]
    def test_exact_bytes_and_duplicate(self):
        r=publish(self.folder,self.rows);p=self.folder/r["m1_review_file"]
        self.assertEqual(r["m1_reviews_sha256"],digest(self.rows))
        self.assertEqual(json.loads(p.read_bytes()),self.rows)
        self.assertEqual(p.stat().st_size,r["m1_review_file_bytes"])
        self.assertEqual(publish(self.folder,self.rows),r)
        self.assertEqual(list(self.folder.iterdir()),[p])
        self.assertIsNone(publish(self.folder,[])["m1_review_file"])
        p.write_text("corrupt")
        with self.assertRaisesRegex(ValueError,"conflicts"):publish(self.folder,self.rows)
        self.assertEqual(p.read_text(),"corrupt")
    def test_publication_failure_cleanup(self):
        with patch("fede_m1_review_output.os.link",side_effect=OSError("fixture failure")):
            with self.assertRaises(OSError):publish(self.folder,self.rows)
        self.assertEqual(list(self.folder.iterdir()),[])
    def test_paths(self):
        spool=self.root/"spool";spool.mkdir()
        args=dict(db=self.root/"capture.db",spool=spool,permission=self.root/"permission.json",history=self.root/"history.json")
        self.assertEqual(validate_directory(self.folder,**args),self.folder.resolve())
        for p in (ROOT,self.root,spool,self.root/"missing"):
            with self.assertRaises((ValueError,FileNotFoundError)):validate_directory(p,**args)
