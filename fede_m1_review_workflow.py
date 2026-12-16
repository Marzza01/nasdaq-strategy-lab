"""Local persistent integrated M1 reviews; no capture, execution or account access."""
from pathlib import Path
from contextlib import contextmanager,closing
import argparse
from fede_live_observer_store import ObserverStore,canonical
from fede_m1_evidence_store import M1EvidenceStore,restore
from fede_m1_evidence_backup import config_args
from fede_local_journal_ui import strict_json
from fede_local_journal_backup import write_new,readonly

MAX_PACKET=32*1024*1024
def read_packet(path):
    with Path(path).open("rb") as f:b=f.read(MAX_PACKET+1)
    if len(b)>MAX_PACKET:raise ValueError("Review request too large")
    return restore(strict_json(b.decode("utf-8-sig")))

@contextmanager
def open_pair(observer_path,evidence_path,config,*,create=False):
    op=Path(observer_path).resolve();ep=Path(evidence_path).resolve()
    if not op.is_file():raise ValueError("Existing observer database required")
    if op==ep:raise ValueError("Separate evidence database required")
    if not create and not ep.is_file():raise ValueError("Existing evidence database required")
    with closing(readonly(op)) as db:
        if db.execute("PRAGMA user_version").fetchone()[0]!=2 or not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='observer_meta'").fetchone():
            raise ValueError("Existing version 2 observer required")
    with ObserverStore(op,**config_args(config)) as o,M1EvidenceStore(ep,o) as e:yield e

def save_review(store,packet):
    if set(packet)!={"observer_seq","observer_row_hash","expected_head","review_inputs"}:raise ValueError("Exact review request required")
    q=packet["review_inputs"]
    allowed={"record_id","htf_history","context_packet","plan","selection","daily","nq","es","liquidity_poi","block_pivot_id","overlap_pair","block_selection_at"}
    if not isinstance(q,dict) or "record_id" not in q or not set(q)<=allowed:raise ValueError("Invalid review inputs")
    if q.get("block_selection_at") is not None and q.get("block_pivot_id") is None:
        raise ValueError("Block selection cutoff requires a pivot ID")
    return strict_json(canonical(store.save(kind="integrated_review",observer_seq=packet["observer_seq"],observer_row_hash=packet["observer_row_hash"],
                      expected_head=packet["expected_head"],**q)))


def read_block_replay(store,row_hash):
    """Read the saved chronology after the store reproduces its evidence history."""
    matches=[r for r in store.history() if r["kind"]=="integrated_review" and r["row_hash"]==row_hash]
    if len(matches)!=1:raise ValueError("Unknown saved review")
    row=matches[0];result=row["result"]
    replay=result["sections"].get("block_selection_replay")
    if replay is None:raise ValueError("El expediente no contiene cronologia de bloques")
    return dict(row_hash=row_hash,identity=result["identity"],
                section_sha256=result["section_sha256"]["block_selection_replay"],
                block_selection_replay=replay)

def list_reviews(store):
    return [dict(seq=r["seq"],row_hash=r["row_hash"],record_id=r["result"]["identity"]["record_id"],
                 cut=r["result"]["identity"]["cut"],review_sha256=r["result"]["review_sha256"],
                 status=r["result"]["status"]) for r in store.history() if r["kind"]=="integrated_review"]

def export_review(store,row_hash,path):
    matches=[r for r in store.history() if r["kind"]=="integrated_review" and r["row_hash"]==row_hash]
    if len(matches)!=1:raise ValueError("Unknown saved review")
    r=matches[0];write_new(path,canonical(r).encode("utf-8"));return r

def list_objectives(store):
    """Catalog objective-risk rows, not integrated-review row IDs."""
    return [dict(seq=r["seq"],row_hash=r["row_hash"],record_id=r["input"]["record_id"],
                 objective_declaration_sha256=r["result"]["objective_declaration_sha256"])
            for r in store.history() if r["kind"]=="objective_risk"]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--observer",required=True);p.add_argument("--evidence",required=True);p.add_argument("--config",required=True)
    sub=p.add_subparsers(dest="action",required=True)
    a=sub.add_parser("save");a.add_argument("--request",required=True)
    sub.add_parser("list")
    a=sub.add_parser("export");a.add_argument("--row-hash",required=True);a.add_argument("--output",required=True)
    a=sub.add_parser("revise-conditions");a.add_argument("--request",required=True)
    a=sub.add_parser("checklist");a.add_argument("--row-hash",required=True);a.add_argument("--output",required=True);a.add_argument("--version",type=int,choices=(1,2,3),default=2)
    a=sub.add_parser("review-selection");a.add_argument("--request",required=True);a.add_argument("--output",required=True)
    a=sub.add_parser("review-poi");a.add_argument("--request",required=True);a.add_argument("--output",required=True)
    a=sub.add_parser("review-expanded-poi");a.add_argument("--request",required=True);a.add_argument("--output",required=True)
    sub.add_parser("list-objectives")
    a=sub.add_parser("review-target-offset");a.add_argument("--row-hash",required=True);a.add_argument("--output",required=True)
    a=p.parse_args();config=read_packet(a.config)
    with open_pair(a.observer,a.evidence,config,create=a.action=="save") as e:
        if a.action=="save":
            r=save_review(e,read_packet(a.request))
            result=dict(seq=r["seq"],row_hash=r["row_hash"],review_sha256=r["result"]["review_sha256"])
        elif a.action=="list":result=list_reviews(e)
        elif a.action=="list-objectives":result=list_objectives(e)
        elif a.action=="review-target-offset":
            from fede_m1_target_offset_review import export
            r=export(store=e,row_hash=a.row_hash,destination=a.output);result=dict(row_hash=a.row_hash,review_sha256=r["review_sha256"])
        elif a.action=="revise-conditions":
            from fede_m1_condition_revision import save
            r=save(e,read_packet(a.request));result=dict(seq=r["seq"],row_hash=r["row_hash"],parent_row_hash=r["input"]["revision_parent_hash"])
        elif a.action=="review-selection":
            from fede_m1_selection433 import export
            r=export(e,read_packet(a.request),a.output);result=dict(selection_review_sha256=r["selection_review_sha256"])
        elif a.action=="review-poi":
            from fede_m1_selected_poi464 import export
            r=export(e,read_packet(a.request),a.output);result=dict(review_sha256=r["review_sha256"])
        elif a.action=="review-expanded-poi":
            from fede_m1_expanded_poi465 import export
            r=export(e,read_packet(a.request),a.output);result=dict(review_sha256=r["review_sha256"])
        elif a.action=="checklist":
            from fede_m1_source_checklist import export
            r=export(e,a.row_hash,a.output,version=a.version);result=dict(row_hash=a.row_hash,checklist_sha256=r["checklist_sha256"])
        else:
            r=export_review(e,a.row_hash,a.output);result=dict(row_hash=r["row_hash"],exported=True)
    print(canonical(result))
if __name__=="__main__":main()
