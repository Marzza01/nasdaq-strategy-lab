"""Append-only reviewer condition revisions for saved M1 dossiers."""
from copy import deepcopy
from datetime import datetime
from fede_2026_bound_context_review import context_identity
from fede_2026_model_review_contract import SHARED,SPECIFIC,STATES
from fede_m1_evidence_store import restore
from fede_live_observer_store import canonical
from fede_local_journal_ui import strict_json

FIELDS=set(SHARED+SPECIFIC["M1"])

def bound_changes(context,changes):
    if not isinstance(changes,dict) or not changes or not set(changes)<=FIELDS:
        raise ValueError("Explicit known condition changes required")
    _,h=context_identity(context);cut=context["as_of"];out={}
    for key,v in changes.items():
        if not isinstance(v,dict) or set(v)!={"value","available_at","evidence_ref"}:
            raise ValueError("Exact condition declaration required")
        t=v["available_at"]
        if not isinstance(t,datetime) or t.utcoffset() is None or t>cut:
            raise ValueError("Condition evidence must be available by candidate cutoff")
        if v["value"] not in STATES or not isinstance(v["evidence_ref"],str) or not v["evidence_ref"].strip():
            raise ValueError("Explicit condition state and evidence reference required")
        out[key]=dict(v,context_sha256=h)
    return out

def parent_for(history,raw):
    link=raw.get("revision_parent_hash")
    found=[r for r in history if r["kind"]=="integrated_review" and r["row_hash"]==link]
    if len(found)!=1:raise ValueError("Condition revision parent absent")
    parent=found[0];old=parent["input"]
    same=[r for r in history if r["kind"]=="integrated_review" and all(r["input"].get(k)==old[k] for k in ("observer_seq","observer_row_hash","record_id"))]
    if same[-1]["row_hash"]!=link:raise ValueError("Condition revision parent is not latest candidate review")
    return parent

def validate(raw,history):
    parent=parent_for(history,raw)
    old=restore(parent["input"]);new=restore(raw)
    old.pop("revision_parent_hash",None);new.pop("revision_parent_hash")
    a=old.pop("context_packet",None);b=new.pop("context_packet",None)
    if a is None or b is None or old!=new:raise ValueError("Condition revision cannot change initial review inputs")
    previous=a.pop("conditions",{}) or {};current=b.pop("conditions",{}) or {}
    if a!=b or not isinstance(previous,dict) or not isinstance(current,dict) or not set(previous)<=set(current):
        raise ValueError("Condition revision cannot change context or remove evidence")
    edits={k:v for k,v in current.items() if previous.get(k)!=v}
    if not edits:raise ValueError("Condition revision requires a change")
    if any(not isinstance(v,dict) or set(v)!={"value","available_at","evidence_ref","context_sha256"} for v in edits.values()):
        raise ValueError("Invalid revised condition declaration")
    plain={k:{f:v[f] for f in ("value","available_at","evidence_ref")} for k,v in edits.items()}
    if bound_changes(a["context"],plain)!=edits:raise ValueError("Condition evidence context mismatch")

def save(store,request):
    if set(request)!={"parent_row_hash","expected_head","changes"}:raise ValueError("Exact revision request required")
    history=store.history();head=history[-1]["row_hash"] if history else None
    if request["expected_head"]!=head:raise ValueError("Stale evidence head")
    parent=parent_for(history,dict(revision_parent_hash=request["parent_row_hash"]))
    raw=restore(deepcopy(parent["input"]))
    raw["revision_parent_hash"]=parent["row_hash"]
    packet=raw.get("context_packet")
    if packet is None:raise ValueError("Existing bound account/session context required")
    current=packet.get("conditions") or {}
    packet["conditions"]={**current,**bound_changes(packet["context"],request["changes"])}
    # The store rechecks parent and exact preserved inputs under its transaction.
    result=store.save(kind="integrated_review",expected_head=head,**raw)
    return strict_json(canonical(result))
