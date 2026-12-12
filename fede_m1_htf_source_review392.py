"""HTF decision-gate comparison, never a new trading policy or source bias."""
from collections import Counter
from itertools import product
import json
from fede_m1_target_path_source_review391 import PUBLIC as PARENT,ROOT,read,hashfile,POLICY_SHA256,CAPTION
from fede_2026_bound_context_review import digest
from fede_2026_htf_alignment_sensitivity import PUBLIC as SENS,build as sensitivity_build
from fede_2026_htf_alignment import evaluate_2026_htf_trend_alignment
from fede_m1_offline_policy_v2 import POLICY,_evaluate
from fede_ifvg_version_scope import cues,window
PUBLIC=ROOT/"reports/fede_m1_htf_source_review_section392_2026-12-12.json"
DAILY=ROOT/"FEDE_DEFINITIVE_2026_DAILY_BIAS_COVERAGE_AUDIT_2026-12-05.md"
LEGACY=ROOT/"fede_daily_bias_2025.py"
VISUAL=ROOT/"reports/fede_2026_htf_primary_visual_reinspection_2026-12-10.json"
TFS=("15","60","240")
STATES={"bullish":"higher_highs_lows","bearish":"lower_highs_lows","mixed_or_equal":"mixed_or_equal","insufficient":"insufficient"}
REASONS={"htf_context_insufficient","15m_direction_not_aligned"}
def compare(states,direction):
    if set(states)!=set(TFS) or direction not in ("bullish","bearish") or any(s not in STATES for s in states.values()):raise ValueError("Invalid states")
    vals=[states[k] for k in TFS];side=1 if direction=="bullish" else -1
    # Call actual frozen V2 evaluator on an isolated synthetic projection. Other gates deliberately unavailable.
    cut="2026-08-17T09:33:00-04:00"
    row=dict(decision_cut=cut,record_id="htf_only",observer_payload_sha256="synthetic",ifvg_chronology={POLICY["trigger"]:None},objective_ladders={POLICY["trigger"]:{"side":side}},htf_context={"variants":{f"{k}m_w1_session18_within":{"state":STATES[states[k]]} for k in TFS}},source_conditions={})
    out=_evaluate(row);reasons=[r for r in out["exclusions"] if r in REASONS]
    sufficient="insufficient" not in vals
    expected=[] if sufficient and vals[0]==direction else ["15m_direction_not_aligned" if sufficient else "htf_context_insufficient"]
    if reasons!=expected or out["scenario_eligible"]:raise ValueError("V2 isolated gate mismatch")
    # Alternatives explicitly independent; no P&L, selection, source ranking or actual eligibility.
    gates={"v2_15m_sufficient":not reasons,"majority_two_sufficient":sufficient and vals.count(direction)>=2,
        "unanimous_three":all(s==direction for s in vals),"4h_sufficient":sufficient and vals[2]==direction,
        "15m_without_higher_sufficiency":vals[0]==direction}
    mapping={"bullish":"bullish","bearish":"bearish","mixed_or_equal":"neutral","insufficient":"unavailable"}
    manual=evaluate_2026_htf_trend_alignment("M1",mapping[vals[1]],mapping[vals[2]],mapping[vals[0]])
    return dict(timeframe_states=states,direction=direction,gates=gates,v2_htf_exclusions=reasons,higher_conflicts=out["higher_tf_conflicts"],manual_context_status=manual["status"],manual_context_consensus=manual["htf_consensus_direction"],source_alignment=None,source_selected_hierarchy=None)
def summarize(rows):
    return dict(observations=len(rows),gate_pass_counts={k:sum(r["gates"][k] for r in rows) for k in rows[0]["gates"]},disagreement_count=sum(len(set(r["gates"].values()))>1 for r in rows),v2_pass_with_higher_conflict=sum(r["gates"]["v2_15m_sufficient"] and bool(r["higher_conflicts"]) for r in rows),manual_status_counts=dict(Counter(r["manual_context_status"] for r in rows)))
def build():
    p=read(PARENT);s=read(SENS);v=read(VISUAL)
    if digest(p)!="f6346d5b92cebe81912c100f4a79bc9061ed1f49e155a573409a1d95ef5ad5b5" or p["policy_sha256"]!=POLICY_SHA256:raise ValueError("Parent identity")
    if POLICY["htf_alignment"]!="15m_directional_alignment_all_three_sufficient_higher_conflicts_reported" or POLICY["source_rule_confirmed"]:raise ValueError("Policy changed")
    if digest(s)!="e3d5abb65b270d59b22e7d418d3a861700df716664b84801c847d1899b17f92e" or s!=sensitivity_build():raise ValueError("Sensitivity lineage")
    if digest(v)!="cc75c841b937f6c4fa5e307b351fe0efb5710f74c39b8a19cbe0ed809bcaf17f" or v["source_anchor"] is not None or v["source_pivot_width"] is not None:raise ValueError("Visual boundary")
    if hashfile(CAPTION)!=v["caption_sha256_verified"]:raise ValueError("Caption identity")
    t=cues(CAPTION.read_bytes())
    for a,b,terms in ((785,835,("temporalidades grandes","1 hora","4 horas","15 minutos")),(1145,1180,("lo ideal","a favor de la tendencia","tendencia bajista"))):
        if not all(k in window(t,a,b).lower() for k in terms):raise ValueError("Caption anchor")
    daily=DAILY.read_text(encoding="utf-8").replace("**","")
    if "does not rank 1H above 4H or 4H above 1H" not in daily or "does not establish a separate Daily Bias formula" not in daily:raise ValueError("Daily audit boundary")
    rows=[]
    for r in s["records"]:
        if r["source_alignment"] is not None or r["source_htf_bias"] is not None or r["daily_bias_formula_applied"]:raise ValueError("Source promotion")
        for name,var in r["variants"].items():
            rows.append(dict(record_id=r["id"],symbol=r["instrument"],cut=r["observed_at"],example_not_model_assignment=r["example_not_model_assignment"],variant=name,**compare(var["timeframe_states"],r["comparator_direction"])))
    if len(rows)!=256 or len({(r["record_id"],r["variant"]) for r in rows})!=256:raise ValueError("Inventory")
    m1=[r for r in rows if r["example_not_model_assignment"]=="M1"]
    fixed=[r for r in m1 if r["variant"]=="within_w1_session18"]
    if len(m1)!=48 or len(fixed)!=6:raise ValueError("M1 inventory")
    unique={}
    for r in m1:
        key=(r["symbol"],r["cut"],r["variant"])
        if key in unique and unique[key]!=r["timeframe_states"]:raise ValueError("Conflicting duplicate cutoff")
        unique[key]=r["timeframe_states"]
    both=[dict(symbol=sym,cut=cut,variant=variant,**compare(states,d)) for (sym,cut,variant),states in sorted(unique.items()) for d in ("bullish","bearish")]
    truth=[compare(dict(zip(TFS,vals)),d) for vals in product(STATES,repeat=3) for d in ("bullish","bearish")]
    return dict(section=392,parent_sha256=digest(p),source_video_id="IzV6U0RjU7k",source_caption_sha256=hashfile(CAPTION),source_caption_spans=[[785,835],[1145,1180]],
        historical_daily_audit_sha256=hashfile(DAILY),historical_2025_calculator_sha256=hashfile(LEGACY),visual_report_sha256=digest(v),sensitivity_report_sha256=digest(s),
        source_scope="archived captions and prior visual review; no fresh frame/audio adjudication",
        source_trend_context=["15m","1H","4H"],source_trend_preference_supported=True,source_hierarchy_confirmed=False,mandatory_daily_bias_2026=None,historical_daily_bias_preserved=True,
        comparisons=rows,all_summary=summarize(rows),m1_summary=summarize(m1),m1_frozen_variant_summary=summarize(fixed),m1_unique_cutoffs=len({(r["symbol"],r["cut"]) for r in m1}),
        m1_both_direction_comparisons=both,m1_both_direction_summary=summarize(both),synthetic_truth_table_summary=summarize(truth),synthetic_cases=len(truth),
        scope="HTF gate only; 32 queued comparator records, 24 unique instrument cutoffs, eight matched geometry settings; not independent trades. M2/M3 rows descriptive only; no model assignments. Both-direction sensitivity never relabels original comparator.",
        policy_sha256=POLICY_SHA256,matrix_version=94,source_fidelity_certified=False,official_results_changed=False,execution_authorized=False,backtest_trade=False)
if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    for k in ("all_summary","m1_summary","m1_frozen_variant_summary","m1_both_direction_summary","synthetic_truth_table_summary"):print(k,r[k])
    print("SHA",digest(r),flush=True)
