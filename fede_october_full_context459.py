"""October full-context dossier. Opt-in, independent replay/storage identity."""
from pathlib import Path
from fede_october_consolidated458 import review as consolidated
from fede_october_dossier413 import OctoberStore,extension,backup,restore,verify_archive,read_json
from fede_structure_delivery_comparison457 import review as structure_review
from fede_october_reentry455 import review as second_review
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_october_full_context_section459_2026-12-13.json"
FORMAT="fede_october_full_context_dossiers/v1"
FLAGS=dict(source_model_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def review(q):
    if not isinstance(q,dict) or set(q)!={"campaign","structure","second_opportunity"}:raise ValueError("Exact full context request required")
    m=q["campaign"];a=consolidated(m);s=q["structure"];r=q["second_opportunity"]
    if s is not None:
        if not isinstance(s,dict) or set(s)!={"structure","structure_observation_at","delivery","context"}:raise ValueError("Exact structure selection required")
        s=structure_review(tape=m["tape"],side=m["management"]["side"],**s)
        from fede_2026_october_profile import clock
        if clock(s["cut"])!=clock(m["tape"]["cut"]):raise ValueError("Structure cutoff mismatch")
    if r is not None:
        if not isinstance(r,dict) or set(r)!={"liquidity","trigger","proposed_risk_usd"}:raise ValueError("Exact second opportunity selection required")
        r=second_review(previous=m,**r)
        if r["previous_review_sha256"]!=a["bound"]["review_sha256"]:raise ValueError("Second opportunity parent mismatch")
    out=dict(format="fede_october_full_context_review/v1",request_sha256=digest(q),consolidated=a,
        structure=s,second_opportunity=r,optional_context_not_inferred=True,
        same_declared_tape_and_direction=True,second_campaign_execution_reviewed=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def extend(old,new):
    extension(old["campaign"],new["campaign"])
    for key in ("structure","second_opportunity"):
        if old[key] is not None and new[key]!=old[key]:raise ValueError("Prior explicit context cannot change")
class FullContextStore(OctoberStore):
    application_id=0x464F4333
    replay=staticmethod(review)
    revise=staticmethod(extend)
    store_name="October full context"
def fixture():
    from fede_october_reentry455 import fixture as reentry_fixture
    from fede_structure_delivery_comparison457 import fixture as structural_fixture
    a=reentry_fixture();b=structural_fixture()
    if a["previous"]["tape"]!=b["tape"] or a["previous"]["management"]["side"]!=b["side"]:raise ValueError("Fixture identity mismatch")
    return dict(campaign=a["previous"],structure={k:v for k,v in b.items() if k not in ("tape","side")},
        second_opportunity={k:v for k,v in a.items() if k!="previous"})
def build():
    q=fixture();r=review(q);empty=review(dict(q,structure=None,second_opportunity=None))
    return dict(section=459,synthetic=True,review_sha256=r["review_sha256"],
        consolidated_sha256=r["consolidated"]["review_sha256"],structure_sha256=r["structure"]["review_sha256"],
        second_opportunity_sha256=r["second_opportunity"]["review_sha256"],
        second_opportunity_diagnostics=r["second_opportunity"]["diagnostics"],
        omitted_context_preserved=empty["structure"] is None and empty["second_opportunity"] is None,
        old_stores_unchanged=True,**FLAGS)
def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--database",required=True)
    sub=p.add_subparsers(dest="action",required=True)
    s=sub.add_parser("save");s.add_argument("--request",required=True)
    sub.add_parser("history")
    s=sub.add_parser("export");s.add_argument("--row-hash",required=True);s.add_argument("--output",required=True)
    s=sub.add_parser("backup");s.add_argument("--output",required=True)
    s=sub.add_parser("restore");s.add_argument("--archive",required=True)
    a=p.parse_args();opts=dict(store_type=FullContextStore,format_id=FORMAT)
    if a.action=="backup":r=backup(a.database,a.output,**opts)
    elif a.action=="restore":r=restore(a.archive,a.database,**opts)
    else:
        with FullContextStore(a.database,create=a.action=="save") as s:
            if a.action=="save":r=s.save(read_json(a.request))
            elif a.action=="history":r=s.history()
            else:r=s.export(a.row_hash,a.output)
    print(canonical(r))
if __name__=="__main__":main()
