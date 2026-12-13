import unittest
from fede_partial_guided_editor499 import flatten,record_from_fields,event_from_fields
from fede_partial_journal_store import verified
from fede_local_journal_store import encode
from test_fede_partial_entry_review import fixture
def raw_fixture():
    return encode(dict(fixture(),day=fixture()['as_of'].date(),session='NY_AM',trade_id='guided',order_id='o',parent_revision=1,parent_row_hash='fixture',evidence_ref='fixture',notes=None))
class GuidedTests(unittest.TestCase):
    def test_equivalent_review(self):
        from fede_partial_journal_store import decode
        q=raw_fixture()
        self.assertEqual(verified(record_from_fields(flatten(q),q['events']))[1],verified(decode(q))[1])
    def test_fill_fields(self):
        q=raw_fixture()['events'][0];v={k:str(x) for k,x in dict(q['fill'],fill_id=q['fill_id'],kind=q['kind']).items()}
        self.assertEqual(event_from_fields(v)['fill']['contracts'],2)
        v['contracts']='1.5'
        with self.assertRaises(ValueError):event_from_fields(v)
    def test_invalid_price(self):
        q=raw_fixture();v=flatten(q);v['initial_stop']='95.1'
        with self.assertRaises(ValueError):verified(record_from_fields(v,q['events']))
if __name__=='__main__':unittest.main()
