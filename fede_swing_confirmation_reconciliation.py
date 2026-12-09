"""Reconcile frozen pivot identities while retaining width-specific causal clocks."""
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/"reports/fede_causal_swing_break_audit_2026-12-04.json"
OUTPUT=ROOT/"reports/fede_swing_confirmation_reconciliation_2026-12-08.json"

def stamp(x):
    t=datetime.fromisoformat(x)
    if t.utcoffset() is None:
        raise ValueError("Timezone-aware timestamp required")
    return t

def observation(o, cutoff):
    pivot,available=stamp(o["pivot_et"]),stamp(o["swing_available_et"])
    if not pivot<available<=cutoff or stamp(o["as_of_et"])!=cutoff:
        raise ValueError("Pivot availability/cutoff mismatch")
    events=[]
    for key in ("first_strict_wick_breach","first_strict_close_beyond"):
        e=o[key]
        if e:
            start,end=stamp(e["bar_start_et"]),stamp(e["available_at_bar_close_et"])
            if not available<=start<end<=cutoff:
                raise ValueError("Noncausal break observation")
            events.append(end)
        else:
            events.append(None)
    w,c=events
    if c is not None and (w is None or c<w):
        raise ValueError("Close cannot precede wick")
    expected=("no_strict_wick_breach" if w is None else
              "wick_only_by_cutoff" if c is None else
              "wick_and_close_beyond_same_bar" if w==c else
              "wick_then_close_beyond_later_bar")
    if o["wick_vs_close_observation"]!=expected:
        raise ValueError("Inconsistent break classification")
    return expected,w,c

def reconcile(rows):
    groups=defaultdict(list)
    for r in rows:
        a,b=r["pre_penetration"],r["at_ifvg_decision"]
        freeze,decision=stamp(r["freeze_et"]),stamp(r["decision_et"])
        if freeze>decision:
            raise ValueError("Invalid decision chronology")
        identity=("pivot_et","swing_available_et","swing_level","side_of_swing","timeframe_minutes")
        if any(a[k]!=b[k] for k in identity) or b["side_of_swing"]!=r["candidate_side"] or b["timeframe_minutes"]!=r["timeframe_minutes"]:
            raise ValueError("Frozen pivot identity mismatch")
        before,after=observation(a,freeze),observation(b,decision)
        for old,new in zip(before[1:],after[1:]):
            if old is not None and old!=new:
                raise ValueError("Previously observed break changed")
            if old is None and new is not None and new<=freeze:
                raise ValueError("Break already available at freeze")
        if r["eligible_for_trade_signal"] or r["structure_label"] is not None:
            raise ValueError("Expected unadjudicated candidate")
        key=(r["event_id"],r["timeframe_minutes"],r["candidate_side"],b["pivot_et"],b["swing_level"])
        groups[key].append({"width":r["pivot_width_sensitivity"],"available_et":b["swing_available_et"],
            "before":before[0],"after":after[0],
            "first_wick_at":b["first_strict_wick_breach"],
            "first_close_at":b["first_strict_close_beyond"],
            "freeze_et":r["freeze_et"],"decision_et":r["decision_et"],
            "sweep_group_id":r["sweep_group_id"]})
    result=[]
    for key,variants in sorted(groups.items()):
        if len({v["width"] for v in variants})!=len(variants):
            raise ValueError("Duplicate width per pivot")
        if len({(v["freeze_et"],v["decision_et"],v["sweep_group_id"]) for v in variants})!=1:
            raise ValueError("Mismatched event identity")
        transitions=sorted({(v["before"],v["after"]) for v in variants})
        result.append({"event_id":key[0],"timeframe_minutes":key[1],"side":key[2],"pivot_et":key[3],"price":key[4],
            "width_observations":sorted(variants,key=lambda v:v["width"]),
            "transition_agreement":len(transitions)==1,
            "transitions":[list(t) for t in transitions],
            "different_confirmation_times":len({v["available_et"] for v in variants})>1,
            "causal_swing_selected":False,"protected_swing_selected":False,
            "structure_label":None,"execution_authorized":False})
    return result

def build():
    source=json.loads(SOURCE.read_text(encoding="utf-8"))
    rows=source["rows"]
    result=reconcile(rows)
    counts=Counter()
    for r in result:
        if r["transition_agreement"]:
            counts[r["transitions"][0][1]]+=1
    return {"source":SOURCE.relative_to(ROOT).as_posix(),"source_sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "summary":{"input_rows":len(rows),"event_variants":len({r["event_id"] for r in rows}),
        "unique_sweeps":len({r["sweep_group_id"] for r in rows}),
        "event_pivot_references":len(result),"shared_width_references":sum(len(r["width_observations"])>1 for r in result),
        "different_confirmation_times":sum(r["different_confirmation_times"] for r in result),
        "transition_disagreements":sum(not r["transition_agreement"] for r in result),
        "changed_after_freeze":sum(r["transition_agreement"] and r["transitions"][0][0]!=r["transitions"][0][1] for r in result),
        "decision_status_counts":dict(counts)},
        "references":result,"protected_high_low_symmetric_rule_confirmed":False,
        "smt_expiry_is_protected_swing_expiry":False,"definitive_2026_break_rule_confirmed":False,
        "automatic_swing_selection_authorized":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    r=build()
    OUTPUT.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r["summary"]))
