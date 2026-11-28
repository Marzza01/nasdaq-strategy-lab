import unittest,tempfile,pathlib,csv
import pyarrow.parquet as pq
from import_databento import normalize,convert,timestamp_ns
class ImportTests(unittest.TestCase):
    def row(self,side='B'):
        return dict(ts_event='2026-11-09T14:30:00.123456789Z',price='25000.25',size='3',side=side,symbol='MNQZ6')
    def test_side(self):
        self.assertEqual(normalize(self.row(),'MNQZ6')['ask_sz'],3)
        self.assertEqual(normalize(self.row('A'),'MNQZ6')['bid_sz'],3)
    def test_nanoseconds(self):
        self.assertEqual(timestamp_ns(self.row()['ts_event'])%10**9,123456789)
    def test_invalid_price(self):
        r=self.row();r['price']='25000.1'
        with self.assertRaises(ValueError):normalize(r,'MNQZ6')
    def test_contract(self):
        with self.assertRaises(ValueError):normalize(self.row(),'NQZ6')
    def test_files(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d); f=p/'a.csv'; out=p/'a.parquet'
            def write(rows):
                with f.open('w',newline='') as h:
                    w=csv.DictWriter(h,fieldnames=list(self.row()));w.writeheader();w.writerows(rows)
            write([self.row(),self.row('A')]);self.assertEqual(convert(f,out,'MNQZ6'),(2,6));self.assertEqual(pq.read_table(out).num_rows,2)
            with self.assertRaises(FileExistsError):convert(f,out,'MNQZ6')
            write([self.row('N')])
            with self.assertRaises(ValueError):convert(f,p/'bad.parquet','MNQZ6')
            self.assertFalse((p/'bad.parquet').exists())
if __name__=='__main__':unittest.main()

