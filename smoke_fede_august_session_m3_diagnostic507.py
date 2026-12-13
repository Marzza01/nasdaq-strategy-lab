"""Native M3 diagnostic smoke; missing native tape must stay missing."""
import tkinter as tk
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from smoke_fede_august_session_m2_diagnostic504 import Host
from test_fede_august_session_m3_diagnostic507 import make_manifest,missing_request
from fede_august_session_panel423 import AugustSessionPanel
from fede_local_journal_store import canonical

def main():
    with TemporaryDirectory() as d:
        p=Path(d);m,_=make_manifest(p,missing_request())
        manifest=p/'session.json';manifest.write_text(canonical(m),encoding='utf-8')
        root=tk.Tk();root.withdraw()
        try:
            panel=AugustSessionPanel(Host(root));parent=panel.load_path(manifest)
            r=panel.show_m3_diagnostic()
            assert json.loads(panel.output.get('1.0','end'))==r
            assert r['parent_session_sha256']==parent['review_sha256']
            assert r['status']=='missing' and r['m3']['lifecycle'] is None
            assert 'native_30s_prefix_unavailable' in r['m3']['geometry_blockers']
            dest=p/'native-m3.json';panel.export_m3_diagnostic_path(dest)
            assert json.loads(dest.read_text(encoding='utf-8'))==r
            panel.refresh()
            try:panel.export_m3_diagnostic_path(p/'stale.json')
            except ValueError:pass
            else:raise AssertionError('Refreshed diagnostic exported without review')
            print('Native M3 diagnostic panel PASS',tk.TkVersion,flush=True)
        finally:root.destroy()
if __name__=='__main__':main()