import struct,tempfile,unittest,zlib
from pathlib import Path
from fede_local_chart_assets import ChartAssets,png_info,SIGNATURE,SCOPES

def png(w=2,h=2):
    def chunk(t,b):return struct.pack(">I",len(b))+t+b+struct.pack(">I",zlib.crc32(t+b)&0xffffffff)
    return SIGNATURE+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+chunk(b"IDAT",zlib.compress((bytes(1)+bytes([16,128,255])*w)*h))+chunk(b"IEND",b"")

class ChartTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name)
        self.source=self.root/"synthetic.png";self.source.write_bytes(png())
        self.store=ChartAssets(self.root/"assets")
    def test_add_idempotent_scoped_exact(self):
        refs=[self.store.add(scope=o,source=self.source) for o in SCOPES]
        self.assertEqual(len(set(refs)),4)
        for o,r in zip(SCOPES,refs):
            self.assertEqual(self.store.read(scope=o,reference=r),png())
            self.assertEqual(self.store.add_bytes(scope=o,data=png()),r)
        self.assertEqual(self.source.read_bytes(),png())
    def test_cross_scope_and_external_paths_refused(self):
        r=self.store.add(scope="simulation",source=self.source)
        for ref in (r,"https://example.test/a.png","../x.png",str(self.source),"local-chart:simulation:../../x"):
            with self.assertRaises(ValueError):self.store.read(scope="personal_report",reference=ref)
        self.assertFalse((self.root/"assets"/"personal_report").exists())
    def test_invalid_png_and_bounds(self):
        for data in (b"jpg",png()[:-1],png()+b"x",png(4097,1)):
            with self.assertRaises(ValueError):png_info(data)
        broken=bytearray(png());broken[20]^=1
        with self.assertRaisesRegex(ValueError,"CRC"):png_info(bytes(broken))
        self.assertEqual(png_info(png())["width"],2)
    def test_tamper_no_overwrite(self):
        r=self.store.add(scope="simulation",source=self.source)
        p=self.root/"assets"/"simulation"/(r.split(":")[-1]+".png")
        p.write_bytes(png(3,3))
        with self.assertRaisesRegex(ValueError,"hash"):self.store.read(scope="simulation",reference=r)
        with self.assertRaisesRegex(ValueError,"hash"):self.store.add(scope="simulation",source=self.source)
        self.assertEqual(p.read_bytes(),png(3,3))
    def test_invalid_input_no_store(self):
        with self.assertRaises(ValueError):self.store.add_bytes(scope="simulation",data=b"bad")
        with self.assertRaises(ValueError):self.store.add_bytes(scope="../bad",data=png())
        self.assertFalse((self.root/"assets").exists())
