import unittest
from random import Random
from fede_reference_geometry import scan_reference
class ReferenceTests(unittest.TestCase):
    def test_differential(self):
        rng=Random(514)
        for _ in range(120):
            rows=[]
            for i in range(60):
                o,c=rng.randrange(90,111),rng.randrange(90,111)
                rows.append(dict(open=o,close=c,high=max(o,c)+rng.randrange(4),low=min(o,c)-rng.randrange(4)))
            for direction in (-1,1):
                for tf in (1,2,5,15):
                    start=rng.randrange(60//tf+1)*tf
                    for lo,hi in ((100,100),(99,102)):
                        near,far=(lo,hi) if direction==1 else (hi,lo)
                        def first(fn,begin=start):
                            return next((i+1 for i in range(begin,len(rows)) if fn(rows[i],i+1)),None)
                        def ext(b):return b["high"] if direction==1 else b["low"]
                        def contact(b,j):return b["low"]<=hi and b["high"]>=lo
                        def close(b,j):return direction*(b["close"]-far)>0
                        native=first(lambda b,j:j%tf==0 and close(b,j))
                        expected=dict(overlap=first(contact),near=first(lambda b,j:direction*(ext(b)-near)>=0),
                            far=first(lambda b,j:direction*(ext(b)-far)>=0),wick=first(lambda b,j:direction*(ext(b)-far)>0),
                            close=first(close),native_close=native,post_native_overlap=first(contact,native) if native is not None else None)
                        self.assertEqual(scan_reference(rows,start=start,lower=lo,upper=hi,direction=direction,native_tf=tf),expected)
    def test_gap_and_equality(self):
        rows=[dict(open=103,high=104,low=103,close=104),dict(open=102,high=102,low=101,close=102)]
        r=scan_reference(rows,start=0,lower=100,upper=102,direction=1)
        self.assertEqual(r["far"],1);self.assertEqual(r["overlap"],2);self.assertEqual(r["post_native_overlap"],2)
        r=scan_reference(rows,start=1,lower=100,upper=102,direction=1)
        self.assertEqual(r["far"],2);self.assertIsNone(r["wick"]);self.assertIsNone(r["close"])
    def test_guards(self):
        q=dict(rows=[],start=0,lower=100,upper=102,direction=1)
        for change in (dict(start=-1),dict(upper=99),dict(direction=True),dict(native_tf=0)):
            with self.assertRaises(ValueError):scan_reference(**dict(q,**change))
if __name__=="__main__":unittest.main()
