"""Retrospective journal error-tag counts, not a trading or source classifier."""
from collections import defaultdict
from datetime import date
from pathlib import Path
import argparse
import json
from fede_local_journal_store import JournalStore, digest, verified_payload, decode
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_journal_recurring_errors_section243_2026-12-10.json"

def summarize(store, *, start, end, sessions):
    if type(start) is not date or type(end) is not date or end<start:
        raise ValueError("Explicit inclusive date range required")
    if (not isinstance(sessions,(list,tuple)) or not sessions
        or any(not isinstance(s,str) or not s or s.strip()!=s for s in sessions)
        or len(set(sessions))!=len(sessions)):
        raise ValueError("Explicit unique session labels required")
    selected=[]; seen=set(); occurrences=defaultdict(list)
    for row in store.list_records():
        raw=row["input"]; day=date.fromisoformat(raw["day"]); session=raw["session"]
        if not start<=day<=end or session not in sessions:continue
        key=(day.isoformat(),session)
        if key in seen:raise ValueError("Duplicate journal key")
        seen.add(key)
        current,review=verified_payload(decode(raw))
        if current!=raw:raise ValueError("Noncanonical journal input")
        # Current supplied fields only; old revisions are not additional errors.
        context=review["context"]; tags=context["mistake_tags"]
        correction=context["correction_notes"] is not None
        ref=dict(day=key[0],session=session,revision=row["revision"],row_hash=row["row_hash"])
        selected.append(dict(**ref,reported_status=review["reported_status"],
            tag_state="unassessed" if tags is None else "explicit_empty" if not tags else "tagged",
            correction_note_present=correction))
        for tag in tags or []:
            occurrences[tag].append(dict(**ref,correction_note_present=correction))
    selected.sort(key=lambda r:(r["day"],r["session"]))
    errors=[]
    for tag,refs in sorted(occurrences.items()):
        refs.sort(key=lambda r:(r["day"],r["session"]))
        days=len({r["day"] for r in refs})
        errors.append(dict(tag=tag,journal_keys=len(refs),distinct_dates=days,
            recurring_across_dates=days>=2,keys_with_correction_note=sum(r["correction_note_present"] for r in refs),references=refs))
    errors.sort(key=lambda r:(-r["distinct_dates"],-r["journal_keys"],r["tag"]))
    result=dict(start=start.isoformat(),end=end.isoformat(),sessions=sorted(sessions),
        selected_keys=len(selected),distinct_dates=len({r["day"] for r in selected}),
        unassessed_keys=sum(r["tag_state"]=="unassessed" for r in selected),
        explicitly_empty_keys=sum(r["tag_state"]=="explicit_empty" for r in selected),
        tagged_keys=sum(r["tag_state"]=="tagged" for r in selected),
        keys_with_correction_note=sum(r["correction_note_present"] for r in selected),
        recurring_tags=sum(r["recurring_across_dates"] for r in errors),
        tags=errors,selected=selected,latest_revision_only=True,retrospective_only=True,
        exact_labels_no_automatic_merge=True,missing_days_not_inferred=True,
        correction_note_not_linked_to_individual_tag=True,source_fidelity_certified=False,
        execution_authorized=False,backtest_trades=0)
    return dict(payload=result,payload_sha256=digest(result))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",type=Path,required=True)
    p.add_argument("--start",type=date.fromisoformat,required=True)
    p.add_argument("--end",type=date.fromisoformat,required=True)
    p.add_argument("--session",action="append",required=True)
    a=p.parse_args()
    if not a.db.is_file():p.error("Existing journal database required")
    with JournalStore(a.db) as store:
        print(json.dumps(summarize(store,start=a.start,end=a.end,sessions=a.session),ensure_ascii=True,indent=2))

if __name__=="__main__":main()
