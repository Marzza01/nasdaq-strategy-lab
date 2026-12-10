"""HTF alignment sensitivity, separate from source-reviewed directional assertions."""
from collections import Counter
from hashlib import sha256
import json
from fede_2026_htf_session_continuity import PUBLIC as PARENT
from fede_2026_expanded_htf_context import PUBLIC as EXPANDED
from fede_2026_individual_adjudication_queue import PUBLIC as QUEUE
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_2026_htf_alignment_sensitivity_2026-12-10.json"
TFS=(15,60,240)
STATES={"higher_highs_lows":"bullish","lower_highs_lows":"bearish","mixed_or_equal":"mixed_or_equal","insufficient":"insufficient"}

def classify(states,direction):
    if set(states)!=set(TFS) or direction not in ("bullish","bearish"):raise ValueError("Invalid alignment input")
    labels={str(tf):STATES[states[tf]] for tf in TFS}
    values=list(labels.values())
    if "insufficient" in values:status="insufficient"
    elif "mixed_or_equal" in values:status="non_directional"
    elif len(set(values))!=1:status="directional_conflict"
    elif values[0]==direction:status="aligned_with_comparator"
    else:status="aligned_against_comparator"
    return {"timeframe_states":labels,"status":status}

def load_report(path):
    raw=path.read_bytes();p=json.loads(raw.decode("utf-8-sig"))
    if p["source_id"]!="IzV6U0RjU7k" or p["source_assertions_added"] or p["execution_authorized"]:
        raise ValueError("Expected unresolved research report")
    return p,sha256(raw).hexdigest()

def index(p):
    rows={r["id"]:r for r in p["records"]}
    if len(rows)!=len(p["records"]):raise ValueError("Duplicate record identity")
    return rows

def build():
    p,h=load_report(PARENT);e,eh=load_report(EXPANDED);q,qh=load_report(QUEUE)
    if p["parent_sha256"]!=eh or e["parent_sha256"]!=qh or not p["input_hashes"]==e["input_hashes"]==q["input_hashes"]:
        raise ValueError("Report lineage mismatch")
    qi=index(q);ei=index(e);pi=index(p)
    if set(qi)!=set(ei) or set(qi)!=set(pi):raise ValueError("Record identity mismatch")
    out=[]
    for ident,r in pi.items():
        prev=qi[ident];base=ei[ident]
        if any(r[k]!=prev[k] or base[k]!=prev[k] for k in ("instrument","observed_at")) or base["direction"]!=prev["direction"]:
            raise ValueError("Record provenance mismatch")
        if r["source_htf_bias"] is not None or base["source_alignment"] is not None or prev["selected_source_model"] is not None:
            raise ValueError("Unexpected source promotion")
        variants={}
        for policy in ("within","across"):
            for w in (1,2):
                for a in ("session18","civil00"):
                    states={}
                    for tf in TFS:
                        key=f"{tf}m_w{w}_{a}";x=r["variants"][key]
                        if x["within_state"]!=base["variants"][key]["state"]:raise ValueError("Baseline mismatch")
                        states[tf]=x["within_state"] if policy=="within" else x["across"]["state"]
                    variants[f"{policy}_w{w}_{a}"]=classify(states,prev["direction"])
        counts=Counter(v["status"] for v in variants.values())
        across=[v["status"] for k,v in variants.items() if k.startswith("across_")]
        out.append({"id":ident,"instrument":r["instrument"],"observed_at":r["observed_at"],
            "example_not_model_assignment":prev["illustrated_case_not_model_assignment"],"comparator_direction":prev["direction"],
            "variants":variants,"status_counts":dict(sorted(counts.items())),
            "all_eight_same_status":len(counts)==1,"all_four_across_same_status":len(set(across))==1,
            "any_aligned_with_comparator":"aligned_with_comparator" in counts,
            "any_aligned_against_comparator":"aligned_against_comparator" in counts,
            "all_four_across_aligned_with":all(x=="aligned_with_comparator" for x in across),
            "source_htf_bias":None,"source_alignment":None,"source_model":None,
            "daily_bias_formula_applied":False,"execution_authorized":False})
    summary={k:dict(sorted(Counter(r["variants"][k]["status"] for r in out).items())) for k in out[0]["variants"]}
    return {"source_id":"IzV6U0RjU7k","parent_sha256":h,"expanded_sha256":eh,"queue_sha256":qh,"input_hashes":p["input_hashes"],
        "records":out,"variant_counts":summary,"source_assertions_added":0,"execution_authorized":False,"signals":0,"backtest_trades":0,
        "scope":"Eight matched engineering settings per record, common width/anchor/neighbor policy across timeframes; not source annotations, no mixed-setting search, no ranking or eligibility."}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
