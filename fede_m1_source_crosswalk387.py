"""Frozen M1 V2 source/engineering crosswalk; no source promotion."""
from collections import Counter
from hashlib import sha256
import json
from fede_2026_bound_context_review import digest
from fede_m1_offline_policy_v2 import POLICY,POLICY_SHA256
from fede_m1_offline_bracket import SPEC as BRACKET,BE_SPEC,PARTIAL_SPEC,V2_MODES
from fede_m1_offline_cohort import SPEC as COHORT,ROOT
from fede_m1_offline_economic_batch386 import PUBLIC as ECONOMIC
PUBLIC=ROOT/"reports/fede_m1_source_crosswalk_section387_2026-12-12.json"
TRANSCRIPT=ROOT/"FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md"
FRAMEWORK=ROOT/"reports/fede_definitive_2026_model_framework_poi_review_2026-12-04.json"
VISUAL=ROOT/"reports/fede_definitive_2026_m1_ifvg_sequence_2026-12-08/manifest.json"
MATRIX=ROOT/"Fede/Research_Package_v14/Docs Modelo de Fede/Fede_Methodology_Status_Matrix_v94_2026-12-10.md"
GROUPS=dict(policy=POLICY,bracket=BRACKET,be=BE_SPEC,partial=PARTIAL_SPEC,cohort=COHORT)
META=set("version parent_sha256 source_rule_confirmed eligibility_policy_sha256 baseline_sha256 be_spec_sha256 selection modes".split())
# Source anchors point to archived automatic ASR, not a new audio adjudication.
RULES=[
("opening","policy","opening_window_minutes","example_only","10:28 10:43","Early timing probable, not a fixed 30-minute veto.","Adjudicate early and later M1 source examples."),
("trigger","policy","trigger","example_only","09:48 10:02 19:46","IFVG and candle-close entry narrated; exact gap boundary, body/wick and first eligible candle unresolved.","Mark original gap and first wick/body close against entry."),
("sequence","policy","sequence same_bar_order","example_only","10:02 16:21 19:30","Manipulation, POI reaction and IFVG supported conceptually; weak same-bar order is not chronology proof.","Adjudicate linked liquidity, contact, departure and trigger without inventing intrabar order."),
("path","policy","path_anchor path_variant path_requirement","example_only","17:35 19:30","Unique FVG in worked examples; anchor, membership and no remaining uninverted gap engineered.","Mark path endpoints and each gap from source."),
("htf","policy","htf_anchor htf_width htf_scope htf_alignment","engineering_constraint","13:28 19:11","Top-down context and trend preference; mandatory 15m alignment and pivot formula not specified.","Adjudicate trend and timeframe conflicts before setting a veto."),
("target","policy","target","example_only","10:02 18:07","Clear target supported; nearest unreached local pivot not a source ranking.","Compare source DOL/TP with available contextual levels."),
("tie","policy","pair_tie_break same_cut_tie_break","engineering_constraint","13:12 16:02","Source permits multiple scenarios on a day; no lexicographic or pair ranking.","Adjudicate simultaneous candidates or label deterministic ordering as engineering."),
("stop","bracket","stop buffer_ticks","example_only","18:07","Stop above maximum illustrated; strict-close extreme and one-tick buffer not certified.","Locate exact stop anchor and buffer from original chart."),
("entry","bracket","entry","engineering_constraint","19:46","Close narrated; next-bar open, receipt deadline and slippage experimental.","Compare chart entry, narrated close and execution convention."),
("sizing","bracket","quantity reject_open","engineering_constraint","20:05","Risk band does not establish floor sizing at close or opening rejection.","Verify sizing and order conventions separately."),
("target_execution","bracket","target","engineering_constraint","10:02","Exact pivot and zero offset not stated.","Confirm target and offset on source chart."),
("fixed","bracket","management","engineering_constraint","17:51","Fixed bracket is a comparison mode, not universal source management.","Document optional versus required management."),
("exit","bracket","exit","engineering_constraint","","Conservative minute replay is not actual execution.","Verify native execution data and intrabar limitations."),
("be","be","intermediate activation stop invalid_after_open no_intermediate net_zero_guaranteed","example_only","17:51 18:07","Often moves stop to protective zone at first intermediate high/low; nearest pivot, next-bar activation and actual entry engineered.","Adjudicate intermediate reference and modified stop across examples."),
("partial","partial","quantity one_contract exit same_bar_stop remaining_stop","engineering_constraint","","Half floor, single-contract fallback and same-bar stop priority not established here.","Find original partial-fill instructions and verify timing."),
("risk","cohort","economics","concept_supported","20:05","0.5%-0.7% narrated; fixed 0.5%, 10000 equity and fees/slip experimental.","Separate risk band from authorized cost evidence."),
("frequency","cohort","budget_mode","concept_supported","18:40 20:05 20:30","One daily or one each session if both traded; leave after TP/SL. Current mode conditional.","Verify actual ledger consumption and day/session scope."),
("history","cohort","nominal_prior_weekdays contract equity untouched_holdout","engineering_constraint","13:28","Lookback, contract label, fixed equity and exposed archive not source rules.","Authenticate data and freeze policy before independent holdout.")]
def bind_rules(groups=GROUPS):
    seen=set();out=[]
    for ident,g,ks,status,ts,boundary,gate in RULES:
        keys=ks.split()
        if any((g,k) in seen or k not in groups[g] for k in keys):raise ValueError("Duplicate or missing field")
        seen.update((g,k) for k in keys)
        out.append(dict(id=ident,group=g,parameters={k:groups[g][k] for k in keys},assessment=status,anchors=ts.split(),boundary=boundary,acceptance_gate=gate,source_rule_certified=False))
    if seen!={(g,k) for g,v in groups.items() for k in set(v)-META}:raise ValueError("Unmapped specification")
    return out
def matrix_rows(text):
    rows=[]
    for line in text.splitlines():
        if not line.startswith("|"):continue
        cols=[c.strip() for c in line.strip("|").split("|")]
        if len(cols)!=9:raise ValueError("Matrix schema")
        if cols[0]=="Component" or set(cols[0])=={"-"}:continue
        rows.append(dict(component=cols[0],status=cols[1],next_gate=cols[7],next_action=cols[8]))
    if len(rows)!=28 or len({r["component"] for r in rows})!=28:raise ValueError("Matrix inventory")
    return rows
def anchor_index(text):
    out={}
    for t in sorted({t for rule in RULES for t in rule[4].split()}):
        matches=[(i,l) for i,l in enumerate(text.splitlines(),1) if l.startswith("[00:"+t+"]")]
        if len(matches)!=1:raise ValueError("ASR anchor "+t)
        i,l=matches[0];out[t]=dict(line=i,paragraph_sha256=sha256(l.encode()).hexdigest())
    return out
def build():
    f=json.loads(FRAMEWORK.read_text(encoding="utf-8"));v=json.loads(VISUAL.read_text(encoding="utf-8"));e=json.loads(ECONOMIC.read_text(encoding="utf-8"))
    if digest(e)!="102970ed2423af18e728d2939e10e5423b2cb27d17c116533616e629e21bdc3c" or e["economic_closure"]["unique_mode_records"]!=105:raise ValueError("Economic closure")
    if f["source"]["video_id"]!=v["source_video_id"] or v["source_video_id"]!="IzV6U0RjU7k" or f["source"]["video_sha256"]!=v["source_video_sha256"]:raise ValueError("Source identity")
    if any(v[k] is not False for k in ("exact_gap_boundaries_verified","first_eligible_candle_verified","rule_confirmed_for_definitive_2026","actual_execution_verified","backtest_authorized")):raise ValueError("Visual status")
    if not v["entry_at_candle_close_narrated"] or f["poi_priority"]["ranked_hierarchy"]!="not_provided":raise ValueError("Source boundary")
    if any(x["source_rule_confirmed"] is not False for x in GROUPS.values()):raise ValueError("Source promotion")
    rows=matrix_rows(MATRIX.read_text(encoding="utf-8"));rules=bind_rules()
    return dict(section=387,source_video_id=v["source_video_id"],scope="archived_ASR_and_prior_visual_manifests",fresh_audio_review=False,fresh_frame_review=False,inputs={p.relative_to(ROOT).as_posix():sha256(p.read_bytes()).hexdigest() for p in (TRANSCRIPT,FRAMEWORK,VISUAL,MATRIX,ECONOMIC)},anchors=anchor_index(TRANSCRIPT.read_text(encoding="utf-8")),policy_sha256=POLICY_SHA256,mode_specs=V2_MODES,reviewed_rules=rules,rule_counts=dict(Counter(x["assessment"] for x in rules)),mapped_parameters=sum(len(x["parameters"]) for x in rules),matrix_version=94,matrix_rows=rows,matrix_status_counts=dict(Counter(x["status"] for x in rows)),matrix_status_changes=0,clock_note="Framework 08:00-09:30 ambiguous; ASR describes night; prior confirmed Asia PM 20:00-21:30 schedule retained, no fresh visual verification.",ifvg_boundary={k:v[k] for k in ("reviewed_samples","invalidation_rule_status","exact_gap_boundaries_verified","first_eligible_candle_verified")},poi_boundary=f["poi_priority"],official_economics_sha256=digest(e),source_fidelity_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,official_results_changed=False)
if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2,ensure_ascii=True)+chr(10),encoding="utf-8")
    print("CROSSWALK",len(r["reviewed_rules"]),r["mapped_parameters"],r["rule_counts"],r["matrix_status_counts"],"SHA",digest(r),flush=True)
