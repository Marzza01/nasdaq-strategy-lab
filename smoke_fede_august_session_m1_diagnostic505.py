"""Targeted native M1 receipt diagnostic regression."""
import tkinter as tk
import json
from test_fede_august_session_m1_diagnostic505 import ReceiptTests
from smoke_fede_august_session_m2_diagnostic504 import Host
from fede_august_session_panel423 import AugustSessionPanel
from fede_local_journal_store import canonical

def main():
    ReceiptTests.setUpClass()
    root=tk.Tk();root.withdraw()
    try:
        p=ReceiptTests.p;manifest=p/'session.json'
        manifest.write_text(canonical(ReceiptTests.manifest),encoding='utf-8')
        panel=AugustSessionPanel(Host(root));parent=panel.load_path(manifest)
        r=panel.show_m1_diagnostic()
        assert json.loads(panel.output.get('1.0','end'))==r
        assert r['parent_session_sha256']==parent['review_sha256']
        assert r['m1']['receipt_delay_seconds']==3
        assert not r['m1']['declared_transitions'][-1]['anchor_received_by_event']
        dest=p/'native-m1.json';panel.export_m1_diagnostic_path(dest)
        assert json.loads(dest.read_text(encoding='utf-8'))==r
        panel.refresh()
        try:panel.export_m1_diagnostic_path(p/'stale.json')
        except ValueError:pass
        else:raise AssertionError('Refreshed diagnostic exported without review')
        print('Native M1 diagnostic panel PASS',tk.TkVersion,flush=True)
    finally:root.destroy();ReceiptTests.tearDownClass()
if __name__=='__main__':main()