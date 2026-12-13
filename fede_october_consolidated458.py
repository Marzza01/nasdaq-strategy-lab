"""Opt-in consolidated October dossier with immutable separate storage."""
from pathlib import Path
from fede_october_dossier413 import OctoberStore,extension,archive,backup,restore,verify_archive,read_json
from fede_october_bound_management412 import review as bound
from fede_october_position_economics454 import project
from fede_october_reference_freshness456 import review as freshness,fixture
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_october_consolidated_section458_2026-12-13.json"
FORMAT="fede_october_consolidated_dossiers/v1"
def review(q):
    a=bound(q);b=project(q["management"]);c=freshness(q)
    if b["parent_review_sha256"]!=a["accounting"]["review_sha256"] or c["parent_review_sha256"]!=a["review_sha256"]:raise ValueError("Parent identity mismatch")
    out=dict(format="fede_october_consolidated_review/v1",request_sha256=digest(q),bound=a,economics=b,freshness=c,source_model_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,review_sha256=digest(out))
class ConsolidatedStore(OctoberStore):
    application_id=0x464F4332
    replay=staticmethod(review)
    store_name="October consolidated"
def build():
    q=fixture(True);r=review(q)
    return dict(section=458,synthetic=True,review_sha256=r["review_sha256"],parent_sha256=r["bound"]["review_sha256"],freshness_diagnostics=r["freshness"]["crossing_diagnostics"],peak_exposure=r["economics"]["peak_conservative_exposure_usd_exact"],legacy_store_unchanged=True,execution_authorized=False,source_model_certified=False)
def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--database",required=True)
    sub=p.add_subparsers(dest="action",required=True)
    s=sub.add_parser("save");s.add_argument("--request",required=True)
    sub.add_parser("history")
    s=sub.add_parser("export");s.add_argument("--row-hash",required=True);s.add_argument("--output",required=True)
    s=sub.add_parser("backup");s.add_argument("--output",required=True)
    s=sub.add_parser("restore");s.add_argument("--archive",required=True)
    a=p.parse_args()
    opts=dict(store_type=ConsolidatedStore,format_id=FORMAT)
    if a.action=="backup":r=backup(a.database,a.output,**opts)
    elif a.action=="restore":r=restore(a.archive,a.database,**opts)
    else:
        with ConsolidatedStore(a.database,create=a.action=="save") as s:
            if a.action=="save":r=s.save(read_json(a.request))
            elif a.action=="history":r=s.history()
            else:r=s.export(a.row_hash,a.output)
    print(canonical(r))
if __name__=="__main__":main()
