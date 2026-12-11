"""Compile actual exporter against offline stubs, not NinjaTrader SDK."""
import os,subprocess,tempfile,unittest
from pathlib import Path
from datetime import datetime,timedelta,timezone
from fede_ninjatrader_spool import NinjaTraderSpool

ROOT=Path(__file__).resolve().parent/"integrations"/"ninjatrader"
CSC=Path(os.environ.get("WINDIR",r"C:\Windows"))/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"

@unittest.skipUnless(os.name=="nt" and CSC.is_file(),"Windows framework C# compiler unavailable")
class OfflineExporterTests(unittest.TestCase):
    def test_compiled_exporter_and_python_wire_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);exe=d/"harness.exe"
            subprocess.run([str(CSC),"/nologo","/target:exe","/out:"+str(exe),
                str(ROOT/"OfflineExporterHarness.cs"),str(ROOT/"FedeClosedBarExport.cs")],
                check=True,capture_output=True,text=True,timeout=30)
            p=subprocess.run([str(exe),str(d)],check=True,capture_output=True,text=True,timeout=30)
            self.assertIn("OFFLINE_HARNESS_OK",p.stdout)
            # Only exercise the parser, not permission/transport authentication.
            spool=NinjaTraderSpool.__new__(NinjaTraderSpool)
            spool.folder=d/"valid";spool.contract="MNQZ2026"
            first=datetime(2026,9,16,11,30,30,tzinfo=timezone.utc)
            for i in range(420):
                bar,rt=spool._read(first+timedelta(seconds=30*i))
                self.assertEqual((bar["open_ticks"],bar["high_ticks"],bar["low_ticks"],bar["close_ticks"],bar["volume"]),(400,404,396,401,7))
                self.assertEqual(rt,i==0 or i>=240)
            self.assertTrue((spool.folder/"FAULT").exists())
