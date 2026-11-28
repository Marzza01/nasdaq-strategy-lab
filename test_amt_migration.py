import unittest
from datetime import datetime,timezone,timedelta
from collections import Counter
from amt_migration import migration,confirm
class MigrationTests(unittest.TestCase):
    def fixture(self,shift):
        t=datetime(2026,11,9,14,30,tzinfo=timezone.utc)
        b=[dict(t=t+timedelta(minutes=i)) for i in range(21)]
        h={int(x['t'].timestamp())//60:Counter({100+(shift if i>=10 else 0):100}) for i,x in enumerate(b[:20])}
        return b,h
    def test_directions(self):
        for shift,expected in [(2,1),(-2,-1),(0,0)]:
            b,h=self.fixture(shift);self.assertEqual(migration(b,h)[-1],expected)
    def test_missing_minute(self):
        b,h=self.fixture(2);del h[next(iter(h))]
        self.assertEqual(migration(b,h)[-1],0)
    def test_no_lookahead(self):
        b,h=self.fixture(2);old=migration(b,h)
        h[int(b[-1]['t'].timestamp())//60]=Counter({10:99999})
        self.assertEqual(migration(b,h),old)
    def test_confirmation(self):
        self.assertEqual(confirm([(1,0,0),(-1,0,0),(1,0,0)],[1,1,0]),[(1,0,0),(0,0,0),(0,0,0)])

